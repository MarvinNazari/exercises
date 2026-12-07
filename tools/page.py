#!/usr/bin/env python3
"""Draws a draft as an HTML page, one card per entry, for a reviewer to read.

    python3 tools/page.py <draft.json> -o review.html [--title "New exercises"]
"""

import argparse
import html
import pathlib
import re

import library


def how_to_html(markdown):
    paragraphs = [p for p in (markdown or "").split("\n\n") if p.strip()]
    return "".join("<p>" + re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(p)) + "</p>" for p in paragraphs)


def card(e):
    measure = e["measure"].replace("_", " × ") + (", per side" if e.get("per_side") else "") + \
        (", 2 implements" if e.get("implements") == 2 else "")
    note = "".join(f'<p class="note">{html.escape(e[k])}</p>' for k in ("flag", "suggest") if e.get(k))
    return (f"<article><h3>{html.escape(e['name'])}</h3><p class=\"id\">{html.escape(e['id'])}</p>"
            f"<p><b>Aliases</b> {html.escape(', '.join(e['aliases']))}<br><b>Muscles</b> {', '.join(e['muscles'])}"
            f" · {', '.join(e.get('secondary', []))}<br><b>Equipment</b> {', '.join(e['equipment'])}<br>"
            f"<b>Level</b> {e.get('level')} · <b>Mechanic</b> {e.get('mechanic') or 'none'} · <b>Measure</b> {measure}"
            f"<br><b>Group</b> {e.get('variation_group') or 'none'} · <b>Pattern</b> {e.get('pattern')}</p>"
            f"{note}{how_to_html(e.get('how_to'))}</article>")


def page(draft, title):
    title = html.escape(title)
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
:root{{--bg:#f5f6f8;--card:#fff;--fg:#15171c;--muted:#5d6370;--line:#e2e5ea;--note:#b4471d}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0d0e11;--card:#191b20;--fg:#eceef2;--muted:#9298a4;--line:#2a2d34;--note:#ff8f6a;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#0d0e11;--card:#191b20;--fg:#eceef2;--muted:#9298a4;--line:#2a2d34;--note:#ff8f6a;color-scheme:dark}}
body{{background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif;margin:0}}
main{{max-width:760px;margin:0 auto;padding:32px 16px;display:flex;flex-direction:column;gap:14px}}
article{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}}
h3{{margin:0}} .id{{color:var(--muted);font-family:ui-monospace,monospace;font-size:13px;margin:2px 0 8px}} .note{{color:var(--note)}}
</style><main><h1>{title}</h1><p>{len(draft)} exercises.</p>{''.join(card(e) for e in draft)}</main>
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("draft")
    parser.add_argument("-o", "--out", required=True)
    parser.add_argument("--title")
    args = parser.parse_args(argv)
    draft = library.load(args.draft)
    pathlib.Path(args.out).write_text(page(draft, args.title or pathlib.Path(args.draft).stem), encoding="utf-8")
    print(f"{args.out}: {len(draft)} cards")


if __name__ == "__main__":
    main()
