# Release validation

Validation date: 2026-07-17.

## Result

- 14 unit/contract tests passed, including engine selection, BibLaTeX backend detection, missing-engine behavior, command timeout handling, Tectonic offline-cache forwarding, Codex Poppler wrapper resolution, unresolved-marker scanning, manifest wiring, and marketplace metadata.
- `quick_validate.py skills/latex-pdf` passed.
- `validate_plugin.py .` passed.
- Document preflight detected Windows/AMD64, Tectonic, the absence of Biber/BibTeX, and correctly marked the bibliography-free smoke document ready with Tectonic.
- The bundled helper compiled `examples/smoke/main.tex` with Tectonic's existing cache. Output: `examples/smoke/build/main.pdf`, 1 page, 19,734 bytes.
- The verifier extracted 541 characters, found no `[?]`, `??`, TODO, or FIXME markers, and rendered `page-1.png`.
- The rendered page was visually inspected at original resolution. Title, abstract, section hierarchy, equation, margins, and page number were readable with no clipping, overlap, blank-page, or glyph defect.
- Tectonic emitted a local Fontconfig default-config warning. It did not prevent the standard Latin fonts in this fixture from rendering; the warning would remain a blocker for an uninspected CJK or custom-font deliverable.

## Required checks

```text
python -m unittest discover -s tests -v
python <skill-creator>/scripts/quick_validate.py skills/latex-pdf
python <plugin-creator>/scripts/validate_plugin.py .
python skills/latex-pdf/scripts/compile_latex.py examples/smoke/main.tex --outdir examples/smoke/build --engine tectonic --only-cached
python skills/latex-pdf/scripts/verify_pdf.py examples/smoke/build/main.pdf --render-dir examples/smoke/build/rendered --json
```

The smoke compile used `--only-cached` because this environment's Tectonic cache was already provisioned. This proves the repository helper and local cache path, not a fresh first-run download. The Skill therefore treats network/cache provisioning as a separate guided setup step and never reports an offline cache miss as malformed LaTeX.
