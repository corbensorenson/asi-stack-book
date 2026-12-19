"""Run Archive with standard Python. Mechanics additionally needs PyTorch."""
import unittest
from audit import HERE, board, cpu, read


class Archive(unittest.TestCase):
    def test_records(self):
        cpu(read(HERE/"cpu_run.json"),verbose=False)
        board(read(HERE/"board_run.json"),verbose=False)

    def test_break_serving_evidence(self):
        def first(d):
            return d["arms"][0]["rows"][0]
        for edit in (
            lambda d: d["arms"].pop(),
            lambda d: d.update(selected="unknown"),
            lambda d: d["arms"].reverse(),
            lambda d: first(d).update(answer="invalid",correct=True),
            lambda d: first(d).update(prompt="stale"),
            lambda d: first(d).update(tokens=[]),
            lambda d: first(d).update(prefill_ns=-1),
            lambda d: first(d).update(reused=1),
            lambda d: first(d).update(late=not first(d)["late"]),
        ):
            copy = read(HERE/"board_run.json")
            edit(copy)
            with self.assertRaises(ValueError):
                board(copy,verbose=False)

    def test_break_cpu_evidence(self):
        for edit in (
            lambda d:d["rows"][0]["cycles"][0].update(committed=[-1]),
            lambda d:d["rows"][0].update(errors=[[0,0]]*4),
            lambda d:d["rows"][0]["outputs"].update(rule=[1]*4),
            lambda d:d["rows"][0]["errors"][1].__setitem__(0,1),
            lambda d:d["rows"][0]["outputs"]["cached"].__setitem__(0,-1),
            lambda d:d["sweeps_ns"].pop(),
        ):
            copy = read(HERE/"cpu_run.json")
            edit(copy)
            with self.assertRaises(ValueError):
                cpu(copy,verbose=False)


class Mechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global lab, t
        import itinerary as lab
        import torch as t
        t.set_num_threads(1)
        t.manual_seed(9)
        cls.net = lab.Machine(12,2,2).eval()
        cls.x = t.tensor(lab.inputs("test")[:2])

    def test_no_future_leak(self):
        # Deliberately change the last input and require sensitivity only at the last position.
        y = self.x.clone()
        y[:,-1] = 8
        u,_ = self.net(self.x)
        v,_ = self.net(y)
        self.assertTrue(t.equal(u[:,:-1],v[:,:-1]))
        self.assertFalse(t.equal(u[:,-1],v[:,-1]))

    def test_fork_and_chunk(self):
        prefix = self.x[:,:3]
        _, state = self.net(prefix)
        for suffix in (self.x[:,3:], self.x[:,3:].flip(0)+1):
            ref,_ = self.net(t.cat([prefix,suffix],1))
            got,_ = self.net(suffix,state)
            t.testing.assert_close(got,ref[:,3:],rtol=0,atol=lab.PLAN["atol"])
            self.assertEqual(state[0][0].size(2),3)

    def test_reject_wrong_position(self):
        _, state = self.net(self.x[:,:4])
        got,_ = self.net(self.x[:,4:],state,shift=-1)
        ref,_ = self.net(self.x)
        self.assertGreater((got-ref[:,4:]).abs().max().item(),lab.PLAN["atol"])

    def test_speculative_endpoints(self):
        def fixed(word):
            def forward(x):
                logits = t.zeros(1,x.shape[1],22)
                logits[:,:,word] = 1
                return logits,None
            return forward
        for proposal,cycles in ((18,2),(19,4)):
            tokens, trace = lab.speculate(fixed(18),fixed(proposal),self.x[:1])
            self.assertEqual(tokens,[18]*4)
            self.assertEqual(len(trace),cycles)


if __name__=="__main__":
    unittest.main()
