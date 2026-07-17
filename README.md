# LaTeX PDF for Codex

An agent-guided LaTeX setup, compilation, debugging, and PDF verification project for Codex. It is distributed both as the reusable `$latex-pdf` Skill and as the installable `latex-pdf-codex` plugin.

The intended experience is simple: tell Codex what document you want. The agent inspects the project, checks the available TeX tools, explains the smallest suitable setup, asks before installing anything, builds the PDF, diagnoses failures, and verifies the result.

本项目推荐让 Agent 带你完成部署和使用，而不是要求用户先自行学习 TeX 发行版、环境变量或编译参数。推荐交互默认使用中文；需要英文时，在第一条消息中说明即可。

> Community project by `zh3zhou`. It is not an OpenAI, Tectonic, TeX Live, MiKTeX, or CTAN official distribution.

## 推荐方式：让 Agent 带你部署和使用

Clone 本仓库或安装插件后，新建一个 Codex 任务，直接使用下面的中文提示词：

```text
使用 $latex-pdf，默认用中文和我交流。先检查这个项目和我的 LaTeX 环境，并告诉我你能做什么。如果缺少运行环境，请推荐最小且合适的方案，一次只引导我完成一个部署决定。下载软件、修改 PATH、启用 shell escape 或公开文件前先征求我的同意。然后生成或修复 LaTeX、编译 PDF，并检查文本和页面版式。
```

如需英文，可使用：

```text
Use $latex-pdf and communicate in English. Inspect this project and my LaTeX environment first, then explain what you can do. If a runtime is missing, recommend the smallest suitable option and guide me through installation one decision at a time. Ask before downloading software, changing PATH, enabling shell escape, or publishing anything. Then generate or repair the LaTeX, compile the PDF, and verify the text and page layout.
```

你不需要在开始前自行掌握 TeX 发行版或编译参数；Agent 会先检查，再解释和引导。

## What it does

- explains Tectonic, MiKTeX, TeX Live/MacTeX, and existing project toolchains in user-facing language;
- detects installed engines, bibliography tools, and PDF inspection tools;
- recommends an engine from the actual document, including CJK and BibLaTeX requirements;
- generates or repairs modular LaTeX and bibliography sources without inventing citations;
- compiles with Tectonic, latexmk, XeLaTeX, LuaLaTeX, or pdfLaTeX;
- separates environment failures from TeX-source failures;
- scans PDF text for unresolved markers and renders pages for visual review;
- keeps installation, shell escape, cache deletion, and public release human-approved.

It does not guarantee scientific correctness, venue compliance, complete accessibility, or successful compilation of every private template. PDF existence alone is never treated as visual QA.

## Install as a plugin

The repository includes a Codex marketplace manifest. With Codex CLI:

```text
codex plugin marketplace add zh3zhou/latex-pdf-codex
codex plugin add latex-pdf-codex@latex-pdf-codex
```

Start a new Codex task after installation. In the ChatGPT desktop app, restart if necessary, open **Plugins**, choose **LaTeX PDF for Codex**, and install or enable it.

For local development from a clone:

```text
codex plugin marketplace add .
codex plugin add latex-pdf-codex@latex-pdf-codex
```

The plugin contains no MCP server, API key, telemetry, or background service. Its reusable workflow lives in [`skills/latex-pdf/`](skills/latex-pdf/).

## Install only the Skill

If you do not want the plugin wrapper, ask Codex:

```text
Use $skill-installer to install the latex-pdf skill from https://github.com/zh3zhou/latex-pdf-codex/tree/main/skills/latex-pdf.
```

Start a new task if the Skill does not appear immediately.

## Tectonic: recommended lightweight start

Tectonic is usually the smallest first option for an ordinary paper or report. It is a single executable and retrieves TeX support files on demand, so the first build may require network and user-cache access.

The agent checks the operating system and offers an official path:

- direct binary from the [latest Tectonic release](https://github.com/tectonic-typesetting/tectonic/releases/latest);
- `conda install -c conda-forge tectonic` when Conda is already trusted;
- `brew install tectonic` when Homebrew is already trusted;
- the official remote installer only after the user explicitly accepts executing that downloaded script.

The authoritative options are in the [Tectonic installation guide](https://tectonic-typesetting.github.io/book/latest/installation/). Verify an installation with:

```text
tectonic --version
tectonic -X compile --help
```

For complex venue templates, a full package ecosystem, or demanding CJK/font workflows, the agent may recommend [MiKTeX](https://miktex.org/howto/install-miktex), [TeX Live](https://tug.org/texlive/quickinstall.html), or [MacTeX](https://tug.org/mactex/) instead.

## Manual commands

Python 3.10+ is recommended for the bundled helpers. The compiler helper itself uses only the standard library.

```text
python skills/latex-pdf/scripts/compile_latex.py --preflight --json
python skills/latex-pdf/scripts/compile_latex.py paper/main.tex --preflight --json
python skills/latex-pdf/scripts/compile_latex.py paper/main.tex --outdir paper/build
python skills/latex-pdf/scripts/verify_pdf.py paper/build/main.pdf --json
```

`verify_pdf.py` uses `pypdf` or Poppler when available. It reports `inconclusive` rather than passing when it cannot extract requested text or render requested pages. Visual review remains an agent/human step.

## Project structure

```text
.
├── .codex-plugin/plugin.json        # plugin manifest
├── .agents/plugins/marketplace.json # Git-backed marketplace entry
├── skills/latex-pdf/                # reusable Skill: source of truth
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   ├── references/
│   └── scripts/
├── examples/smoke/main.tex
├── tests/
├── AGENTS.md
└── VALIDATION.md
```

## Validation

From the repository root:

```text
python -m unittest discover -s tests -v
python skills/latex-pdf/scripts/compile_latex.py --preflight --json
```

Release evidence, the real smoke compile command, PDF text scan, and visual inspection result are recorded in [`VALIDATION.md`](VALIDATION.md).

## 中文说明

这是一个面向 Codex 的 LaTeX/PDF 独立项目。最推荐的用法不是先自己研究 TeX 部署，而是安装插件后直接让 `$latex-pdf` 检查环境、解释选择并逐步带你完成。Agent 在下载软件、修改 `PATH`、启用 `shell-escape`、删除缓存或公开文件前都会再次询问。

普通英文论文可优先尝试 Tectonic；Windows 用户也可选择 MiKTeX；复杂投稿、完整宏包生态和 CJK 项目可选择 TeX Live/MacTeX。项目本身不捆绑 TeX 发行版，也不会静默运行网络安装脚本。

## License

[MIT](LICENSE). Third-party TeX engines, packages, templates, fonts, and documents retain their own licenses.
