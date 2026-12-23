"""Exercise the math exporter with the Quarto launcher used in Pages CI."""
import html
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "atlas"))
try:
    import offline_math
finally:
    sys.path.pop(0)


class OfflineMathTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("quarto"), "requires the Quarto publication runtime")
    def test_quarto_preserves_large_math_batch(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            # Cross several pipe buffers with distinguishable expressions.
            expressions = [r"x_{%d} < y + 1" % i for i in range(1400)]
            keys = [r'<span class="math inline">\(' + html.escape(expr) + r'\)</span>'
                    for expr in expressions]
            (source / "index.html").write_text("\n".join(keys))
            with patch.object(offline_math.shutil, "which", return_value=None):
                table = offline_math.equations(source)
            self.assertEqual(list(table), keys)
            for key, expr in zip(keys, expressions):
                annotation = re.search(r"<annotation [^>]+>(.*?)</annotation>", table[key])
                self.assertEqual(html.unescape(annotation[1]), expr)

    def test_incomplete_or_reordered_output_cannot_shift_a_citation(self):
        def fake(cmd, **kwargs):
            target = Path(cmd[cmd.index("--output") + 1])
            target.write_text('{"blocks":[]}' if "markdown" in cmd else output)

        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            (source / "index.html").write_text(
                r'<span class="math inline">\(x\)</span><span class="math inline">\(y\)</span>')
            row = '<p><math display="inline"><annotation encoding="application/x-tex">{}</annotation></math></p>'
            with patch.object(offline_math.subprocess, "run", side_effect=fake):
                output = row.format("x")
                with self.assertRaisesRegex(ValueError, "Expected 2 formula rows"):
                    offline_math.equations(source)
                output = row.format("y") + row.format("x")
                with self.assertRaisesRegex(ValueError, "source mismatch"):
                    offline_math.equations(source)
