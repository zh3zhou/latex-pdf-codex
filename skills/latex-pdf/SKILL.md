---
name: latex-pdf
description: Guide LaTeX runtime setup, generate or repair TeX/BibTeX sources, compile documents, diagnose engine and package failures, and mechanically and visually verify resulting PDFs. Use when Codex works on .tex, .bib, academic manuscripts, reports, Beamer slides, equations, tables, figures, Chinese/CJK documents, Tectonic, latexmk, xelatex, lualatex, pdflatex, bibtex, biber, or a missing TeX installation. Do not silently install system software, enable shell escape, delete caches, or publish documents.
---

# LaTeX PDF

Move the user from a LaTeX source or document idea to a reproducible, inspected PDF. Lead setup in plain language so the user does not need to understand TeX distributions before starting.

## Start with the project and the user

1. Read the nearest `AGENTS.md`, README, build notes, existing `.tex`, `.bib`, `latexmkrc`, `Makefile`, `Tectonic.toml`, figures, and output conventions.
2. Ask what the document is for only when the answer changes the template, engine, language, or release requirements. Do not make the user choose an engine by name unless they want to.
3. Preserve the project's build command and source layout when they already work.
4. Never invent citations, results, author metadata, package versions, or venue requirements. Treat public upload and submission as separate human approvals.

## Preflight before installing

Run the bundled helper from the plugin root:

```powershell
python "skills/latex-pdf/scripts/compile_latex.py" --preflight --json
python "skills/latex-pdf/scripts/compile_latex.py" "paper/main.tex" --preflight --json
```

If the plugin is installed in the Codex cache, resolve this Skill's actual directory and run `scripts/compile_latex.py` there. Do not assume a username-specific path.

If no suitable engine is ready, read [references/runtime-setup.md](references/runtime-setup.md). Recommend the smallest option that fits the document, explain download/cache/PATH implications, and obtain explicit approval before installing or changing the machine. Prefer official release pages or an already trusted package manager. Never silently run a downloaded shell or PowerShell script.

## Generate or repair sources

- Use a single `.tex` for a short note; use `main.tex`, `sections/`, `figures/`, and `references.bib` for a paper.
- Use XeLaTeX/LuaLaTeX or compatible `ctex`/`xeCJK` patterns for Chinese/CJK. Do not force pdfLaTeX onto a CJK document.
- Keep figures and bibliography paths inside the document tree when possible, especially for Tectonic external-tool compatibility.
- Preserve claim meaning across prose, captions, equations, tables, and references.
- Leave explicit TODOs for missing human-owned metadata during drafting, but block public delivery until they are resolved.

## Compile reproducibly

Prefer the project's command. Otherwise run:

```powershell
python "skills/latex-pdf/scripts/compile_latex.py" "paper/main.tex" --outdir "paper/build"
```

Useful variants:

```powershell
python "skills/latex-pdf/scripts/compile_latex.py" "main.tex" --engine tectonic
python "skills/latex-pdf/scripts/compile_latex.py" "main.tex" --engine tectonic --only-cached
python "skills/latex-pdf/scripts/compile_latex.py" "main.tex" --engine latexmk --bib auto
python "skills/latex-pdf/scripts/compile_latex.py" "main.tex" --timeout 300
```

The helper keeps auxiliaries in the output directory, uses relative child paths to avoid Windows non-ASCII path failures, captures nested compiler output safely, and terminates a compiler command when its timeout expires. `--only-cached` is Tectonic-only and should be used only when its resource cache has already been provisioned.

Enable `--shell-escape` only when the document explicitly requires it and the user approves the security consequence. Do not delete/reset a TeX cache to fix a build without permission.

## Diagnose the first real failure

1. Separate environment failures from source failures: missing binary, cache/network denial, missing output directory, font discovery, and missing renderer are not TeX syntax errors.
2. Read the first `!`, `LaTeX Error`, package error, undefined control sequence, missing file, font error, or bibliography-tool error in the log.
3. Rerun required passes before editing an undefined citation or reference.
4. Locate missing local assets instead of fabricating replacements.
5. With Tectonic, retry with approved cache/network access; use `--only-cached` to test an existing cache, not to install packages.

## Verify the PDF

Run the mechanical verifier when its optional PDF dependencies are available:

```powershell
python "skills/latex-pdf/scripts/verify_pdf.py" "paper/build/main.pdf" --json
python "skills/latex-pdf/scripts/verify_pdf.py" "paper/build/main.pdf" --render-dir "paper/build/rendered" --json
```

Then visually inspect the title, abstract, representative body pages, equations, every high-risk table/figure, conclusion, references, and all CJK-heavy pages. Mechanical checks do not prove visual quality. Read [references/publication-checklist.md](references/publication-checklist.md) before calling a public or submission-facing PDF ready.

## Report completion evidence

Report the source entrypoint, final PDF path, engine, exact command, page count when available, unresolved compiler warnings, marker scan, rendered pages, and pages actually inspected. If output could not be produced or checked, report the precise blocker and log path. Never upload, submit, or publish without explicit approval.
