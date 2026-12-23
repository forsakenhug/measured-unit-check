from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).with_name("measured_unit_check.py")
PASS = "cdd check: PASS violations=0 at_limit=0 units=1 blocked=false root=. elapsed=1ms\n"
SKIPPED = PASS.replace("units=1", "units=0") + "\nwarning: q.ts: syntax error at 2:1\n"

class CoverageTest(unittest.TestCase):
    def run_check(self, report, minimum=1):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "check.log"
            path.write_bytes(report.encode("utf-8"))
            return subprocess.run(
                [sys.executable, str(TOOL), str(path), "--min-units", str(minimum)],
                capture_output=True, text=True, check=False,
            )

    def test_measured_control(self):
        self.assertEqual(self.run_check(PASS).returncode, 0)

    def test_reported_skip_is_rejected(self):
        result = self.run_check(SKIPPED)
        self.assertEqual(result.returncode, 1)
        self.assertIn("measured 0 units", result.stderr)
        self.assertIn("syntax error", result.stderr)

    def test_partial_with_one_measured_unit(self):
        self.assertEqual(self.run_check(PASS + " warning: second.ts: syntax error\n").returncode, 1)

    def test_explicit_floor(self):
        self.assertEqual(self.run_check(PASS, 2).returncode, 1)

    def test_over_limit_in_report_only_mode(self):
        self.assertEqual(self.run_check(PASS.replace("PASS violations=0", "FAIL violations=1")).returncode, 1)

    def test_concatenated_runs_rejected(self):
        self.assertEqual(self.run_check(PASS + PASS).returncode, 2)

    def test_missing_headline_rejected(self):
        self.assertEqual(self.run_check("unrelated output").returncode, 2)

    def test_nonpositive_floor_rejected(self):
        self.assertEqual(self.run_check(PASS, 0).returncode, 2)

    def test_windows_bom_and_crlf(self):
        self.assertEqual(self.run_check("\ufeff" + PASS.replace("\n", "\r\n")).returncode, 0)
