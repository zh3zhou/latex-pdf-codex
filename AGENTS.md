<!-- agent-friendly-bootstrap:start -->
## Agent-Friendly Project Entry

- State: settled
- Purpose: Distribute an agent-guided LaTeX setup, compilation, debugging, and PDF verification workflow as a Codex Skill and plugin.
- Run entry: `python skills/latex-pdf/scripts/compile_latex.py --preflight --json`
- Native commands: `python -m unittest discover -s tests -v`; `python skills/latex-pdf/scripts/compile_latex.py examples/smoke/main.tex --outdir examples/smoke/build`; `python skills/latex-pdf/scripts/verify_pdf.py examples/smoke/build/main.pdf --json`
- Deterministic validation: `python -m unittest discover -s tests -v`
- Generated paths: `examples/smoke/build/`, `tmp/`
- Sensitive paths: user manuscripts, bibliography databases, fonts, TeX caches, credentials, and unpublished PDFs supplied at runtime; do not commit or publish them by default.
- Maintenance: Update this block when these confirmed engineering facts change; preserve content outside the markers.
<!-- agent-friendly-bootstrap:end -->
