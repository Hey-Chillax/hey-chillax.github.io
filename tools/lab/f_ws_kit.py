"""Shared data and drawing helpers for the two WebShop figures of the StepCredit-RL page (2026-12-06):

  scr-webshop       (a) validation success of three runs with two reference lines from the search results,
                    (b) how often the training rollouts go back to the search results
  scr-webshop-buy   success split into "buys at all" x "the purchase fully matches", every setting as one point

Initial drawings in f_ws1.py (INITIAL), then six rounds f_ws1.py ... f_ws6.py, each BASE (the previous merge), AES
(polish only), INNO (a new idea, restructuring allowed) and MERGED (what goes on); f_ws_final.py takes round 6's merge;
f_ws_rounds.py shows every version side by side.

Data: tools/data/webshop.json, written by Agent-R1/notes/data/resume_experiments/webshop_homepage_json.py from the CSV
files that back resume-experiments-report.md section 12. Every number drawn is read from that file.

Colours (checked with the dataviz palette validator in both themes): StepCredit-RL from the base model blue (s1), GRPO
orange (s2), expert SFT -> StepCredit-RL teal (s6; green s5 fails the colour-blind check against orange), the base
model grey (s3). Text stays in ink tones; colour is on the marks.
"""
import json
import pathlib

from d_kit import (BG, FS_LABEL, FS_TICK, FS_TITLE, Svg, T, dots, frame, hits, key_lines, label_stack, panel_title,  # noqa: F401
                   path_line, per_lang, pick, polyline, ring, scale, soft_box, span, text_w)
import figures  # noqa: E402,F401  load figures first (see d1)
from figlib import arrow  # noqa: E402

DATA = json.loads((pathlib.Path(__file__).resolve().parent.parent / 'data' / 'webshop.json').read_text())
NAME = {'gigpo': T('StepCredit-RL'), 'grpo': T('GRPO'),
        'sft_gigpo': T('Expert SFT → StepCredit-RL', '专家 SFT → StepCredit-RL'),
        'gigpo_score': T('StepCredit-RL, partial credit', 'StepCredit-RL，按完成度给分'),
        'base': T('Base model', '基座模型'), 'sft': T('After expert SFT', '专家 SFT 后')}
IDX = {'gigpo': 1, 'grpo': 2, 'sft_gigpo': 6, 'gigpo_score': 1, 'base': 3, 'sft': 6}
CURVES = ('sft_gigpo', 'gigpo', 'grpo')          # key order: top curve first
ORACLE = DATA['page_oracle']['gigpo:160-200']     # on StepCredit-RL's own first results pages, steps 160-200
LABEL_CURVES = ('WebShop, 500 test goals: validation success of StepCredit-RL, GRPO and expert SFT followed by '
                'StepCredit-RL over 200 RL steps, against how often the first search result, and any of the first ten, '
                'fully matches the instruction; and how often the training rollouts go back to the search results')
LABEL_BUY = ('WebShop: each setting as one point, the share of episodes that end with a purchase against the share of '
             'purchases that fully match the instruction; success is their product')


def val_pts(run, col='success'):
    d = DATA['val'][run]
    return list(zip(d['step'], d[col]))


def late(run, col='success'):
    return DATA['late_mean'][run][col]


def choice_pts(run, col):
    d = DATA['choice'][run]
    return list(zip(d['step'], d[col]))


def centred(pts, half=4):
    """Centred moving average (window 2*half+1, shorter at the ends)."""
    out = []
    for i in range(len(pts)):
        win = [y for (_, y) in pts[max(0, i - half):i + half + 1]]
        out.append((pts[i][0], sum(win) / len(win)))
    return out


def keys(svg, x, y, narrow, rows=None, gap=18):
    """The key: one row on desktop, two on phones."""
    if not narrow:
        key_lines(svg, x, y, [(IDX[r], NAME[r]) for r in CURVES], gap=gap)
        return
    rows = rows or [('gigpo', 'grpo'), ('sft_gigpo',)]
    for j, row in enumerate(rows):
        key_lines(svg, x, y + j * 18, [(IDX[r], NAME[r]) for r in row], gap=gap)


def iso_pts(s, x0, x1, ymin, ymax, step=0.25):
    """Points (bought, precision) with bought x precision / 100 = s, inside the plotted range."""
    pts, x = [], x0
    while x <= x1 + 1e-9:
        y = 100.0 * s / x
        if ymin <= y <= ymax:
            pts.append((x, y))
        x += step
    return pts


