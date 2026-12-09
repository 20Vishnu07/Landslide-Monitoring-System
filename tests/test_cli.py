import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from landslide_monitoring.__main__ import main


class CommandLineTests(unittest.TestCase):
    def test_default_demo_is_labeled_as_simulation(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main([])
        self.assertEqual(status, 0)
        self.assertIn("SIMULATION - NOT A WARNING", output.getvalue())
        self.assertIn("Weighted score: 54.3%", output.getvalue())
        self.assertIn("Prototype band: MODERATE", output.getvalue())

    def test_incomplete_input_fails_without_emitting_a_score(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "incomplete.json"
            path.write_text(
                json.dumps(
                    {
                        "scenario": "bad-input",
                        "source": "test fixture",
                        "factors": {"deformation": 0.5},
                    }
                ),
                encoding="utf-8",
            )
            stdout = io.StringIO()
            stderr = io.StringIO()
            with (
                contextlib.redirect_stdout(stdout),
                contextlib.redirect_stderr(stderr),
            ):
                status = main(["--input", str(path)])
        self.assertEqual(status, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("missing factors", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
