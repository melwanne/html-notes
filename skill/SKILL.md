---
name: pdf-to-html-teacher
description: Convert PDF documents into a single self-contained HTML presentation with crisp high-resolution page renders and optional expert SRE/teacher explanations per slide. Use when the user wants a PDF turned into a visual HTML deck, when text in markdown-converted PDFs is blurry or unreadable, or when they ask for the slides to be explained like an expert teacher.
---

# PDF to HTML Teacher

Convert any PDF into one portable HTML file where every page is rendered as a
**high-resolution PNG** (crisp text, no JPEG blur) and embedded as a base64 data
URI — no external files, works offline, opens in any browser.

The agent then acts as an **expert SRE (10+ years) teaching students**: each
slide gets a brief explanation of what is on it and why it matters in real
operations. See [EXPLANATION-STYLE.md](references/EXPLANATION-STYLE.md) for the
exact voice and format.

## Why not the pdf-to-markdown skill?

| | pdf-to-markdown | this skill |
|---|---|---|
| Output | `.md` + images folder | **one `.html` file** |
| Image fidelity | extracted embedded images, JPEG re-encode possible | **full pages rendered as PNG at configurable zoom** |
| Text clarity | degrades with compression | **crisp (vector→PNG render)** |
| Explanations | none | **agent-authored SRE/teacher notes per page** |

## Environment Setup

Reuse the pdf-to-markdown venv (already has PyMuPDF) or create one:

```bash
test -d ~/.claude/skills/pdf-to-markdown/.venv || \
  (cd ~/.claude/skills/pdf-to-markdown && uv venv .venv && uv pip install --python .venv/bin/python pymupdf)
# Pillow enables the compact WebP format (default); PNG works without it:
~/.claude/skills/pdf-to-markdown/.venv/bin/python -m pip install --quiet pillow
```

## Workflow

> Multiple PDFs can be compiled into **one deck** by passing several inputs
> (a trailing `.html` argument is treated as the output path). Each input
> becomes a 📦 part with its own banner in the contents list.

### Step 1 — Generate the HTML skeleton + text dump

```bash
~/.claude/skills/pdf-to-markdown/.venv/bin/python \
  <this-skill-dir>/scripts/pdf_to_html.py "input.pdf" "output.html" --dump-text
```

Outputs:
- `output.html` — every page rendered crisp + embedded, with page text (collapsible) — **HTML is the only output format**
- `output.html.pages.txt` — plain text layer per page, for the agent to read

### Step 2 — Agent writes explanations

Read the text dump (and view page images for diagram-heavy pages). Write
`explanations.json`:

```json
{
  "parts": { "input.pdf": { "title": "Deck overview", "explanation": "🎯 ... 💡 ... ⚠️ ..." } },
  "pages": {
    "1": { "title": "Setup: AWS + IAM Keys", "explanation": "🎯 **On this slide:** ...\n\n💡 **Why it matters:** ..." },
    "2": { "title": "...", "explanation": "..." }
  }
}
```

- `pages` keys are **1-based page numbers** (global across inputs when compiling several PDFs). Omitted pages just render without a note.
- `parts` keys are input PDF basenames — one overview card per document. For long reference documents (e.g. an 88-page rule catalog) write a part note + a handful of page notes instead of one per page.
- The legacy flat schema `{"<page>": {...}}` is still accepted.
- Follow the style rules in [EXPLANATION-STYLE.md](references/EXPLANATION-STYLE.md).

### Step 3 — Re-run with explanations

```bash
~/.claude/skills/pdf-to-markdown/.venv/bin/python \
  <this-skill-dir>/scripts/pdf_to_html.py "input.pdf" "output.html" \
  --explanations explanations.json --title "Lecture Title"
```

### Step 4 — Verify

- Open the HTML (or programmatically check: every `<img>` is a valid PNG data URI)
- Confirm explanation cards appear on the intended pages
- Report file size and page count to the user

## Options

| Flag | Default | Meaning |
|------|---------|---------|
| `output.html` | `<input>.html` | Output path — single self-contained HTML file |
| `--zoom` | `3.0` | Page render scale (3.0 ≈ 216 DPI, Git-friendly default) |
| `--format` | `webp` | Page image format: `webp` (crisp text + small file), `png` (lossless, large), `jpeg` (small, blurry text) |
| `--quality` | `90` | WebP/JPEG quality |
| `--lossless` | off | Lossless WebP — pixel-perfect, max-clarity preset |
| `--text-only` | off | **No slide images** — text-first deck: teacher notes + readable slide text (tiny file) |
| `--explanations` | none | JSON file mapping page numbers → `{title, explanation}` |
| `--title` | from PDF metadata / filename | Document title in the HTML |
| `--dump-text` | off | Also write `<output>.pages.txt` with each page's text layer |
| `--no-text` | off | Omit collapsible extracted-text blocks under each page |
| `--no-redact` | off | Disable credential masking — **masking is ON by default** |

**Credential masking (default on):** extracted page text is scanned for AWS access
keys, `password/token/secret_key =` assignments, 36–40 char high-entropy strings,
and GitHub tokens; matches become `[REDACTED...]` in the slide-text blocks and the
text dump. ⚠️ This protects *extracted text only* — credentials printed inside a
**page screenshot remain visible in the rendered image**, so tell the user to
rotate any live key they see and never publish the deck publicly.

**Clarity philosophy:** clarity comes from **text + teacher notes, not from
ever-bigger images**. Every page carries its extracted text layer in a collapsible
"📝 Slide text" block (searchable with Ctrl+F), and the explanation card explains
what the slide shows — so unclear screenshots can simply be read.

**Two presets:**
- *Git-friendly (default):* `--zoom 3.0 --quality 90` — ~8 MB for 34 pages.
  Slide screenshots are usually embedded at ~500 px native, so zoom 3 already
  oversamples them 3x; higher DPI adds size, not detail.
- *Max-clarity:* `--zoom 5.0 --lossless` — pixel-perfect vector text, ~60+ MB
  for 34 pages. Use only when file size doesn't matter.

The **lightbox** (click any slide) shows the page at 1:1 full resolution in
both presets. `--format jpeg` is the *least* clear — avoid for text-heavy PDFs.

## Tips

- Scanned PDFs have no text layer → read page images yourself and write
  explanations from what you see; keep `--no-text` off only if OCR text exists.
- Explanations live in a separate JSON so re-running (different zoom, title)
  never loses authored content.
- Data URIs keep the deck self-contained for Git/email/offline use — the whole
  presentation is one file.
