import unittest
import torch
from torch.nn import functional as F
from models import Model, ARMS, stream, parallel, rotor
from panels import VALUE, PLUS, MINUS, panels


class Controls(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(13)

    def test_stream_and_gradient(self):
        for erase in (True, False):
            args = [
                torch.randn(2, 3, 32, d, dtype=torch.float64, requires_grad=True)
                for d in (8, 8, 8, 1, 1)
            ]
            q, k, v, g, b = args
            inputs = q, F.normalize(k, dim=-1), v, g.sigmoid(), b.sigmoid()
            a = stream(*inputs, erase)
            z = parallel(*inputs, erase)
            torch.testing.assert_close(a, z, atol=1e-11, rtol=1e-11)
            torch.testing.assert_close(
                torch.autograd.grad(a.sum(), args, retain_graph=True),
                torch.autograd.grad(z.sum(), args),
                atol=1e-10,
                rtol=1e-10,
            )
            self.assertFalse(torch.allclose(a, parallel(*inputs, not erase)))

    @torch.no_grad()
    def test_causality(self):
        ids = torch.randint(288, (3, 128))
        other = ids.clone()
        other[:, 61:] = 0
        for arm in ARMS:
            m = Model(arm).eval()
            a = m(ids)
            torch.testing.assert_close(a[:, :61], m(other)[:, :61])
            self.assertFalse(torch.allclose(a[:, 85:], m(other)[:, 85:]))
            if arm == "window":
                torch.testing.assert_close(a[:, -4:], m(ids[:, -32:])[:, -4:])
            if m.blocks[0].recurrent:
                for block in m.blocks:
                    block.streaming = True
                torch.testing.assert_close(a, m(ids), atol=5e-5, rtol=1e-4)

    def test_rotation(self):
        q, h = [F.normalize(torch.randn(30, 4), dim=-1) for _ in range(2)]
        for flag in (False, True):
            torch.testing.assert_close(rotor(q, h, flag).norm(dim=-1), torch.ones(30))
            torch.testing.assert_close(rotor(q, q, flag), q)
            # Antipodal stationary point exposes a false convergence.
            torch.testing.assert_close(rotor(q, -q, flag), q)
        self.assertFalse(torch.allclose(rotor(q, h, True), rotor(q, h, False)))

    def test_neighbor_decoder(self):
        from neighbor import records

        xs, ys, _ = dict(panels())["reverse128"]
        for (target, neighbor), x, y in zip(records(), xs, ys, strict=True):
            i = x[:8].index(x[-1])
            self.assertEqual(int(target) + VALUE, y)
            self.assertEqual(neighbor, str(x[i + 1] - VALUE) if i < 7 else None)

    def test_panels(self):
        p = dict(panels())
        for length in (32, 128):
            a, b = [p[k + str(length)] for k in ("overwrite", "preserve")]
            for x, z, u, v in zip(a[0], b[0], a[1], b[1]):
                self.assertNotEqual(u, v)
                self.assertEqual([i for i in range(length) if x[i] != z[i]], [8])
            for mode in ("recall", "overwrite", "preserve", "reverse"):
                for x, y in zip(*p[mode + str(length)][:2]):
                    n = 10 if mode in ("overwrite", "preserve") else 8
                    pairs = [x[i : i + 2] for i in range(0, n, 2)]
                    lookup = dict(
                        [pair[::-1] for pair in pairs] if mode == "reverse" else pairs
                    )
                    self.assertEqual(lookup[x[-1]], y)
        for name in ("short", "deep", "chain"):
            for x, y in zip(*p[name][:2]):
                stack = []
                for a in reversed(x[:-1]):
                    if a in (PLUS, MINUS):
                        i, j = stack.pop(), stack.pop()
                        stack.append((i + j if a == PLUS else i - j) % 5)
                    elif VALUE <= a < VALUE + 5:
                        stack.append(a - VALUE)
                self.assertEqual(stack, [y - VALUE])
