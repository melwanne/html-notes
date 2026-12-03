#!/usr/bin/env python3
"""Convert a PDF into a single self-contained HTML presentation.

Every page is rendered as a high-resolution PNG (crisp text) and embedded as a
base64 data URI, so the output opens in any browser with zero external files.

Optional explanations (authored by the agent) are injected per page from a JSON
file: {"<page-number>": {"title": "...", "explanation": "..."}} (1-based).
"""
import argparse
import base64
import html
import io
import json
import os
import re
import sys

try:
    import pymupdf
except ImportError:
    sys.exit("PyMuPDF missing. Activate the skill venv: "
             "~/.claude/skills/pdf-to-markdown/.venv/bin/python (see SKILL.md)")

CSS = """
:root{--ink:#1f2937;--accent:#6366f1;--card:#ffffff;--bg:#f4f6f8}
*{box-sizing:border-box}
body{font-family:'Segoe UI',system-ui,sans-serif;max-width:1100px;margin:0 auto;
     padding:24px;background:var(--bg);color:var(--ink);line-height:1.55}
h1{color:#5b21b6;border-bottom:3px solid var(--accent);padding-bottom:8px}
.meta{color:#64748b;font-size:.9em;margin-bottom:1.5em}
nav{background:var(--card);border-radius:10px;padding:14px 20px;box-shadow:0 1px 4px rgba(0,0,0,.08)}
nav a{color:var(--accent);text-decoration:none}
nav a:hover{text-decoration:underline}
nav ol{margin:6px 0;padding-left:22px}
section.page{background:var(--card);border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.1);
             padding:20px;margin:26px 0;scroll-margin-top:12px}
.page h2{color:#0f172a;background:#e0e7ff;border-left:6px solid var(--accent);
         padding:8px 14px;border-radius:6px;margin:0 0 12px;font-size:1.15em}
.page-no{float:right;color:#94a3b8;font-weight:400;font-size:.8em}
.explain{border-left:5px solid #10b981;background:#ecfdf5;border-radius:0 8px 8px 0;
         padding:12px 16px;margin-bottom:14px}
.explain h4{margin:0 0 6px;color:#065f46}
.explain p{margin:.35em 0}
.explain code{background:#d1fae5}
img{max-width:100%;border:1px solid #cbd5e1;border-radius:8px;display:block;background:#fff}
section.part{margin:34px 0 8px;padding:0;background:none;box-shadow:none}
section.part h2{color:#fff;background:linear-gradient(90deg,#4f46e5,#7c3aed);
                padding:12px 18px;border-radius:10px;font-size:1.25em;margin:0}
.explain.part-note{margin:10px 0 18px;font-size:.95em}
nav li.toc-part{margin-top:8px;font-weight:700;list-style:none;margin-left:-18px}
nav li.toc-part a{color:#5b21b6}
details{margin-top:12px;font-size:.88em}
summary{cursor:pointer;color:var(--accent);font-weight:600}
details pre{background:#0f172a;color:#e2e8f0;padding:12px 14px;border-radius:8px;
            overflow-x:auto;white-space:pre-wrap;font-size:.82em}
.hint{color:#64748b;font-size:.85em;margin-bottom:1em}
section.page img{cursor:zoom-in}
#lb{display:none;position:fixed;inset:0;background:rgba(10,12,18,.96);z-index:99;
    overflow:auto;cursor:zoom-out;text-align:center}
#lb.open{display:block}
#lb img{max-width:none;border:none;border-radius:0;box-shadow:none;margin:12px auto;
        cursor:zoom-out}
#lb .close{position:fixed;top:14px;right:22px;color:#e2e8f0;font-size:2em;
           font-family:sans-serif;cursor:pointer;opacity:.8}
.study{border:1px solid #312e81;background:linear-gradient(180deg,#eef2ff,#faf5ff);border-radius:12px;padding:18px 22px}
.study h3{margin:0 0 10px;color:#312e81}
.study .row{margin:10px 0}.study .row b{color:#312e81}
.study ul{margin:6px 0 4px 18px}.study li{margin:4px 0}
.study details{margin:8px 0 0;font-size:.95em}
.study summary{cursor:pointer;color:#4f46e5;font-weight:600;padding:6px 10px;background:#e0e7ff;border-radius:8px}
.study .q{background:#fff;border:1px solid #c7d2fe;border-radius:0 0 8px 8px;padding:10px 14px}
.back{position:fixed;top:12px;left:12px;z-index:50;background:#1e1b4b;color:#e0e7ff;padding:7px 14px;border-radius:20px;font-size:.85em;text-decoration:none;box-shadow:0 2px 8px rgba(0,0,0,.3)}
section.topic-intro{background:var(--card);border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.1);padding:18px 20px;margin:30px 0 8px;scroll-margin-top:12px;border:2px solid #c7d2fe}
section.topic-intro h2{background:linear-gradient(90deg,#4f46e5,#7c3aed);color:#fff;padding:10px 16px;border-radius:10px;font-size:1.2em;margin:0}
section.topic-intro .diag{margin:10px 0 4px;text-align:center}
section.topic-intro svg text{font-family:inherit}
nav details.tocg{margin:8px 0 2px}
nav details.tocg>summary{cursor:pointer;font-weight:700;color:#4f46e5;padding:7px 12px;background:#eef2ff;border-radius:8px}
nav details.tocg>summary .count{float:right;color:#94a3b8;font-weight:400;font-size:.8em}
nav details.tocg ol{margin:8px 0 4px 10px;padding-left:18px}
nav details.tocg li{margin:2px 0;font-size:.9em}
nav li.tsub{list-style:none;font-weight:700;color:#0f172a;background:#e0e7ff;border-radius:6px;padding:3px 10px;margin:8px 0 3px;font-size:.85em;margin-left:-24px}
.toc-hint{color:#94a3b8;font-size:.8em;margin-top:10px}
"""

