import hashlib
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/lean-work/scripts/log_digest.py"
spec = importlib.util.spec_from_file_location("log_digest", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class DigestTests(unittest.TestCase):
    def run_digest(self, data, **kwargs):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.log"
            path.write_bytes(data)
            result = module.digest(path, **kwargs)
            self.assertEqual(path.read_bytes(), data)
            self.assertIn(hashlib.sha256(data).hexdigest(), result)
            return result

    def test_failure_in_middle_and_tail_are_preserved(self):
        lines = [f"routine {i}" for i in range(1000)]
        lines[500] = "ERROR: database unavailable"
        lines[-1] = "exit status 1"
        result = self.run_digest("\n".join(lines).encode())
        self.assertIn("501: ERROR: database unavailable", result)
        self.assertIn("500: routine 499", result)
        self.assertIn("502: routine 501", result)
        self.assertIn("1000: exit status 1", result)
        self.assertLess(len(result), 3000)

    def test_empty(self):
        self.assertIn("0 lines", self.run_digest(b""))

    def test_binary_ansi_unicode_and_long_line(self):
        result = self.run_digest(b"\x1b[31mERROR\x1b[0m \xff\x00" + "错误".encode() * 1000)
        self.assertNotIn("\x1b", result)
        self.assertNotIn("\x00", result)
        self.assertIn("line clipped", result)
        self.assertLess(len(result), 2000)

    def test_many_errors_are_bounded_and_omissions_explicit(self):
        result = self.run_digest(b"ERROR failure\n" * 1000, max_lines=12)
        self.assertIn("SHOWN: 12 lines; OMITTED: 988 lines", result)
        self.assertIn("1000: ERROR failure", result)

    def test_small_log_is_complete(self):
        result = self.run_digest(b"hello\nworld\n")
        self.assertIn("OMITTED: 0 lines", result)
        self.assertIn("1: hello\n2: world", result)

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            self.run_digest(b"test", max_lines=1)

    def test_missing_file_cli_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            process = subprocess.run([sys.executable, str(SCRIPT), str(Path(directory) / "missing")], capture_output=True)
        self.assertEqual(process.returncode, 2)
        self.assertIn(b"log-digest:", process.stderr)

    def test_osc_sequences_and_ascii_control_chars_stripped(self):
        data = b"\x1b]8;;https://example.com\x07ERROR link\x1b]8;;\x07\x07\x7f\n"
        result = self.run_digest(data)
        self.assertNotIn("\x1b", result)
        self.assertNotIn("https://example.com", result)
        self.assertIn("1: ERROR link", result)

    def test_high_signal_errors_not_crowded_out_by_warnings(self):
        lines = ["WARNING: minor deprecation"] * 100
        lines.extend(f"routine {i}" for i in range(100))
        lines[150] = "ERROR: critical failure"
        result = self.run_digest("\n".join(lines).encode(), max_lines=20)
        self.assertIn("151: ERROR: critical failure", result)

    def test_tail_overlap_does_not_waste_middle_budget(self):
        lines = [f"routine {i}" for i in range(15)]
        lines[4] = "WARNING: early warning"
        lines[10] = "ERROR: middle hit 1"
        lines[11] = "ERROR: middle hit 2"
        lines[12] = "ERROR: tail hit 1"
        lines[13] = "ERROR: tail hit 2"
        lines[14] = "ERROR: tail hit 3"
        result = self.run_digest("\n".join(lines).encode(), max_lines=12)
        self.assertIn("5: WARNING: early warning", result)
        self.assertIn("11: ERROR: middle hit 1", result)
        self.assertIn("SHOWN: 12 lines; OMITTED: 3 lines", result)

    def test_directory_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                module.digest(directory)

    def test_warning_after_high_error_preserves_error_priority(self):
        lines = ["routine"] * 20
        lines[5] = "ERROR: critical failure"
        lines[6] = "WARNING: context warning"
        lines[7] = "routine after warning"
        result = self.run_digest("\n".join(lines).encode(), max_lines=12)
        self.assertIn("6: ERROR: critical failure", result)
        self.assertIn("7: WARNING: context warning", result)

    def test_clipped_line_never_exceeds_width(self):
        result = self.run_digest(("x" * 1000).encode(), width=40)
        line = next(line for line in result.splitlines() if line.startswith("1: "))
        self.assertLessEqual(len(line.split(": ", 1)[1]), 40)
        self.assertIn("line clipped", line)


if __name__ == "__main__":
    unittest.main()
