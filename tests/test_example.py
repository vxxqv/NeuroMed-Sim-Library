import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "marker_decay.py"
CASE_GROUPS = ("Benzodiazepines", "Gabapentinoids", "NMDAs", "SNRIs", "SSRIs", "Stimulants")


class ExampleTests(unittest.TestCase):
    def test_fictional_trace_checkpoints(self):
        example_trace = runpy.run_path(str(EXAMPLE))["example_trace"]
        ticks, fractions = example_trace()
        self.assertEqual(ticks, tuple(range(17)))
        self.assertEqual(len(fractions), len(ticks))
        self.assertEqual(fractions[::4], (1, 0.5, 0.25, 0.125, 0.0625))
        self.assertTrue(all(left > right > 0 for left, right in zip(fractions, fractions[1:])))

    def test_cli_saves_a_valid_png_without_a_display_or_key(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "marker figure.png"
            env = os.environ.copy()
            for key in ("DISPLAY", "WAYLAND_DISPLAY", "MPLBACKEND", "OPENAI_API_KEY"):
                env.pop(key, None)
            env["MPLCONFIGDIR"] = directory
            subprocess.run(
                [sys.executable, str(EXAMPLE), "--output", output.name],
                cwd=directory, env=env, check=True, capture_output=True, timeout=60,
            )
            with Image.open(output) as image:
                self.assertEqual(image.format, "PNG")
                self.assertEqual(image.size, (864, 528))
                image.verify()

    def test_existing_case_scripts_parse_without_running(self):
        for group in CASE_GROUPS:
            scripts = sorted((ROOT / group).rglob("*.py"))
            self.assertTrue(scripts, f"No scripts found in {group}")
            for script in scripts:
                with self.subTest(script=script.relative_to(ROOT)):
                    compile(script.read_bytes(), str(script), "exec")


if __name__ == "__main__":
    unittest.main()