# ============================================================================ panels shared by the rounds
SEL = DATA['selection']
BUY = DATA['buy']


def window(run, col, lo, hi):
    pts = [y for s, y in choice_pts(run, col) if lo <= s <= hi]
    return sum(pts) / len(pts)


def val_panel(svg, A, o=None):
    """(a) validation success with the late band, its means, and the two reference lines from the search results.
    Options: ymax (90), ref ('above' | 'below54' | 'right'), key ('band' | 'top-left' | None), letter ('a'),
    title, dots (radius or 0), xtitle (True)."""
    o = o or {}
    ymax = o.get('ymax', 90)
    sx, sy = scale(0, 200, A[0], A[2]), scale(0, ymax, A[3], A[1])
    if o.get('band', True):
        svg.rect(sx(160), A[1], sx(200) - sx(160), A[3] - A[1], 'band')
    panel_title(svg, A[0], A[1] - 16, o.get('letter', 'a'), o.get('title', T('Validation success', '验证成功率')),
                o.get('sub', T('% of 500 test goals', '占 500 个测试目标 %')))
    yt = o.get('yticks', [0, 20, 40, 60, 80])
    frame(svg, A, sx, sy, [0, 50, 100, 150, 200], yt, xtitle=T('Training step', '训练步') if o.get('xtitle', True) else None)
    refs = ((ORACLE['page1_full_match'], o.get('ref84', T('Some result on page 1 fully matches', '第一页有完全符合的商品'))),
            (ORACLE['result1_full_match'], o.get('ref54', T('The first result fully matches', '第 1 条结果完全符合'))))
    mode = o.get('ref', 'above')
    for k, (v, label) in enumerate(refs):
        svg.line(A[0], sy(v), A[2], sy(v), 'leader', 'stroke-dasharray="4 3"')
        txt = T(f'{label[0]} · {v:.0f}%', f'{label[1]} · {v:.0f}%')
        if mode == 'right':
            svg.text(A[2] + 6, sy(v) + 4, T(f'{v:.0f}%'), cls='t-muted', size=FS_TICK)
        elif mode == 'below54' and k == 1:
            svg.text(A[0] + 6, sy(v) + 14, txt, cls='t-muted', size=FS_TICK)
        else:
            svg.text(A[0] + 6, sy(v) - 5, txt, cls='t-muted', size=FS_TICK)
    for r in reversed(CURVES):
        pts = val_pts(r)
        path_line(svg, pts, sx, sy, IDX[r])
        if o.get('dots', 2.4):
            dots(svg, pts, sx, sy, IDX[r], r=o.get('dots', 2.4), ring=False)
        hits(svg, pts, sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}%')
    key = o.get('key', 'band')
    if key:
        kx, ky = (sx(160) + 6, A[3] - 56) if key == 'band' else (A[0] + 8, A[1] + 12)
        if key == 'band-top':
            kx, ky = sx(160) + 6, sy(48) + 2
        svg.text(kx, ky, o.get('key_head', T('Steps 160–200', '第 160–200 步')), cls='t-muted', size=FS_TICK)
        for j, r in enumerate(CURVES):
            yy = ky + 15 + j * 14
            svg.line(kx, yy - 4, kx + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
            svg.text(kx + 17, yy, f'{late(r):.1f}', cls='t-strong' if r == 'sft_gigpo' else '', size=FS_TICK)
    return sx, sy


def back_lines(svg, B, o=None):
    """(b) share of training rollouts that use Back to Search, centred moving average (window 2*half+1)."""
    o = o or {}
    half, ymax = o.get('half', 4), o.get('ymax', 40)
    sx, sy = scale(1, 200, B[0], B[2]), scale(0, ymax, B[3], B[1])
    panel_title(svg, B[0], B[1] - 16, o.get('letter', 'b'), o.get('title', T('Going back in training', '训练中的回退')),
                o.get('sub', T('% of rollouts', '占 rollout %')))
    frame(svg, B, sx, sy, [1, 50, 100, 150, 200], list(range(0, ymax + 1, 10)), xtitle=T('Training step', '训练步'))
    ends = []
    for r in reversed(CURVES):
        avg = centred(choice_pts(r, 'used_back'), half)
        path_line(svg, avg, sx, sy, IDX[r], width=o.get('width'))
        hits(svg, avg[4::5], sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}% ({2 * half + 1}-step mean)')
        ends.append((sy(avg[-1][1]), f'{avg[-1][1]:.0f}%', 't-strong' if r == 'sft_gigpo' else ''))
    label_stack(svg, B[2] + 6, ends, min_gap=13, size=FS_TICK)


DUMB_METRICS = (('first_rank1', T('Opens the first result first', '先打开第 1 条结果')),
                ('used_back', T('Goes back to the results', '退回搜索结果')))


def dumbbell(svg, B, o=None):
    """(b) as dumbbells: for each run and metric, steps 1-20 (hollow) -> steps 151-200 (filled), share of rollouts."""
    o = o or {}
    sx = scale(0, 100, B[0] + o.get('label_w', 0), B[2])
    panel_title(svg, B[0], B[1] - 16, o.get('letter', 'b'), o.get('title', T('How the rollouts pick', '训练中怎样挑商品')),
                o.get('sub', T('% of rollouts, steps 1–20 → 151–200', '占 rollout %，第 1–20 → 151–200 步')))
    y = B[1] + 8
    rh, gap = o.get('row_h', 21), o.get('group_gap', 14)
    x_axis_y = None
    for mi, (col, mlabel) in enumerate(DUMB_METRICS):
        svg.text(B[0], y + 4, mlabel, cls='t-strong', size=FS_TICK)
        y += 16
        for r in CURVES:
            a, b = window(r, col, 1, 20), window(r, col, 151, 200)
            svg.line(sx(0), y, sx(100), y, 'grid')
            svg.line(sx(a), y, sx(b), y, f'line l{IDX[r]}', 'stroke-width="2.4"')
            svg.add(ring(sx(a), y, 3.6, 1.8, f's{IDX[r]}'))
            svg.mark(f'{NAME[r][0]} · {mlabel[0]}: {a:.0f}% → {b:.0f}%',
                     f'<circle cx="{sx(b):.1f}" cy="{y:.1f}" r="4.4" class="dot s{IDX[r]}"/>')
            right = b >= a
            svg.text(sx(b) + (8 if right else -8), y + 4, f'{b:.0f}%', cls='t-strong' if r == 'sft_gigpo' else '',
                     anchor='start' if right else 'end', size=FS_TICK)
            y += rh
        y += gap
        x_axis_y = y - gap
    for v in (0, 50, 100):
        svg.text(sx(v), x_axis_y + 6, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return x_axis_y


def polyline_pts(pts, sx, sy):
    return ' '.join(f'{"M" if i == 0 else "L"}{sx(x):.1f},{sy(y):.1f}' for i, (x, y) in enumerate(pts))


BUY_ORDER = ('base', 'grpo', 'gigpo', 'gigpo_score', 'sft', 'sft_gigpo')
SUCCESS_NAME = {'base': T('Base model', '基座模型'), 'grpo': T('GRPO'), 'gigpo': T('StepCredit-RL'),
                'gigpo_score': T('+ partial credit', '+ 按完成度给分'), 'sft': T('Expert SFT', '专家 SFT'),
                'sft_gigpo': T('Expert SFT → StepCredit-RL', '专家 SFT → StepCredit-RL')}


def scatter(svg, A, narrow, o=None):
    """Bought (x) against fully matching purchases (y); dashed curves of equal success x * y / 100.
    Options: xr (x0, x1), yr (y0, y1), iso (levels), arrows [(from, to, dashed)], labels {key: (dx, dy, anchor)},
    two_line (name and success on two lines), iso_label ('end' | 'inside' | 'left'), hollow (keys drawn hollow)."""
    o = o or {}
    x0, x1 = o.get('xr', (78, 101))
    y0, y1 = o.get('yr', (20, 80))
    sx, sy = scale(x0, x1, A[0], A[2]), scale(y0, y1, A[3], A[1])
    frame(svg, A, sx, sy, o.get('xticks', [80, 85, 90, 95, 100]), o.get('yticks', list(range(y0, y1 + 1, 10))),
          xtitle=o.get('xtitle', T('Episodes that end with a purchase, %', '下单的局 %')),
          ytitle=o.get('ytitle', T('Purchases that fully match, %', '下单后完全符合 %')))
    mode = o.get('iso_label', 'end')
    for s in o.get('iso', (30, 40, 50, 60)):
        pts = iso_pts(s, x0, x1, y0, y1)
        if not pts:
            continue
        svg.path(polyline_pts(pts, sx, sy), 'leader', 'stroke-dasharray="4 3"')
        if mode == 'end':
            ex, ey = pts[-1]
            svg.text(sx(ex) + 5, sy(ey) + 4, T(f'{s}% success', f'成功率 {s}%'), cls='t-faint', size=FS_TICK)
        elif mode == 'inside':
            ex, ey = pts[-1]
            svg.text(sx(ex) - 4, sy(ey) - 6, T(f'{s}%'), cls='t-faint', anchor='end', size=FS_TICK)
        elif mode == 'left':
            ex, ey = pts[0]
            svg.text(sx(ex) + 4, sy(ey) - 6, T(f'{s}%'), cls='t-faint', size=FS_TICK)
    for a, c, dashed in o.get('arrows', ()):
        ax, ay, cx, cy = sx(BUY[a]['bought']), sy(BUY[a]['precision']), sx(BUY[c]['bought']), sy(BUY[c]['precision'])
        # stop short of both markers
        import math
        d = math.hypot(cx - ax, cy - ay)
        ux, uy = (cx - ax) / d, (cy - ay) / d
        if dashed:
            svg.line(ax + ux * 8, ay + uy * 8, cx - ux * 9, cy - uy * 9, 'arrow', 'stroke-dasharray="3 3"')
            arrow(svg, cx - ux * 14, cy - uy * 14, cx - ux * 8.5, cy - uy * 8.5)
        else:
            arrow(svg, ax + ux * 8, ay + uy * 8, cx - ux * 8.5, cy - uy * 8.5)
    labels = o.get('labels', {})
    hollow = o.get('hollow', ('sft',))
    for k in BUY_ORDER:
        x, y = sx(BUY[k]['bought']), sy(BUY[k]['precision'])
        inner = (ring(x, y, 4.8, 2.2, f's{IDX[k]}') if k in hollow else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.2" class="dot s{IDX[k]}"/>')
        svg.mark(f'{NAME[k][0]}: {BUY[k]["bought"]:.1f}% buy, {BUY[k]["precision"]:.1f}% of purchases fully match, '
                 f'success {BUY[k]["success"]:.1f}%', inner)
        dx, dy, anchor = labels.get(k, (9, 4, 'start'))
        name = SUCCESS_NAME[k] if o.get('short_names', True) else NAME[k]
        sval = f'{BUY[k]["success"]:.1f}%'
        if o.get('two_line', False):
            svg.text(x + dx, y + dy, name, anchor=anchor, size=FS_TICK)
            svg.text(x + dx, y + dy + 13, T(f'success {sval}', f'成功率 {sval}'), cls='t-strong', anchor=anchor, size=FS_TICK)
        else:
            svg.text(x + dx, y + dy, T(f'{name[0]}  {sval}', f'{name[1]}  {sval}'), anchor=anchor, size=FS_TICK)
    return sx, sy


STACK = (('success', 'box-fill', T('Success', '成功')),
         ('wrong_product_match_on_page1', 's-red', T('Wrong product, though a full match was on page 1', '买错商品，但第一页有完全符合的')),
         ('other_failed', 'pn-red', T('Other wrong purchases', '其他买错')),
         ('no_purchase', 'pn-gray', T('No purchase', '没下单')))


def stacked(svg, A, narrow, o=None):
    """Every setting as one 100 % bar of its validation episodes: success | wrong product although a full match was on
    the first results page | other wrong purchases | no purchase."""
    o = o or {}
    order = o.get('order', ('base', 'grpo', 'gigpo', 'gigpo_score', 'sft', 'sft_gigpo'))
    lw = o.get('label_w', 170 if not narrow else 0)
    sx = scale(0, 100, A[0] + lw, A[2])
    bh, pitch = o.get('bar_h', 16), o.get('pitch', 30 if not narrow else 40)
    y = A[1]
    for k in order:
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        if narrow:
            svg.text(A[0], y - 4, SUCCESS_NAME[k], size=FS_TICK)
            yb = y
        else:
            svg.text(A[0] + lw - 10, y + bh / 2 + 4, SUCCESS_NAME[k], anchor='end', size=FS_TICK)
            yb = y
        x = 0.0
        for col, cls, lab in STACK:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{SUCCESS_NAME[k][0]} · {lab[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{yb:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            if col == 'success':
                svg.text(sx(x + v) - 6, yb + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            x += v
        y += pitch
    return y
