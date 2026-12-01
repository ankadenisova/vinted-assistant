#!/usr/bin/env python3
"""Build one static HTML page with every card of a batch for the owner to review.

Usage: python3 review_page.py <batch_dir> [--open]
Reads <batch_dir>/*/item.json and writes <batch_dir>/review.html (local files only).
"""
import argparse
import html
import json
import subprocess
from pathlib import Path

CONDITION = {'new_with_tags': 'New with tags', 'new_without_tags': 'New without tags',
             'very_good': 'Very good', 'good': 'Good', 'satisfactory': 'Satisfactory'}

CSS = """
body{font:15px/1.45 -apple-system,system-ui,sans-serif;margin:0;background:#f6f5f2;color:#1d1d1f}
header{padding:20px 24px;position:sticky;top:0;background:#f6f5f2ee;border-bottom:1px solid #e3e1dc}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:18px;padding:24px}
.card{background:#fff;border-radius:14px;padding:14px;box-shadow:0 1px 3px #0001}
.photos{display:flex;gap:6px;overflow-x:auto}.photos img{height:200px;border-radius:8px}
h2{font-size:17px;margin:10px 0 2px}.owner{color:#6e6e73;margin:0 0 8px}
.price{font-size:20px;font-weight:600}.muted{color:#6e6e73;font-size:13px}
.q{background:#fff6dd;border-radius:8px;padding:6px 8px;margin-top:8px}
.ok{color:#1a7f37;font-weight:600}
"""


def esc(value):
    return html.escape(str(value or ''))


def card(item_path):
    item = json.loads(item_path.read_text())
    base = item_path.parent
    f, l, r = item.get('fields', {}), item.get('listing', {}), item.get('research', {})
    photos = ''.join(f'<img src="{esc((base / p).relative_to(base.parent))}" loading="lazy">' for p in item.get('photos', []))
    links = ' · '.join(f'<a href="{esc(u)}">{i + 1}</a>' for i, u in enumerate(r.get('links', [])))
    facts = ', '.join(x for x in [f.get('brand'), f.get('size'), f.get('color'), f.get('material')] if x)
    qs = ''.join(f'<div class="q">{esc(q)}</div>' for q in item.get('questions', []))
    approved = '<span class="ok">одобрено</span>' if item.get('approval') else ''
    return f"""<section class="card"><div class="photos">{photos}</div>
<h2>{esc(l.get('title'))}</h2><p class="owner">{esc(l.get('title_owner'))}</p>
<p>{esc(l.get('description'))}</p><p class="owner">{esc(l.get('description_owner'))}</p>
<p class="muted">{esc(f.get('category'))} · {esc(CONDITION.get(f.get('condition'), f.get('condition')))}{' · ' + esc(facts) if facts else ''}</p>
<p><span class="price">{esc(item.get('price_eur'))} €</span> <span class="muted">{esc(r.get('rationale'))} {links}</span></p>
<p class="muted">{esc(item.get('id'))} · ревизия {esc(item.get('revision'))} {approved}</p>{qs}</section>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('batch_dir', type=Path)
    ap.add_argument('--open', action='store_true')
    args = ap.parse_args()
    items = sorted(args.batch_dir.glob('*/item.json'))
    total = sum(float(json.loads(p.read_text()).get('price_eur') or 0) for p in items)
    page = f"""<!doctype html><meta charset="utf-8"><title>Партия {esc(args.batch_dir.name)}</title>
<style>{CSS}</style><header><b>Партия {esc(args.batch_dir.name)}</b> · {len(items)} вещей · {total:g} €</header>
<main>{''.join(card(p) for p in items)}</main>"""
    out = args.batch_dir / 'review.html'
    out.write_text(page)
    print(out)
    if args.open:
        subprocess.run(['open', str(out)], check=False)


if __name__ == '__main__':
    main()
