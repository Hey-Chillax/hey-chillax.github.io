#!/usr/bin/env python3
"""Build tools/lab/e_opd_rounds.html: the 11-28 cycle for the Scaffold-OPD page (e_opd1.py, e_opd2.py, e_opd3.py).

Two figures: the new pass@k chart (opd-passk) and the GPU-hour chart with the route that skips SFT (opd-compute).
For each figure and each round: the round's base, its aesthetic version (polish only) and innovative version
(restructuring allowed), and the merge that becomes the next round's base, at desktop width, with the phone versions
underneath. Round 1 also shows the chart now on the page (LIVE) for opd-compute. English only, as the pages show it.

    python3 tools/lab/e_opd_rounds.py [NAME ...]     # ROUNDS=2 shows one round only; FINAL_ONLY=1 shows the finals only
"""
import importlib
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from figlib import LG, SM  # noqa: E402
from make_figures import english_only  # noqa: E402  (imports tools/figures.py first, so LIVE can use d2)

CHARTS = ['opd-passk', 'opd-compute']
KINDS = [('LIVE', 'live (on the page now)'), ('BASE', 'base'), ('AES', 'aesthetic'), ('INNO', 'innovative'), ('MERGED', 'merged')]


def load():
    if os.environ.get('FINAL_ONLY'):
        import e_opd_final

        class Final:
            MERGED = e_opd_final.FINAL
        return [(9, Final)]
    out = []
    for r in (1, 2, 3):
        try:
            mod = importlib.import_module(f'e_opd{r}')
        except ModuleNotFoundError:
            continue
        out.append((r, mod))
    return out


def main():
    only = set(sys.argv[1:])
    show = os.environ.get('ROUNDS')
    rounds = load()
    parts = []
    for name in CHARTS:
        if only and name not in only:
            continue
        blocks = []
        for r, mod in rounds:
            if show and str(r) not in show.split(','):
                continue
            cols = []
            for attr, label in KINDS:
                d = getattr(mod, attr, {})
                if name in d:
                    cols.append((f'E{r} {label}' if r != 9 else 'final', d[name]))
            if not cols:
                continue
            note = getattr(mod, 'NOTES', {}).get(name, '')
            lg = ''.join(f'<div class="v"><div class="tag">{lab}</div><div class="frame lg">{english_only(fn(LG).render())}</div></div>' for lab, fn in cols)
            sm = ''.join(f'<div class="v"><div class="tag">{lab} · phone</div><div class="frame sm">{english_only(fn(SM).render())}</div></div>' for lab, fn in cols)
            blocks.append(f'<div class="round" id="{name}-e{r}"><h3>Round {r}</h3>'
                          + (f'<p class="note">{note}</p>' if note else '')
                          + f'<div class="grid">{lg}</div><div class="row">{sm}</div></div>')
        parts.append(f'<section class="chart" id="{name}"><h2>{name}</h2>{"".join(blocks)}</section>')
    html = f'''<!doctype html><html lang="en" data-lang="en"><head><meta charset="utf-8">
<link rel="stylesheet" href="../../assets/css/site.css">
<style>
body {{ padding: 20px; }}
.chart {{ margin: 0 0 40px; padding: 0 0 20px; border-bottom: 1px solid var(--line); width: 1680px; }}
.chart h2 {{ font: 600 18px/1.2 var(--mono); margin: 0 0 10px; }}
.round h3 {{ font: 600 14px/1.2 var(--mono); margin: 18px 0 6px; color: var(--muted); }}
.round .note {{ font-size: 13px; color: var(--muted); margin: 0 0 8px; max-width: 1640px; }}
.grid {{ display: grid; grid-template-columns: repeat(2, 822px); gap: 16px; align-items: start; }}
.row {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 12px; align-items: flex-start; }}
.v .tag {{ font: 600 12px/1 var(--mono); color: var(--muted); margin: 0 0 6px; }}
.frame {{ border: 1px solid var(--line); border-radius: 14px; padding: 16px; background: var(--bg); }}
.frame svg {{ display: block; width: 100%; height: auto; }}
.frame.lg {{ width: 820px; }} .frame.sm {{ width: 350px; }}   /* border-box: svg 786 px (page desktop) and 316 px (phone) */
</style></head><body>{''.join(parts)}</body></html>'''
    (HERE / 'e_opd_rounds.html').write_text(html, encoding='utf-8')
    print('wrote', HERE / 'e_opd_rounds.html', len(parts), 'charts')


if __name__ == '__main__':
    main()
