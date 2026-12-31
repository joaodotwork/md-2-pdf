# md-2-pdf

[![npm version](https://img.shields.io/npm/v/@joaodotwork/md-2-pdf.svg)](https://www.npmjs.com/package/@joaodotwork/md-2-pdf)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A powerful CLI tool to convert Markdown files to PDF with built-in **Mermaid diagram support**. It bridges the gap between GitHub-flavored documentation and professional PDF exports.

## Why md-2-pdf?

Most markdown-to-pdf converters struggle with diagrams or produce poorly formatted documents. `md-2-pdf` is designed to:
- **Preserve Vector Quality:** Renders Mermaid diagrams as PDF vectors (not bitmaps) for lossless scaling.
- **Support GFM Conventions:** Handles lists interrupting paragraphs, task lists, and other GitHub Flavored Markdown features.
- **Professional Typography:** Uses `xelatex` by default for high-quality typesetting with smart page breaking.

## Key Features

- **Mermaid Diagrams:** Automatically detects ````mermaid` blocks and renders them as vector graphics.
- **Smart Formatting:**
  - Standardized 11pt font and optimized line spacing.
  - Interactive, blue clickable links.
  - Automatic widow/orphan protection (keeps headers with content).
  - Wide tables wrap to fit the page — pipe tables with short separator dashes (`|---|---|`) get equal column widths and wrapping cells instead of overflowing.
  - Long inline code (filenames, identifiers) wraps cleanly inside narrow table cells, breaking at `-`, `_`, `.`, and `/` instead of colliding with the next column.
  - Code blocks wrap soft-overflow lines instead of running off the page (via `fvextra` `breaklines`), with a `↪` continuation marker.
  - Unicode-safe monospace font (DejaVu Sans Mono) — box-drawing characters (`│ └── ├──`) and other non-ASCII glyphs render correctly in code blocks.
  - Japanese text (hiragana, katakana, kanji) is detected automatically and typeset with xeCJK using the Harano Aji fonts that ship with TeX Live — Mincho for body text, Gothic for headings and code. Latin-only documents are unaffected. Requires `xelatex`; Korean (Hangul) is not covered yet.
  - Characters the document's font lacks (IPA, Greek, `≥`) are set in STIX Two, which ships with TeX Live, instead of vanishing. Requires `xelatex`. A character no font has gives a warning that names it.
  - Customizable margins and geometry.
- **Multi-Engine Support:** Automatically detects and uses the best available PDF engine (`xelatex`, `pdflatex`, `weasyprint`, or `wkhtmltopdf`).
- **Batch Processing:** Convert single files or entire directories with one command.

## Installation

### Prerequisites

1.  **Node.js 22.13+ & npm** (Required for Mermaid rendering; mermaid-cli is installed with the package)
2.  **Python 3** (Required for the core logic; standard library only, nothing to `pip install`)
3.  **Pandoc** (The engine behind the conversion)
4.  **PDF Engine** (One of the following):
    *   **Recommended:** `xelatex` (Install via [MacTeX](https://tug.org/mactex/) on macOS or `texlive-full` on Linux)
    *   *Alternative:* `weasyprint` (`pip install weasyprint`)

### Install via npm

```bash
npm install -g @joaodotwork/md-2-pdf
```

*Or use `pnpm` / `yarn`:*
```bash
pnpm add -g @joaodotwork/md-2-pdf
```

## Usage

### Single File Conversion

```bash
md-2-pdf manual.md
```
*Creates `manual.pdf` in the same directory.*

### Batch Processing

Convert all markdown files in a directory:

```bash
md-2-pdf ./documentation
```

A file that fails does not stop the others. Failures are listed at the end, and
the exit code is `1` if any file failed or the directory has no markdown files.

### Advanced Options

```bash
# Specify a custom output name
md-2-pdf proposal.md -o Final_Proposal.pdf

# Exit with 1 if characters are missing from the PDF (for scripts and CI)
md-2-pdf proposal.md --strict

# Check if all dependencies are correctly installed
md-2-pdf --check-only
```

`--check-only` takes no input file. It verifies `npx`, `pandoc`, `mmdc` (installing
`@mermaid-js/mermaid-cli` globally if it is missing) and at least one PDF engine,
then prints which engine it found. It exits `0` when everything is present and `1`
with a diagnostic when something is not.

## Mermaid Support

Simply use standard Mermaid syntax in your markdown:

```mermaid
graph TD;
    A[Markdown File] -->|Processor| B(Extract Mermaid);
    B --> C{Render to PDF};
    C -->|Vector| D[High-Quality PDF];
```

The tool will extract these blocks, render them using `mermaid-cli`, and embed them back into the final document seamlessly.

## Troubleshooting

If you encounter issues with PDF generation, ensure `pandoc` and a LaTeX engine (like `xelatex`) are in your PATH. You can verify this by running:

```bash
md-2-pdf --check-only
```

## License

MIT © [Joao Doria de Souza](https://github.com/joaodotwork)
