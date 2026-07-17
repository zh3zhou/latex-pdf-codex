#!/usr/bin/env python3
"""Preflight and compile a LaTeX entrypoint with cross-project defaults."""

from __future__ import annotations

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


ENGINE_COMMANDS = ["tectonic", "latexmk", "xelatex", "lualatex", "pdflatex"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preflight or compile LaTeX to PDF.")
    parser.add_argument("tex", nargs="?", help="LaTeX entrypoint, usually main.tex")
    parser.add_argument("--outdir", help="PDF/auxiliary output directory")
    parser.add_argument(
        "--engine",
        choices=["auto", "tectonic", "latexmk", "pdflatex", "xelatex", "lualatex"],
        default="auto",
    )
    parser.add_argument(
        "--bib",
        choices=["auto", "none", "bibtex", "biber"],
        default="auto",
        help="Bibliography backend for direct engines; auto inspects the source.",
    )
    parser.add_argument("--runs", type=int, default=2, help="Direct-engine passes")
    parser.add_argument("--timeout", type=int, default=180, help="Seconds allowed per command")
    parser.add_argument("--shell-escape", action="store_true")
    parser.add_argument(
        "--only-cached",
        action="store_true",
        help="Tectonic only: prohibit network retrieval and use cached resources.",
    )
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--json", action="store_true", help="JSON output for preflight")
    return parser.parse_args()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def command_paths(names: list[str]) -> dict[str, str | None]:
    return {name: shutil.which(name) for name in names}


def has_command(name: str) -> bool:
    return shutil.which(name) is not None


def detect_cjk(source: str) -> bool:
    patterns = [
        r"\\documentclass(?:\[[^\]]*\])?\{ctex",
        r"\\usepackage(?:\[[^\]]*\])?\{ctex",
        r"\\usepackage(?:\[[^\]]*\])?\{xeCJK\}",
        r"[\u3400-\u9fff]",
    ]
    return any(re.search(pattern, source) for pattern in patterns)


def detect_bib_tool(source: str) -> str:
    match = re.search(r"\\usepackage(?:\[([^\]]*)\])?\{biblatex\}", source)
    if match:
        options = match.group(1) or ""
        if re.search(r"(?:^|,)\s*backend\s*=\s*bibtex8?\s*(?:,|$)", options):
            return "bibtex"
        return "biber"
    if re.search(r"\\bibliography\{", source):
        return "bibtex"
    return "none"


def external_bib_ready(engine: str, bib: str) -> tuple[bool, str | None]:
    if bib == "none":
        return True, None
    if engine == "tectonic" and bib == "bibtex":
        return True, None
    if bib == "biber":
        ready = has_command("tectonic-biber") or has_command("biber")
        return ready, None if ready else "biber or tectonic-biber"
    ready = has_command("bibtex")
    return ready, None if ready else "bibtex"


def choose_engine(requested: str, source: str) -> str:
    if requested != "auto":
        if not has_command(requested):
            raise SystemExit(f"Required command not found: {requested}")
        return requested

    needs_cjk = detect_cjk(source)
    bib = detect_bib_tool(source)
    if needs_cjk and has_command("xelatex"):
        return "xelatex"
    if bib == "biber" and has_command("latexmk") and external_bib_ready("latexmk", bib)[0]:
        return "latexmk"
    if has_command("tectonic"):
        return "tectonic"
    if has_command("latexmk"):
        return "latexmk"
    for candidate in ["pdflatex", "xelatex", "lualatex"]:
        if has_command(candidate):
            return candidate
    raise SystemExit(
        "No LaTeX engine found. Install Tectonic, latexmk, pdfLaTeX, XeLaTeX, or LuaLaTeX."
    )


def preflight_payload(tex: Path | None) -> dict[str, object]:
    engines = command_paths(ENGINE_COMMANDS)
    payload: dict[str, object] = {
        "platform": {"system": platform.system(), "machine": platform.machine()},
        "ready": any(engines.values()),
        "engines": engines,
        "bibliography": command_paths(["tectonic-biber", "biber", "bibtex"]),
        "pdf_tools": command_paths(["pdfinfo", "pdftotext", "pdftoppm"]),
    }
    if tex is None:
        return payload
    if not tex.exists():
        payload.update({"ready_for_document": False, "error": f"LaTeX file not found: {tex}"})
        return payload
    source = read_text(tex)
    bib = detect_bib_tool(source)
    try:
        engine = choose_engine("auto", source)
        bib_ready, missing = external_bib_ready(engine, bib)
        payload["document"] = {
            "path": str(tex),
            "contains_cjk": detect_cjk(source),
            "bibliography_backend": bib,
            "recommended_engine": engine,
            "missing_bibliography_command": missing,
        }
        payload["ready_for_document"] = bool(bib_ready)
    except SystemExit as exc:
        payload.update({"ready_for_document": False, "error": str(exc)})
    return payload


def print_preflight(tex: Path | None, as_json: bool) -> int:
    payload = preflight_payload(tex)
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for group in ["engines", "bibliography", "pdf_tools"]:
            print(f"{group}:")
            for name, path in payload[group].items():
                print(f"  {name}: {path or 'not found'}")
        if "document" in payload:
            print("document:")
            for name, value in payload["document"].items():
                print(f"  {name}: {value}")
        if "error" in payload:
            print(f"error: {payload['error']}")
        print(f"ready: {str(payload['ready']).lower()}")
    ready = payload.get("ready_for_document", payload["ready"])
    return 0 if ready else 2


def quote_arg(value: str) -> str:
    return f'"{value}"' if re.search(r"\s", value) else value


def path_from_cwd(path: Path, cwd: Path) -> str:
    try:
        return str(path.relative_to(cwd))
    except ValueError:
        return str(path)


def run(command: list[str], cwd: Path, timeout: int) -> None:
    print("+ " + " ".join(quote_arg(part) for part in command), flush=True)
    try:
        result = subprocess.run(
            command,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        output = exc.stdout or ""
        if isinstance(output, bytes):
            output = output.decode(errors="replace")
        if output:
            print(output, end="" if output.endswith("\n") else "\n")
        raise SystemExit(f"Command timed out after {timeout} seconds: {command[0]}") from exc
    if result.stdout:
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def compile_tectonic(
    tex: Path, outdir: Path, shell_escape: bool, only_cached: bool, timeout: int
) -> None:
    command = [
        "tectonic",
        "-X",
        "compile",
        tex.name,
        "--outdir",
        path_from_cwd(outdir, tex.parent),
        "--keep-logs",
        "--print",
    ]
    if only_cached:
        command.append("--only-cached")
    if shell_escape:
        print("warning: shell escape is not enabled by this Tectonic helper", file=sys.stderr)
    run(command, tex.parent, timeout)


def compile_latexmk(
    tex: Path, outdir: Path, source: str, shell_escape: bool, timeout: int
) -> None:
    engine_flag = "-pdfxe" if detect_cjk(source) else "-pdf"
    command = [
        "latexmk",
        engine_flag,
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-file-line-error",
        f"-outdir={path_from_cwd(outdir, tex.parent)}",
    ]
    if shell_escape:
        command.append("-shell-escape")
    command.append(tex.name)
    run(command, tex.parent, timeout)


def compile_direct(
    tex: Path,
    outdir: Path,
    engine: str,
    bib: str,
    runs: int,
    shell_escape: bool,
    timeout: int,
) -> None:
    command = [
        engine,
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-file-line-error",
        "-synctex=1",
        "-output-directory",
        path_from_cwd(outdir, tex.parent),
    ]
    if shell_escape:
        command.append("-shell-escape")
    command.append(tex.name)
    run(command, tex.parent, timeout)
    if bib != "none":
        aux_stem = outdir / tex.stem
        bib_command = "biber" if bib == "biber" else "bibtex"
        run([bib_command, path_from_cwd(aux_stem, tex.parent)], tex.parent, timeout)
    for _ in range(max(1, runs - 1)):
        run(command, tex.parent, timeout)


def main() -> int:
    args = parse_args()
    tex = Path(args.tex).expanduser().resolve() if args.tex else None
    if args.preflight:
        return print_preflight(tex, args.json)
    if tex is None:
        raise SystemExit("A .tex path is required unless --preflight is used.")
    if not tex.exists():
        raise SystemExit(f"LaTeX file not found: {tex}")
    if tex.suffix.lower() != ".tex":
        raise SystemExit(f"Expected a .tex file, got: {tex}")
    if args.timeout < 1:
        raise SystemExit("--timeout must be at least 1 second.")

    outdir = Path(args.outdir).expanduser().resolve() if args.outdir else tex.parent
    outdir.mkdir(parents=True, exist_ok=True)
    source = read_text(tex)
    engine = choose_engine(args.engine, source)
    bib = detect_bib_tool(source) if args.bib == "auto" else args.bib
    bib_ready, missing = external_bib_ready(engine, bib)
    if not bib_ready:
        raise SystemExit(f"Required bibliography command not found: {missing}")
    if args.only_cached and engine != "tectonic":
        raise SystemExit("--only-cached is supported only with Tectonic.")

    if engine == "tectonic":
        compile_tectonic(tex, outdir, args.shell_escape, args.only_cached, args.timeout)
    elif engine == "latexmk":
        compile_latexmk(tex, outdir, source, args.shell_escape, args.timeout)
    else:
        compile_direct(
            tex, outdir, engine, bib, args.runs, args.shell_escape, args.timeout
        )

    pdf = outdir / f"{tex.stem}.pdf"
    if not pdf.exists():
        raise SystemExit(f"Compilation finished but PDF was not found: {pdf}")
    print(f"PDF: {pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
