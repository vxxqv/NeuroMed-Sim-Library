"""Exercise the offline example's output path checks in an isolated directory."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "marker_decay.py"


class OutputPathTests(unittest.TestCase):
    def test_invalid_output_never_creates_or_overwrites_a_file(self):
        for name in ("figure", "figure.jpg", "figure.png.txt"):
            with self.subTest(name=name), TemporaryDirectory() as directory:
                target = Path(directory) / name
                for existing in (False, True):
                    with self.subTest(existing=existing):
                        if existing:
                            target.write_bytes(b"original content")
                        result = subprocess.run(
                            [sys.executable, str(EXAMPLE), "--output", name],
                            cwd=directory, capture_output=True, text=True, timeout=20,
                        )
                        self.assertEqual(result.returncode, 2, result.stderr)
                        self.assertIn("--output must name a .png file", result.stderr)
                        if existing:
                            self.assertEqual(target.read_bytes(), b"original content")
                        else:
                            self.assertFalse(target.exists())
