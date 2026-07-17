#!/usr/bin/env python3
"""Mechanically inspect a PDF and optionally render its pages for visual review."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


DEFAULT_MARKERS = ["[?]", "??", "TODO", "FIXME"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Mechanically verify a PDF.")
    parser.add_argument("pdf", help="PDF to inspect")
    parser.add_argument("--render-dir", help="Render pages as PNGs with pdftoppm")
    parser.add_argument("--marker", action="append", default=[])
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--json", action="store_true")
    return parser.parse_args()


def extract_with_pypdf(pdf: Path) -> tuple[str, int] | None:
    try:
        from pypdf import PdfReader
    except ImportError:
        return None
    reader = PdfReader(str(pdf))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    return text, len(reader.pages)


def find_pdf_tool(name: str) -> str | None:
    command = shutil.which(name)
    if not command:
        return None
    path = Path(command)
    if path.suffix.lower() in {".cmd", ".bat"} and len(path.parents) >= 3:
        codex_runtime_exe = (
            path.parents[2] / "native" / "poppler" / "Library" / "bin" / f"{name}.exe"
        )
        if codex_runtime_exe.exists():
            return str(codex_runtime_exe)
    return command


def extract_with_pdftotext(pdf: Path, timeout: int) -> str | None:
    command = find_pdf_tool("pdftotext")
    if not command:
        return None
    result = subprocess.run(
        [command, str(pdf), "-"],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=timeout,
    )
    return result.stdout if result.returncode == 0 else None


def render_pages(
    pdf: Path, render_dir: Path, timeout: int
) -> tuple[list[str], str | None]:
    command = find_pdf_tool("pdftoppm")
    if not command:
        return [], "pdftoppm was not found."
    render_dir.mkdir(parents=True, exist_ok=True)
    prefix = render_dir / "page"
    result = subprocess.run(
        [command, "-png", str(pdf), str(prefix)],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=timeout,
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "unknown pdftoppm error").strip()
        return [], f"pdftoppm failed: {detail}"
    pages = [str(path) for path in sorted(render_dir.glob("page-*.png"))]
    if not pages:
        return [], "pdftoppm exited successfully but produced no PNG pages."
    return pages, None


def scan_markers(text: str, markers: list[str]) -> list[str]:
    return [marker for marker in markers if marker in text]


def verify(
    pdf: Path, render_dir: Path | None, markers: list[str], timeout: int
) -> dict[str, object]:
    result: dict[str, object] = {
        "pdf": str(pdf),
        "exists": pdf.exists(),
        "size_bytes": pdf.stat().st_size if pdf.exists() else 0,
        "page_count": None,
        "text_extracted": False,
        "text_characters": 0,
        "unresolved_markers": [],
        "rendered_pages": [],
        "visual_review_required": True,
        "warnings": [],
        "status": "fail",
    }
    if not pdf.exists() or pdf.stat().st_size == 0:
        result["warnings"] = ["PDF is missing or empty."]
        return result

    extracted = extract_with_pypdf(pdf)
    if extracted is not None:
        text, pages = extracted
        result["page_count"] = pages
    else:
        text = extract_with_pdftotext(pdf, timeout)
    if text is not None:
        result["text_extracted"] = True
        result["text_characters"] = len(text)
        result["unresolved_markers"] = scan_markers(text, markers)
    else:
        result["warnings"].append("No pypdf or pdftotext text extraction was available.")

    if render_dir is not None:
        rendered, render_warning = render_pages(pdf, render_dir, timeout)
        result["rendered_pages"] = rendered
        if render_warning:
            result["warnings"].append(render_warning)

    if result["unresolved_markers"]:
        result["status"] = "fail"
    elif not result["text_extracted"] or (render_dir is not None and not result["rendered_pages"]):
        result["status"] = "inconclusive"
    else:
        result["status"] = "pass"
    return result


def main() -> int:
    args = parse_args()
    pdf = Path(args.pdf).expanduser().resolve()
    render_dir = Path(args.render_dir).expanduser().resolve() if args.render_dir else None
    markers = DEFAULT_MARKERS + args.marker
    result = verify(pdf, render_dir, markers, args.timeout)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for key, value in result.items():
            print(f"{key}: {value}")
    return {"pass": 0, "fail": 1, "inconclusive": 2}[str(result["status"])]


if __name__ == "__main__":
    raise SystemExit(main())