LIGHTBOX_JS = """
var lb=document.getElementById('lb'),lbimg=document.getElementById('lbimg');
document.querySelectorAll('section.page img').forEach(function(im){
  im.addEventListener('click',function(){lbimg.src=im.src;lb.classList.add('open');
    document.body.style.overflow='hidden';});
});
function closeLb(){lb.classList.remove('open');document.body.style.overflow='';}
lb.addEventListener('click',closeLb);
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeLb();});
"""

INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")

def inline_md(s: str) -> str:
    out = []
    for part in INLINE.split(html.escape(s, quote=False)):
        if part.startswith("**") and part.endswith("**"):
            out.append("<strong>" + part[2:-2] + "</strong>")
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append("<code>" + part[1:-1] + "</code>")
        else:
            out.append(part)
    return "".join(out)

def explain_html(explanation: str) -> str:
    """Render a markdown-ish explanation string into safe HTML blocks."""
    blocks = []
    for para in re.split(r"\n\s*\n", explanation.strip()):
        para = para.strip().replace("\n", "<br>")
        if para:
            blocks.append("<p>" + inline_md(para) + "</p>")
    return "<h4>👩‍🏫 Teacher's note</h4>" + "".join(blocks)

def encode_page(pix, fmt: str, quality: int, lossless: bool = False) -> str:
    """Encode a pixmap as a data-URI image; returns a full data URI."""
    raw = pix.tobytes("png")
    if fmt == "png":
        return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
    try:
        from PIL import Image
    except ImportError:
        sys.exit(f"--format {fmt} needs Pillow in the venv (python -m pip install pillow)")
    buf = io.BytesIO()
    img = Image.open(io.BytesIO(raw))
    kwargs = {"method": 6} if fmt == "webp" else {}
    if fmt == "webp":
        kwargs["lossless"] = lossless
    if not lossless:
        kwargs["quality"] = quality
    img.save(buf, fmt.upper(), **kwargs)
    mime = "image/webp" if fmt == "webp" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode("ascii")

