"""Numerical cache controls. No model weights required."""

import unittest
from kv import KVCache, mx, transform


class Cache(unittest.TestCase):
    def setUp(self):
        self.cache = KVCache()
        a = mx.broadcast_to(
            mx.arange(1024, dtype=mx.float16)[None, None, :, None], (1, 1, 1024, 128)
        )
        self.cache.update_and_fetch(a, a)
        mx.eval(self.cache.keys)

    def test_window(self):
        for keep in (0, 64):
            c = transform(self.cache, "pins" if keep else "rolling", list(range(keep)))
            self.assertEqual(c.offset, 1024)
            self.assertEqual(c.nbytes, self.cache.nbytes // 2)
            for n in (21, 2, 1):
                mask = c.make_mask(n)
                self.assertTrue(
                    all(sum(row) == 512 and all(row[:keep]) for row in mask.tolist())
                )
                new = mx.broadcast_to(
                    mx.arange(c.offset, c.offset + n, dtype=mx.float16)[
                        None, None, :, None
                    ],
                    (1, 1, n, 128),
                )
                key, _ = c.update_and_fetch(new, new)
                for i, row in enumerate(mask.tolist()):
                    visible = [
                        int(v) for v, flag in zip(key[0, 0, :, 0].tolist(), row) if flag
                    ]
                    end = c.offset - n + i + 1
                    self.assertEqual(
                        visible, list(range(keep)) + list(range(end - 512 + keep, end))
                    )
                self.assertEqual(c.keys.shape[2], 512)

    def test_mixed(self):
        c = transform(self.cache, "mixed", [])
        self.assertEqual(c.offset, 1024)
        a = self.cache.keys[:, :, :5, :]
        k, _ = c.update_and_fetch(a, a)
        self.assertEqual(c.offset, 1029)
        self.assertEqual(
            c.make_mask(2, return_array=True, window_size=None).shape, (2, 1031)
        )
        self.assertTrue(
            mx.array_equal(k[:, :, 768:1024, :], self.cache.keys[:, :, 768:, :]).item()
        )
        self.assertEqual(self.cache.offset, 1024)

    def test_sizes(self):
        for arm, size in zip(
            ["ordinary", "four", "eight", "mixed"],
            [1, 9 / 32, 17 / 32, 0.25 + 0.75 * 9 / 32],
        ):
            c = transform(self.cache, arm, [])
            self.assertEqual(c.nbytes, self.cache.nbytes * size)
            self.assertEqual(c.offset, 1024)


if __name__ == "__main__":
    unittest.main()
