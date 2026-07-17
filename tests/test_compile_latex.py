import importlib.util
import contextlib
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "latex-pdf" / "scripts" / "compile_latex.py"
SPEC = importlib.util.spec_from_file_location("compile_latex", SCRIPT)
assert SPEC and SPEC.loader
COMPILE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPILE)


class CompileLatexTests(unittest.TestCase):
    def test_preflight_json_has_stable_groups(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--preflight", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertIn(result.returncode, {0, 2})
        payload = json.loads(result.stdout)
        self.assertEqual(
            set(payload), {"platform", "ready", "engines", "bibliography", "pdf_tools"}
        )

    def test_biblatex_defaults_to_biber(self):
        self.assertEqual(COMPILE.detect_bib_tool(r"\usepackage{biblatex}"), "biber")

    def test_biblatex_can_request_bibtex(self):
        source = r"\usepackage[style=numeric,backend=bibtex]{biblatex}"
        self.assertEqual(COMPILE.detect_bib_tool(source), "bibtex")

    def test_cjk_prefers_installed_xelatex(self):
        with mock.patch.object(COMPILE, "has_command", side_effect=lambda name: name == "xelatex"):
            self.assertEqual(COMPILE.choose_engine("auto", "中文"), "xelatex")

    def test_tectonic_uses_relative_child_paths_and_offline_flag(self):
        with mock.patch.object(COMPILE, "run") as run:
            COMPILE.compile_tectonic(
                Path("paper/main.tex"),
                Path("paper/build"),
                shell_escape=False,
                only_cached=True,
                timeout=30,
            )
        command = run.call_args.args[0]
        self.assertIn("main.tex", command)
        self.assertIn("build", command)
        self.assertIn("--only-cached", command)
        self.assertNotIn(str(Path("paper/main.tex").resolve()), command)

    def test_biber_requirement_is_explicit(self):
        with mock.patch.object(COMPILE, "has_command", return_value=False):
            ready, missing = COMPILE.external_bib_ready("tectonic", "biber")
        self.assertFalse(ready)
        self.assertEqual(missing, "biber or tectonic-biber")

    def test_no_engine_reports_a_clear_setup_blocker(self):
        with mock.patch.object(COMPILE, "has_command", return_value=False):
            with self.assertRaisesRegex(SystemExit, "No LaTeX engine found"):
                COMPILE.choose_engine("auto", r"\documentclass{article}")

    def test_command_timeout_is_terminated_and_reported(self):
        expired = subprocess.TimeoutExpired(["tectonic"], timeout=1, output="partial log")
        with mock.patch.object(COMPILE.subprocess, "run", side_effect=expired):
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(SystemExit, "timed out after 1 seconds"):
                    COMPILE.run(["tectonic"], Path("."), timeout=1)


if __name__ == "__main__":
    unittest.main()
