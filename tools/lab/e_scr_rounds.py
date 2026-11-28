#!/usr/bin/env python3
"""Build tools/lab/e_scr_rounds.html: the scr-noop rounds (e_scr1.py, e_scr2.py, e_scr3.py), English only.

For each round: the round's base, its aesthetic and innovative versions and the merge that becomes the next round's
base, at desktop width, with the phone versions underneath (the layout of d_rounds.py). The final is the last merge.

    python3 tools/lab/e_scr_rounds.py          # FINAL_ONLY=1 shows e_scr_final.FINAL only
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

NAME = 'scr-noop'
KINDS = [('BASE', 'base'), ('AES', 'aesthetic'), ('INNO', 'innovative'), ('MERGED', 'merged')]


def load():
    if os.environ.get('FINAL_ONLY'):
        import e_scr_final

        class Final:
            MERGED = e_scr_final.FINAL
        return [(9, Final)]
    out = []
    for r in (1, 2, 3):
        try:
            out.append((r, importlib.import_module(f'e_scr{r}')))
        except ModuleNotFoundError:
            continue
    return out


def main():
    blocks = []
    single = os.environ.get('SINGLE')      # SINGLE=<dir>: one block per version (desktop and phone side by side), written to <dir>
    for r, mod in load():
        cols = [(f'E{r} {label}', getattr(mod, attr)[NAME], label) for attr, label in KINDS if NAME in getattr(mod, attr, {})]
        if not cols:
            continue
        note = getattr(mod, 'NOTES', {}).get(NAME, '')
        if single:
            for lab, fn, kind in cols:
                blocks.append(f'<div class="round single" id="{NAME}-e{r}-{kind}"><h3>{lab}</h3><div class="row">'
                              f'<div class="frame lg">{english_only(fn(LG).render())}</div>'
                              f'<div class="frame sm">{english_only(fn(SM).render())}</div></div></div>')
            continue
        lg = ''.join(f'<div class="v"><div class="tag">{lab}</div><div class="frame lg">{english_only(fn(LG).render())}</div></div>' for lab, fn, _ in cols)
        sm = ''.join(f'<div class="v"><div class="tag">{lab} · phone</div><div class="frame sm">{english_only(fn(SM).render())}</div></div>' for lab, fn, _ in cols)
        blocks.append(f'<div class="round" id="{NAME}-e{r}"><h3>Round {r}</h3>' + (f'<p class="note">{note}</p>' if note else '')
                      + f'<div class="grid">{lg}</div><div class="row">{sm}</div></div>')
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
</style></head><body><section class="chart" id="{NAME}"><h2>{NAME}</h2>{"".join(blocks)}</section></body></html>'''
    if single:      # the close-review page goes to a scratch folder (SINGLE=<dir>), with the stylesheet linked absolutely
        html = html.replace('href="../../assets/css/site.css"', f'href="file://{HERE.parent.parent}/assets/css/site.css"')
        out = pathlib.Path(single) / 'e_scr_single.html'
    else:
        out = HERE / 'e_scr_rounds.html'
    out.write_text(html, encoding='utf-8')
    print('wrote', out, len(blocks), 'blocks')


if __name__ == '__main__':
    main()
