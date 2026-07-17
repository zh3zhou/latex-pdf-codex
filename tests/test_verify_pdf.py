import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "latex-pdf" / "scripts" / "verify_pdf.py"
SPEC = importlib.util.spec_from_file_location("verify_pdf", SCRIPT)
assert SPEC and SPEC.loader
VERIFY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VERIFY)


class VerifyPdfTests(unittest.TestCase):
    def test_marker_scan_returns_only_present_markers(self):
        self.assertEqual(
            VERIFY.scan_markers("TODO and [?]", ["[?]", "??", "TODO"]),
            ["[?]", "TODO"],
        )

    def test_missing_pdf_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as directory:
            result = VERIFY.verify(
                Path(directory) / "missing.pdf", None, VERIFY.DEFAULT_MARKERS, 5
            )
        self.assertEqual(result["status"], "fail")
        self.assertFalse(result["exists"])

    def test_codex_poppler_wrapper_resolves_to_bundled_executable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "dependencies"
            wrapper = root / "bin" / "override" / "pdftoppm.CMD"
            executable = root / "native" / "poppler" / "Library" / "bin" / "pdftoppm.exe"
            wrapper.parent.mkdir(parents=True)
            executable.parent.mkdir(parents=True)
            wrapper.touch()
            executable.touch()
            with mock.patch.object(VERIFY.shutil, "which", return_value=str(wrapper)):
                resolved = VERIFY.find_pdf_tool("pdftoppm")
        self.assertEqual(resolved, str(executable))


if __name__ == "__main__":
    unittest.main()