_SECRET_PATTERNS = [
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED-AWS-ACCESS-KEY]"),
    (re.compile(r"(?i)(aws_secret_access_key|secret[_ ]?key|access[_ ]?key|password|passwd|token|"
                r"private[_ ]?key)(\s*[:=]\s*)[A-Za-z0-9/+=\-_!@#$%^&*.]{8,}"), r"\1\2[REDACTED]"),
    (re.compile(r"\b[A-Za-z0-9_.\-]+/P@ss\w+\S*"), "[REDACTED-LOGIN]"),
    (re.compile(r"\b(?=[A-Za-z0-9]{36,40}(?![A-Za-z0-9]))(?=[A-Za-z0-9]*[0-9])"
                r"(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{36,40}\b"), "[REDACTED-SECRET]"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "[REDACTED-GH-TOKEN]"),
    # JFrog platform API keys (docker login -u user -p AKCp... / bare AKCp tokens)
    (re.compile(r"\bAKCp[A-Za-z0-9_\-]{58,}\b"), "[REDACTED-JFROG-KEY]"),
    # any docker login with an inline password
    (re.compile(r"docker\s+login\s+[^\n]*-p\s+[A-Za-z0-9/+=_\-]{12,}"),
     "docker login -u <user> -p [REDACTED-PASSWORD]"),
    # JSON-style credentials: "password" / "secret" / "token": "value"
    (re.compile(r'("?)\b(password|passwd|secret|token|api[_ -]?key|access[_ -]?key)\b(\1)\s*:\s*("?)[A-Za-z0-9/+=_\-!@#$%^&*.]{8,}(\3)'),
     r'\1\2\3: \4[REDACTED]\5'),
    # unnamed JSON values that look like keys: "value": "<40+ char high-entropy>"
    (re.compile(r'("?\bvalue\b"?)\s*:\s*("?)[A-Za-z0-9]{8,}[A-Za-z0-9+/=_\-]{32,}(\2)'),
     r'\1: \2[REDACTED]\3'),
]


def redact(text):
    """Mask credential-looking strings in extracted page text."""
    for pat, repl in _SECRET_PATTERNS:
        text = pat.sub(repl, text)
    return text


def _dbox(x, y, w, h, lines, fill='#eef2ff', stroke='#4f46e5'):
    ls = lines.split('|')
    ts = ''.join(f'<tspan x="{x + w / 2}" dy="{0 if i == 0 else 15}">{l}</tspan>' for i, l in enumerate(ls))
    ty = y + h / 2 - (len(ls) - 1) * 7.5 + 4
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text font-size="12" fill="#1f2937" text-anchor="middle" y="{ty}">{ts}</text>')

