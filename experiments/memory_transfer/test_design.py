import unittest
import math
import numpy as np
import torch
from core import Net, addresses, derivative, ARMS, unit
from task import history, oracle, parse, encode
from train import profile, setup


class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        setup()

    def test_cases(self):
        for length in (32, 96):
            x, q, y, pos = history(333, length, 128)
            np.testing.assert_equal((x[1::2] != x[::2]).sum((1, 2)), 1)
            self.assertTrue((y[:256:2] != y[1:256:2]).all())
            for i, row in enumerate(x):
                for layout in (0, 1, 2):
                    raw = encode(row, layout)
                    self.assertEqual(oracle(parse(raw), q[i]), (y[i], y[i + 256]))
                self.assertRaises(ValueError, parse, raw[:-1])
                self.assertRaises(ValueError, parse, raw[1:])

    def test_llg(self):
        h = torch.tensor([[0.0, 0.0, 1.0]], dtype=torch.float64)

        def integrate(n):
            m = torch.tensor([[1.0, 0.0, 0.0]], dtype=h.dtype)
            for _ in range(n):
                f = derivative(m, h)
                self.assertAlmostEqual((m * f).sum().item(), 0, places=12)
                self.assertGreater(f[0, 2].item(), 0)
                m = unit(m + f / n)
            exact = torch.tensor(
                [
                    [
                        math.cos(0.5) / math.cosh(0.5),
                        math.sin(0.5) / math.cosh(0.5),
                        math.tanh(0.5),
                    ]
                ],
                dtype=h.dtype,
            )
            return (m - exact).norm().item()

        errors = [integrate(n) for n in [2, 4, 32, 256]]
        self.assertTrue(all(a > b for a, b in zip(errors, errors[1:])))
        self.assertLess(errors[-1], 0.001)
        torch.testing.assert_close(derivative(h, h), torch.zeros_like(h))

    def test_stream(self):
        e, q = [torch.from_numpy(a) for a in history(134, 96, 7)[:2]]
        torch.manual_seed(4)
        m = Net(96, "fusion")
        torch.testing.assert_close(addresses().norm(dim=1), torch.ones(16))
        a = m.matrix(e)
        b = m.incremental(e)[0]
        torch.testing.assert_close(a, b, atol=1e-5, rtol=1e-5)
        u, v = [torch.autograd.grad(t.square().sum(), m.logits)[0] for t in (a, b)]
        torch.testing.assert_close(u, v, atol=1e-4, rtol=1e-4)
        self.assertFalse(torch.allclose(a, m.matrix(e, "all")))
        torch.testing.assert_close(
            m.evidence(e, q), m.evidence(e, q, stream=True), atol=2e-5, rtol=1e-5
        )

    def test_costs(self):
        for w in ARMS:
            shapes = {profile(Net(w, a)) for a in ARMS[w]}
            self.assertEqual(len(shapes), 1)
            self.assertGreater(shapes.pop()[1], 0)
