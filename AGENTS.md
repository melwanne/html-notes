# AGENTS.md — how to maintain this repo

Agent-facing guide for editing this reviewer site. For humans, see `README.md`.

**What this is:** a topic-grouped GitHub Pages reviewer site
(`https://melwanne.github.io/html-notes/`) built from 30 self-contained HTML
study decks generated from training PDFs by the `pdf-to-html-teacher` skill.

## The golden rule

**`decks/*.html` and `index.html` are build artifacts. Never hand-edit them.**

Sources of truth:

| File | Role |
|---|---|
| `sources/training_explanations.json` | All study cards, per-page titles, topic summaries + diagrams |
| `skill/scripts/pdf_to_html.py` | Deck generator (PDF → single-file HTML) |
| `build_portal.py` | Portal groups, card↔deck mapping; generates `index.html` |
| `portal_template.html` | Portal design; consumed by `build_portal.py` |
| Training PDFs | Live on this machine, **not** in the repo |

## Environment

The generator needs PyMuPDF. Plain `python3` lacks it — always use:

```
/home/samsung/.claude/skills/pdf-to-markdown/.venv/bin/python
```

## Recipes

### Regenerate one deck (after editing its notes)

```
/home/samsung/.claude/skills/pdf-to-markdown/.venv/bin/python \
  skill/scripts/pdf_to_html.py "<PATH>/<PDF NAME>.pdf" decks/<slug>.html \
  --explanations sources/training_explanations.json --back-link ../index.html
```

### Add a new deck

1. Generate (command above) with a **kebab-case slug**, e.g. `my-new-deck.html`
2. Register it in `build_portal.py`: add the slug to the matching `GROUPS` entry
3. If you author notes for it, add the PDF filename to `SLUG_NOTE` (needed when
   the filename doesn't slugify to the deck slug)
4. `python3 build_portal.py` → `index.html` is regenerated
5. Commit + push

### Edit notes / study cards / page titles

All content lives in `sources/training_explanations.json`, keyed by PDF filename:

```jsonc
{
  "parts": {                       // per-PDF study card (deck top + portal card)
    "<PDF basename>": {
      "title": "...",
      "explanation": "...",
      "key_concepts": ["..."],
      "gotchas": ["..."],
      "questions": [{"q": "...", "a": "..."}]
    }
  },
  "pages": {                       // per-page notes keyed by GLOBAL page number
    "<n>": {"title": "...", "explanation": "..."}
  },
  "topics": {                      // topic summaries + diagrams, keyed by PDF
    "<PDF basename>": [
      {"start": 5, "title": "...", "plain": "...",
       "diagram": [["box", x, y, w, h, "line1|line2"],
                    ["arrow", x1, y1, x2, y2, "label"], ["label", x, y, "text"]],
       "height": 170}
    ]
  },
  "page_titles": {                 // authored titles keyed by PDF, then LOCAL page
    "<PDF basename>": {"1": "Authored title"}
  }
}
```

Title precedence per page: `pages[global].title` → `page_titles[local]` →
derived from slide text.

### Edit the portal design

Change `portal_template.html` → `python3 build_portal.py`. Groups, colors and
card content come from `build_portal.py`.

## Security

Credential masking is **on by default** (AWS keys, GH tokens, JFrog `AKCp...`
keys, `docker login -p ...`, JSON-style `"password": ...`). If GitHub **push
protection** blocks a push, a real secret is in the PDF text — scrub it via the
masking patterns in `redact()` and regenerate the deck. Never bypass with the
unblock URL: this site is public.

## Publishing

`git add -A && git commit && git push` to `main` → the
`.github/workflows/pages.yml` workflow deploys automatically (Pages source must
be **GitHub Actions** — enabled once in repo Settings). Live site:
`https://melwanne.github.io/html-notes/`.

Commit messages: append `Co-Authored-By: Cline SR`.