def _darrow(x1, y1, x2, y2, label='', color='#10b981', lx=None, ly=None):
    m = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2" marker-end="url(#ah)"/>'
    if label:
        lx = lx if lx is not None else (x1 + x2) / 2
        ly = ly if ly is not None else (y1 + y2) / 2
        m += f'<text font-size="11" fill="#475569" text-anchor="middle" x="{lx}" y="{ly}">{label}</text>'
    return m

def render_diagram(spec, height=170):
    inner = []
    for el in spec:
        if el[0] == 'box':
            inner.append(_dbox(*el[1:]))
        elif el[0] == 'arrow':
            inner.append(_darrow(*el[1:]))
        elif el[0] == 'label':
            inner.append(f'<text font-size="11" fill="#475569" x="{el[1]}" y="{el[2]}" '
                         f'text-anchor="middle">{inline_md(el[3])}</text>')
    return (f'<svg viewBox="0 0 700 {height}" style="width:100%;max-width:720px;background:#fff;'
            f'border:1px solid #cbd5e1;border-radius:10px" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><marker id="ah" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">'
            f'<path d="M0,0 L9,4.5 L0,9 z" fill="#10b981"/></marker></defs>{"".join(inner)}</svg>')

def study_card_html(note, back_link=None):
    h = []
    if back_link:
        h.append(f'<a class="back" href="{back_link}">← All notes</a>')
    h.append('<div class="explain part-note study">')
    h.append(f'<h3>📖 {html.escape(note.get("title", "Study Card"))} — Study Card</h3>')
    if note.get('explanation'):
        h.append(f'<div class="row"><b>🎯 Covers:</b> {inline_md(note["explanation"])}</div>')
    for icon, key, label in (('🧠', 'key_concepts', 'Key concepts'), ('⚠️', 'gotchas', 'Gotchas')):
        if note.get(key):
            h.append(f'<div class="row"><b>{icon} {label}</b><ul>' +
                     ''.join(f'<li>{inline_md(v)}</li>' for v in note[key]) + '</ul></div>')
    if note.get('questions'):
        h.append('<div class="row"><b>❓ Test yourself</b>')
        for i, q in enumerate(note['questions'], 1):
            h.append(f'<details><summary>{i}. {inline_md(q["q"])}</summary>'
                     f'<div class="q">{inline_md(q.get("a", ""))}</div></details>')
        h.append('</div>')
    h.append('</div>')
    return ''.join(h)

def topic_intro_html(anchor, topic):
    d = topic.get('diagram')
    return (f'<section class="topic-intro" id="{anchor}">'
            f'<h2>🧩 {html.escape(topic.get("title", "Topic"))} — topic summary</h2>'
            f'<p>{inline_md(topic.get("plain", ""))}</p>'
            + (f'<div class="diag">{render_diagram(d, topic.get("height", 170))}</div>' if d else '')
            + '</section>')

def derive_title(text, g):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    lines = [l for l in lines if not re.search(r'(TRAINING( SAMSUNG)?|MLP)\s*Page\s*\d+\s*$', l, re.I)]
    cand = ' '.join(lines[:2]).strip() or f'Slide {g}'
    cand = re.sub(r'^\[\d+[.?]??]\s*', '', cand)
    return (cand[:57] + '…') if len(cand) > 60 else cand

def main():
    ap = argparse.ArgumentParser(description="PDF -> single-file crisp HTML presentation")
    ap.add_argument("input", nargs="+", help="Input PDF(s); multiple PDFs are compiled into one deck")
    ap.add_argument("output", nargs="?", help="Output HTML (default: <input>.html, or compiled.html for multiple)")
    ap.add_argument("--zoom", type=float, default=3.0, help="Render scale, 3.0 ~= 216 DPI (Git-friendly default)")
    ap.add_argument("--format", choices=("webp", "png", "jpeg"), default="webp",
                    help="Page image format: webp (crisp + small, default), png (lossless, big), jpeg (blurry text)")
    ap.add_argument("--quality", type=int, default=90, help="Quality for webp/jpeg (default 90)")
    ap.add_argument("--lossless", action="store_true",
                    help="Lossless WebP (pixel-perfect, ~3x bigger than q95)")
    ap.add_argument("--text-only", action="store_true",
                    help="Omit slide images entirely — text-first deck: teacher notes + slide text")
    ap.add_argument("--explanations",
                    help='JSON: {"parts": {"<pdf basename>": {title, explanation}}, "pages": {"<global page>": {...}}}; '
                         "flat {page: {...}} also accepted")
    ap.add_argument("--title", help="Document title override")
    ap.add_argument("--dump-text", action="store_true", help="Write <output>.pages.txt")
    ap.add_argument("--no-text", action="store_true", help="Omit collapsible text blocks")
    ap.add_argument("--no-redact", action="store_true",
                    help="Disable credential masking in extracted text (masking is ON by default)")
    ap.add_argument("--back-link",
                    help="Inject a fixed back-link chip to this URL (e.g. ../index.html for the portal)")
    args = ap.parse_args()

    inputs = [os.path.abspath(p) for p in args.input]
    # greedy nargs='+' would swallow the output path; treat a trailing .html arg as output
    if len(inputs) > 1 and inputs[-1].lower().endswith(".html"):
        out_path = inputs.pop()
    elif args.output:
        out_path = os.path.abspath(args.output)
    elif len(inputs) == 1:
        out_path = os.path.splitext(inputs[0])[0] + ".html"
    else:
        out_path = os.path.join(os.path.dirname(inputs[0]), "compiled.html")

    part_notes, page_notes, topic_notes, page_titles = {}, {}, {}, {}
    if args.explanations:
        with open(args.explanations, encoding="utf-8") as f:
            raw = json.load(f)
        if "pages" in raw or "parts" in raw:
            part_notes = raw.get("parts", {})
            page_notes = {int(k): v for k, v in raw.get("pages", {}).items()}
        else:  # legacy flat schema: {page: {...}}
            page_notes = {int(k): v for k, v in raw.items()}
        topic_notes = raw.get("topics", {})
        page_titles = raw.get("page_titles", {})

    def part_lookup(basename):
        return part_notes.get(basename) or part_notes.get(os.path.splitext(basename)[0]) or {}

    def topics_lookup(basename):
        return topic_notes.get(basename) or topic_notes.get(os.path.splitext(basename)[0]) or []

    def titles_lookup(basename):
        return page_titles.get(basename) or page_titles.get(os.path.splitext(basename)[0]) or {}

    doc_title = args.title or f"PDF Compilation — {len(inputs)} documents"

    sections, toc_parts, text_dump = [], [], []
    g = 0  # global page counter
    total_pages = 0
    for pdf_path in inputs:
        doc = pymupdf.open(pdf_path)
        basename = os.path.basename(pdf_path)
        pn_note = part_lookup(basename)
        total_pages += doc.page_count

        first = g + 1
        stem = os.path.splitext(basename)[0]
        tmap = {}
        for ti, t in enumerate(topics_lookup(basename)):
            tmap[t.get("start")] = (f'topic-{len(toc_parts)}-{ti}', t)
        titles_local = titles_lookup(basename)
        pdata = {'anchor': f'part{first}', 'name': pn_note.get("title") or basename,
                 'count': doc.page_count, 'entries': []}
        toc_parts.append(pdata)
        sections.append(f'<section class="part" id="part{first}">'
                        f'<h2>📦 {html.escape(pn_note.get("title") or basename)}'
                        f'<span class="page-no">{doc.page_count} pages</span></h2></section>')
        if pn_note.get("key_concepts") or pn_note.get("gotchas") or pn_note.get("questions"):
            sections.append(study_card_html(pn_note, args.back_link))
        elif pn_note.get("explanation"):
            sections.append(f'<div class="explain part-note">{explain_html(pn_note["explanation"])}</div>')
        text_dump.append(f"\n{'#' * 25} FILE: {basename} {'#' * 25}\n")

        for i, page in enumerate(doc):
            g += 1
            local = i + 1
            if local in tmap:
                anchor, t = tmap[local]
                sections.append(topic_intro_html(anchor, t))
                pdata['entries'].append(('tsub', anchor, t.get("title", "Topic")))
            if args.text_only:
                data_uri = None
            else:
                pix = page.get_pixmap(matrix=pymupdf.Matrix(args.zoom, args.zoom), alpha=False)
                data_uri = encode_page(pix, args.format, args.quality, args.lossless)
            text = redact(page.get_text("text").strip()) if not args.no_redact \
                else page.get_text("text").strip()
            text_dump.append(f"\n{'=' * 20} PAGE {g} {'=' * 20}\n{text}\n")

            ex = page_notes.get(g, {})
            title = (ex.get("title") or titles_local.get(str(local))
                     or derive_title(text, g))

            pparts = [f'<section class="page" id="p{g}">']
            pparts.append(f'<h3>{html.escape(title)}<span class="page-no">{basename} · page {i + 1}/{doc.page_count}</span></h3>')
            if ex.get("explanation"):
                pparts.append(f'<div class="explain">{explain_html(ex["explanation"])}</div>')
            if not args.text_only:
                pparts.append(f'<img src="{data_uri}" alt="{html.escape(title)}">')
            if text and not args.no_text:
                pparts.append("<details><summary>📝 Slide text (click to expand)</summary>"
                              f"<pre>{html.escape(text)}</pre></details>")
            pparts.append("</section>")
            sections.append("".join(pparts))
            pdata['entries'].append(('p', f'p{g}', title))

    html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(doc_title)}</title><style>{CSS}</style></head><body>
