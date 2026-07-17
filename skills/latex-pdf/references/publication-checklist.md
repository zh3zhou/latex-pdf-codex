# Publication-facing PDF checklist

Apply this checklist only when the user intends to share, archive, submit, or publicly release the PDF.

## Source and identity

- Confirm title, author order, affiliations, contact address, acknowledgements, funding, conflicts, license, and intended venue.
- Use the current official venue template only when requested and permitted; a template does not imply acceptance.
- Confirm every bibliography entry against a provided or verified source. Do not infer metadata from memory.
- Keep private full text, credentials, local cache files, and licensed fonts out of the release package unless redistribution is authorized.

## Mechanical checks

- Build from a clean output directory or a known reproducible project command.
- Resolve citations, cross-references, bibliography passes, and missing assets.
- Scan source and extracted PDF text for `[?]`, `??`, TODO, FIXME, internal hashes, draft IDs, placeholder authors, and project-specific forbidden terms.
- Record compiler warnings that affect correctness, fonts, page geometry, references, or accessibility.

## Visual checks

- Inspect the title, abstract, section transitions, equations, wide tables, figures, captions, conclusion, references, and every CJK-heavy page.
- Check clipping, overlaps, blank pages, tiny labels, broken glyphs, low-resolution graphics, table overflow, and inconsistent headers/footers.
- Re-render after the last source change. An older screenshot is not completion evidence.

## Release boundary

- Report the exact PDF, source package, compile command, engine, page count, warnings, and checked pages.
- Distinguish mechanical pass, visual pass, and content/evidence review.
- Obtain explicit user approval before uploading, publishing, submitting, or sharing outside the workspace.
