# TeX runtime setup

Use this reference only after preflight shows a missing engine, bibliography tool, font, package, or PDF inspection tool. Detect the operating system, CPU architecture, existing package managers, and document requirements before recommending a path.

## Decision order

1. Reuse an existing working project command.
2. For a typical paper or smoke test, recommend Tectonic when its package coverage fits.
3. For a Windows desktop user who wants on-demand package management, offer MiKTeX.
4. For a conventional full ecosystem, complex venue template, or broad CJK/font requirements, offer TeX Live; on macOS, offer MacTeX.
5. Do not install more than the user needs merely because it is familiar.

## Tectonic: recommended lightweight start

Tectonic is a single executable powered by XeTeX/TeX Live components. It downloads support files on demand, so the first real build can require network and user-cache access.

Official sources:

- [Installation guide](https://tectonic-typesetting.github.io/book/latest/installation/)
- [Latest GitHub releases](https://github.com/tectonic-typesetting/tectonic/releases/latest)
- [V2 compile reference](https://tectonic-typesetting.github.io/book/latest/v2cli/compile.html)

Offer these options in this order:

- **Direct official release:** select the asset for the detected OS/architecture, extract the executable, place it in a user-approved directory, and add that directory to `PATH` only with approval.
- **Conda, cross-platform:** when Conda is already trusted, propose `conda install -c conda-forge tectonic`.
- **Homebrew, macOS/Linux:** when Homebrew is already trusted, propose `brew install tectonic`.
- **Official remote installer:** the Tectonic docs publish shell and PowerShell download scripts. Show and run such a command only after the user explicitly accepts executing remote code; prefer direct downloads or an existing package manager.

Verify after installation:

```text
tectonic --version
tectonic -X compile --help
```

Then compile a one-page project-representative file. If network access is unavailable and the cache is known to be populated, use `--only-cached`; a cache miss is an environment result, not a malformed manuscript.

Tectonic orchestrates BibTeX and can invoke an external `biber` or `tectonic-biber` for BibLaTeX. When a BibLaTeX document uses Biber, preflight must confirm one of those commands instead of assuming the Tectonic executable contains Biber.

## MiKTeX on Windows

Use the [official MiKTeX installation guide](https://miktex.org/howto/install-miktex). Prefer a per-user installation unless the user explicitly needs a shared machine setup. Recommend the `Ask me first` missing-package policy so package downloads remain visible and approved.

After installation, open a new terminal and check the selected engine and bibliography tools, such as `xelatex --version`, `latexmk --version`, and `biber --version` when relevant.

## TeX Live and MacTeX

- [TeX Live quick install](https://tug.org/texlive/quickinstall.html)
- [TeX Live on Windows](https://tug.org/texlive/windows.html)
- [MacTeX](https://tug.org/mactex/)
- [latexmk on CTAN](https://ctan.org/pkg/latexmk)

Explain that a full TeX Live/MacTeX setup is much larger than Tectonic. Use the official installer or the user's trusted system package manager. Do not select a reduced scheme without confirming that the required engine, packages, fonts, `latexmk`, and bibliography tools remain available.

For a missing `.sty` or class under TeX Live, read the exact filename from the log and identify its package before proposing installation. For example:

```text
tlmgr search --global --file "/missing-file.sty"
```

Do not assume the CTAN package name matches the missing filename.

## Fonts and CJK

- Prefer XeLaTeX or LuaLaTeX when system fonts, Chinese, Japanese, or Korean content is material.
- Identify the requested font and its release license before substituting it.
- Treat missing glyphs, Fontconfig errors, and unreadable CJK output as release blockers even when a PDF file exists.
- Re-render representative CJK pages after every font change because line breaks and table widths can change.

## PDF inspection tools

Compilation and verification are separate. Use an available PDF Skill/tool, Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`), or the optional Python package `pypdf`. Ask before installing missing inspection tools. If no extraction or rendering tool is available, report verification as incomplete rather than passing the PDF.