<h1>{html.escape(doc_title)}</h1>
<p class="meta">{len(inputs)} documents · {total_pages} pages · rendered at zoom {args.zoom} (~{int(args.zoom * 72)} DPI) ·
single self-contained file<br>
<span class="hint">🔍 Click any page to inspect it at full resolution (Esc or click to close)</span></p>
<nav><strong>📚 Contents</strong>__NAV_HTML__</nav>
{chr(10).join(sections)}
<div id="lb"><span class="close">✕</span><img id="lbimg" alt="full-resolution slide"></div>
<script>{LIGHTBOX_JS}</script>
</body></html>"""

    nav_groups = []
    for pd in toc_parts:
        links = []
        for kind, anchor, title in pd['entries']:
            if kind == 'tsub':
                links.append(f'<li class="tsub"><a href="#{anchor}">{html.escape(title)} →</a></li>')
            else:
                links.append(f'<li><a href="#{anchor}">{html.escape(title)}</a></li>')
        open_attr = ' open' if len(toc_parts) <= 3 else ''
        nav_groups.append(f'<details class="tocg"{open_attr}><summary>📦 {html.escape(pd["name"])} '
                          f'<span class="count">{pd["count"]} pages</span></summary>'
                          f'<ol>{"".join(links)}</ol></details>')
    NAV_HTML = ''.join(nav_groups) + \
        f'<div class="toc-hint">{len(toc_parts)} section(s) · click to expand</div>'
    html_doc = html_doc.replace('__NAV_HTML__', NAV_HTML)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)

    if args.dump_text:
        txt_path = out_path + ".pages.txt"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("".join(text_dump))
        print(f"text dump: {txt_path}")

    mb = os.path.getsize(out_path) / 1e6
    print(f"wrote {out_path}: {len(inputs)} docs, {total_pages} pages, {mb:.1f} MB, "
          f"notes: {len(part_notes)} part(s) + {len(page_notes)} page(s)")

if __name__ == "__main__":
    main()
