"""Run here with python -B -m unittest -v test_lab. Torch is needed for update checks."""
import math
import unittest
from copy import deepcopy
from journeys import *


class Data(unittest.TestCase):
    def test_all_labels_and_format_trap(self):
        for part in partition().values():
            for j in part:
                for reverse in (True, False):
                    winners = [s for s in VOCAB if accepts(j, s, reverse)]
                    self.assertEqual(winners, ["@" + destination(j, reverse)])
                    self.assertFalse(accepts(j, winners[0] + " extra", reverse))
        self.assertFalse(accepts(("6", "east", "stay", "stay"), "@6"))

    def test_overlap(self):
        splits = partition()
        splits["train"][1] = splits["test"][0]
        with self.assertRaises(ValueError):
            require_partition(splits)

    def test_reject_corrupt_results(self):
        from verify import saved, verify
        for key, value in (("parent", "random"), ("rows", 1), ("weights", "00")):
            record = saved()
            record["runs"]["13"]["sft"][key] = value
            with self.assertRaises(ValueError):
                verify(record)
        record = saved()
        record["runs"]["13"]["sft"]["metrics"]["answers"][0] = "@3"
        with self.assertRaises(ValueError):
            verify(record)

    def test_response_mask(self):
        j = ("6", "east", "stay", "stay")
        x = [ID[t] for t in ("ask", *j)]
        self.assertEqual(list(examples(j, "ask")), [(x, ID["@0"])])
        route = list(examples(j, "route"))
        self.assertEqual([VOCAB[y] for _, y in route], [*j, "0", "<end>"])
        self.assertEqual(route[0][0], [0]*4+[ID["route"]])
        self.assertEqual(route[4][0], [ID["route"], *x[1:]])
        self.assertEqual(list(examples(j, "detour"))[0][1], ID["@5"])


class Lessons(unittest.TestCase):
    def test_position_diagnostics(self):
        from positions import check, grammar
        from verify import saved
        data = json.loads((HERE/"positions.json").read_bytes())
        check(data, saved())
        self.assertAlmostEqual(sum(grammar())/6, 1.197942860685826)
        data["runs"]["13"]["test"]["nats"][3] = 0
        with self.assertRaises(ValueError):
            check(data, saved())

    def test_optimizer(self):
        from steps import descent, clipped, weighted_microbatches, resume
        self.assertEqual(descent(2)[1][0], 6)
        self.assertEqual(descent(2.5)[-1][1], 115.330078125)
        self.assertLess(descent(.5)[-1][1], .02)
        self.assertEqual(weighted_microbatches((2, 12), (2, 3)), 2.8)
        self.assertAlmostEqual(math.hypot(*clipped((3, 4), 2)), 2)
        self.assertEqual([resume(4), resume(0)], [1.54, 1.9])
        with self.assertRaises(ValueError):
            clipped([float("inf")], 2)

    def test_mask_boundary(self):
        from steps import assistant_targets
        prompt = ["ask", "0", "east", "east", "east"]
        answer = ["@3"]
        self.assertEqual(assistant_targets(prompt, answer, [0]*5+[1]), [-100]*5+answer)
        for broken in ([1]*6, [0]*6, [0]*4+[1, 0], [0]*5):
            with self.assertRaises(ValueError):
                assistant_targets(prompt, answer, broken)

    def test_preference(self):
        from steps import dpo_margin_loss
        self.assertAlmostEqual(dpo_margin_loss(.2, .1, .2, .1), math.log(2))
        self.assertAlmostEqual(dpo_margin_loss(.4, .05, .2, .1), math.log(1.5))
        self.assertAlmostEqual(dpo_margin_loss(.08, .01, .2, .1), math.log(1.5))

    def test_probes_and_pairs(self):
        from steps import probe_step, paired
        empirical, exact = probe_step()
        self.assertAlmostEqual(empirical, 1.4)
        self.assertAlmostEqual(empirical, exact)
        self.assertEqual(next(paired("sft", "adapter")), ("13", 2, 3, 3, 19))
        self.assertEqual([a-b for seed, both, a, b, neither in paired("imitation", "preference")],
                         [4, 5, 10])

    def test_policy(self):
        from steps import clipped_surrogate, group_advantages
        self.assertEqual(clipped_surrogate(1.5, 2), 2.4)
        self.assertEqual(clipped_surrogate(1.5, -2), -3)
        self.assertEqual(group_advantages([1]*4), [0]*4)
        self.assertEqual(group_advantages([0, 0, 1, 1]), [-1, -1, 1, 1])


class Updates(unittest.TestCase):
    def setUp(self):
        import torch
        self.torch = torch
        torch.set_num_threads(1)
        torch.manual_seed(100)

    def test_one_step(self):
        t = self.torch
        w = t.tensor(0., dtype=t.float64, requires_grad=True)
        loss = t.nn.functional.softplus(-w)
        loss.backward()
        h = 1e-5
        finite = (math.log1p(math.exp(-h)) - math.log1p(math.exp(h))) / (2*h)
        self.assertAlmostEqual(w.grad.item(), finite, places=8)
        self.assertAlmostEqual(w.grad.item(), -.5)
        self.assertLess(math.log1p(math.exp(-.1)), loss.item())
        self.assertGreater(math.log1p(math.exp(.1)), loss.item())

    def test_accumulation_and_restart(self):
        from train import Model, batch, identity
        t = self.torch
        x, y = batch(partition()["train"][:5], "ask")
        a = Model()
        b = deepcopy(a)
        opt = t.optim.AdamW(a.parameters(), lr=.003, weight_decay=0)
        f = t.nn.functional.cross_entropy
        f(a(x), y).backward()
        for s in (slice(0, 2), slice(2, 5)):
            (f(b(x[s]), y[s], reduction="sum") / 5).backward()
        for p, q in zip(a.parameters(), b.parameters()):
            t.testing.assert_close(p.grad, q.grad)
        opt.step()
        full, reset = deepcopy(a), deepcopy(a)
        restored, fresh = [t.optim.AdamW(m.parameters(), lr=.003, weight_decay=0) for m in (full, reset)]
        restored.load_state_dict(deepcopy(opt.state_dict()))
        for model, optimizer in ((a, opt), (full, restored), (reset, fresh)):
            optimizer.zero_grad()
            f(model(x[1:]), y[1:]).backward()
            optimizer.step()
        self.assertEqual(identity(a), identity(full))
        self.assertNotEqual(identity(a), identity(reset))

    def test_adapter_and_reference(self):
        from train import Model, batch, margin
        model = Model()
        x, y = batch(partition()["train"][:4], "ask")
        base = model(x).detach()
        model.adapter()
        self.torch.testing.assert_close(model(x), base)
        self.assertEqual(sum(p.numel() for p in model.parameters() if p.requires_grad), 344)
        self.torch.testing.assert_close(margin(base, y), margin(base.log_softmax(-1), y))

    def test_equal_rewards_no_signal(self):
        from train import reinforce
        t = self.torch
        x = t.zeros(4, len(VOCAB))
        x[:, ID["<pad>"]] = 1000
        x.requires_grad_()
        loss, total = reinforce(x, partition()["train"][:4], t.Generator().manual_seed(1))
        loss.backward()
        self.assertEqual(total, 0)
        self.assertEqual(x.grad.abs().sum().item(), 0)


if __name__ == "__main__":
    unittest.main()
