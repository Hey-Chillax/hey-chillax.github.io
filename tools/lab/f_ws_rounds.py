#!/usr/bin/env python3
"""Build tools/lab/f_ws_rounds.html: the WebShop figures (scr-webshop, scr-webshop-buy) through their rounds,
English only (2026-12-06).

For each figure: the first drawing (f_ws1.INITIAL), then for each round its base, aesthetic and innovative versions and
the merge that becomes the next round's base, at desktop width, with the phone versions underneath. The final is the
last merge (f_ws_final.FINAL).

    python3 tools/lab/f_ws_rounds.py                 # every round
    ROUNDS=3,4 python3 tools/lab/f_ws_rounds.py      # only some rounds (the first drawing is shown with round 1)
    FINAL_ONLY=1 python3 tools/lab/f_ws_rounds.py    # the finals only
"""
import importlib
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from figlib import LG, SM  # noqa: E402
from make_figures import english_only  # noqa: E402

NAMES = ['scr-webshop', 'scr-webshop-buy']
KINDS = [('BASE', 'base'), ('AES', 'aesthetic'), ('INNO', 'innovative'), ('MERGED', 'merged')]


def load():
    if os.environ.get('FINAL_ONLY'):
        import f_ws_final

        class Final:
            MERGED = f_ws_final.FINAL
        return [(0, Final)]          # round 0 = the finals
    wanted = {int(x) for x in os.environ.get('ROUNDS', '1,2,3,4,5,6,7,8,9,10,11,12').split(',') if x}
    out = []
    for r in range(1, 13):          # rounds 7-9: the second batch (12-06, less 'AI feel'); 10-12: the third
        if r not in wanted:
            continue
        try:
            out.append((r, importlib.import_module(f'f_ws{r}')))
        except ModuleNotFoundError:
            continue
    return out


def block(name, r, mod):
    cols = []
    if r == 1 and hasattr(mod, 'INITIAL') and not hasattr(mod, 'BASE'):
        cols.append(('R1 initial', mod.INITIAL[name]))
    for attr, label in KINDS:
        d = getattr(mod, attr, {})
        if name in d:
            cols.append((f'R{r} {label}' if r else 'final', d[name]))
    if not cols:
        return ''
    note = getattr(mod, 'NOTES', {}).get(name, '')
    lg = ''.join(f'<div class="v" id="{name}-r{r}-{lab.split()[-1]}-lg"><div class="tag">{lab}</div>'
                 f'<div class="frame lg">{english_only(fn(LG).render())}</div></div>' for lab, fn in cols)
    sm = ''.join(f'<div class="v" id="{name}-r{r}-{lab.split()[-1]}-sm"><div class="tag">{lab} · phone</div>'
                 f'<div class="frame sm">{english_only(fn(SM).render())}</div></div>' for lab, fn in cols)
    title = f'Round {r}' if r else 'Final'
    return (f'<div class="round" id="{name}-r{r}"><h3>{title}</h3>' + (f'<p class="note">{note}</p>' if note else '')
            + f'<div class="grid">{lg}</div><div class="row">{sm}</div></div>')


def main():
    rounds = load()
    sections = []
    for name in NAMES:
        blocks = ''.join(block(name, r, mod) for r, mod in rounds)
        sections.append(f'<section class="chart" id="{name}"><h2>{name}</h2>{blocks}</section>')
    html = f'''<!doctype html><html lang="en" data-lang="en"><head><meta charset="utf-8">
<link rel="stylesheet" href="../../assets/css/site.css">
<style>
body {{ padding: 20px; }}
.chart {{ margin: 0 0 40px; padding: 0 0 20px; border-bottom: 1px solid var(--line); width: 1680px; }}
.chart h2 {{ font: 600 18px/1.2 var(--mono); margin: 0 0 10px; }}
.round {{ padding: 4px 0 12px; }}
.round h3 {{ font: 600 14px/1.2 var(--mono); margin: 18px 0 6px; color: var(--muted); }}
.round .note {{ font-size: 13px; color: var(--muted); margin: 0 0 8px; max-width: 1660px; }}
.grid {{ display: grid; grid-template-columns: repeat(2, 822px); gap: 16px; align-items: start; }}
.row {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 12px; align-items: flex-start; }}
.v .tag {{ font: 600 12px/1 var(--mono); color: var(--muted); margin: 0 0 6px; }}
.frame {{ border: 1px solid var(--line); border-radius: 14px; padding: 16px; background: var(--bg); }}
.frame svg {{ display: block; width: 100%; height: auto; }}
.frame.lg {{ width: 820px; }} .frame.sm {{ width: 350px; }}   /* border-box: svg 786 px (page desktop) and 316 px (phone) */
</style></head><body>{"".join(sections)}</body></html>'''
    out = HERE / 'f_ws_rounds.html'
    out.write_text(html, encoding='utf-8')
    print('wrote', out, sum(len(s) for s in sections), 'bytes of figures')


if __name__ == '__main__':
    main()
