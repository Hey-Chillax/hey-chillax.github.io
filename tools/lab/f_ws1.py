"""WebShop figures, the first drawings and round 1 (2026-12-06). See f_ws_kit.py for the data and the colours.

What the figures have to carry (all measured, resume-experiments-report.md section 12; single seed):
  scr-webshop      StepCredit-RL from the base model 22.8 -> 55.8 % (steps 160-200: 54.8), GRPO 50.9, expert SFT ->
                   StepCredit-RL 60.6 after SFT and 63.9 at steps 160-200. On StepCredit-RL's own first results pages
                   the first result fully matches the instruction in 54.2 % of the episodes and some result of the ten
                   in 84.2 %: the run from the base model ends where the first result stops, the run with the
                   demonstrations passes it. In training, the run from the base model stops going back to the search
                   results (15 % -> 6 % of rollouts); with the demonstrations about a quarter of the rollouts go back.
  scr-webshop-buy  success = (episodes that buy) x (purchases that fully match). GRPO 85.9 x 59.3, StepCredit-RL
                   96.2 x 57.0, partial credit 99.8 x 52.6, expert SFT 93.2 x 65.0, expert SFT -> StepCredit-RL
                   89.1 x 71.7, the base model 81.6 x 27.9. The RL settings trade one factor for the other; the
                   demonstrations raise the second.

INITIAL = the first drawing of each figure.
"""
from f_ws_kit import (CURVES, DATA, FS_LABEL, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, Svg, T, arrow,  # noqa: F401
                      centred, choice_pts, dots, frame, hits, iso_pts, keys, label_stack, late, panel_title, path_line,
                      ring, scale, val_pts)


# ============================================================================ scr-webshop, the first drawing
def curves_initial(W):
    """(a) validation success, steps 0-200, with the late window (steps 160-200) shaded and its means in a small key,
    and two dashed reference lines: the first result fully matches (54.2 %), some result on the first page fully
    matches (84.2 %). (b) share of training rollouts that use Back to Search, centred 9-step moving average.
    Desktop: (a) and (b) side by side; phones: one column."""
    narrow = W < 500
    if narrow:
        A, B, H = (44, 112, W - 46, 312), (44, 404, W - 46, 544), 592
    else:
        A, B, H = (46, 78, 420, 308), (494, 78, W - 46, 308), 356
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)

    # (a) validation success
    sx, sy = scale(0, 200, A[0], A[2]), scale(0, 90, A[3], A[1])
    svg.rect(sx(160), A[1], sx(200) - sx(160), A[3] - A[1], 'band')
    panel_title(svg, A[0], A[1] - 16, 'a', T('Validation success', '验证成功率'), T('% of 500 test goals', '占 500 个测试目标 %'))
    frame(svg, A, sx, sy, [0, 50, 100, 150, 200], [0, 20, 40, 60, 80], xtitle=T('Training step', '训练步'))
    for v, label in ((ORACLE['page1_full_match'], T('Some result on page 1 fully matches', '第一页有完全符合的商品')),
                     (ORACLE['result1_full_match'], T('The first result fully matches', '第 1 条结果完全符合'))):
        svg.line(A[0], sy(v), A[2], sy(v), 'leader', 'stroke-dasharray="4 3"')
        svg.text(A[0] + 6, sy(v) - 5, T(f'{pick_en(label)} ({v:.0f}%)', f'{label[1]}（{v:.0f}%）'), cls='t-muted', size=FS_TICK)
    for r in reversed(CURVES):
        pts = val_pts(r)
        path_line(svg, pts, sx, sy, IDX[r])
        dots(svg, pts, sx, sy, IDX[r], r=2.4, ring=False)
        hits(svg, pts, sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}%')
    kx, ky = sx(160) + 6, A[3] - 56
    svg.text(kx, ky, T('Steps 160–200', '第 160–200 步'), cls='t-muted', size=FS_TICK)
    for j, r in enumerate(CURVES):
        yy = ky + 15 + j * 14
        svg.line(kx, yy - 4, kx + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
        svg.text(kx + 17, yy, f'{late(r):.1f}', cls='t-strong' if r == 'sft_gigpo' else '', size=FS_TICK)

    # (b) Back to Search in training
    sx, sy = scale(1, 200, B[0], B[2]), scale(0, 40, B[3], B[1])
    panel_title(svg, B[0], B[1] - 16, 'b', T('Going back in training', '训练中的回退'), T('% of rollouts', '占 rollout %'))
    frame(svg, B, sx, sy, [1, 50, 100, 150, 200], [0, 10, 20, 30, 40], xtitle=T('Training step', '训练步'))
    ends = []
    for r in reversed(CURVES):
        avg = centred(choice_pts(r, 'used_back'))
        path_line(svg, avg, sx, sy, IDX[r])
        hits(svg, avg[4::5], sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}% (9-step mean)')
        ends.append((sy(avg[-1][1]), f'{avg[-1][1]:.0f}%', 't-strong' if r == 'sft_gigpo' else ''))
    label_stack(svg, B[2] + 6, ends, min_gap=13, size=FS_TICK)
    return svg


def pick_en(t):
    return t[0] if isinstance(t, tuple) else t


# ============================================================================ scr-webshop-buy, the first drawing
BUY_ORDER = ('base', 'grpo', 'gigpo', 'gigpo_score', 'sft', 'sft_gigpo')
BUY_ARROWS = (('base', 'grpo'), ('base', 'gigpo'), ('gigpo', 'gigpo_score'), ('base', 'sft'), ('sft', 'sft_gigpo'))


def buy_initial(W):
    """One plot: x = episodes that end with a purchase, y = purchases that fully match; dashed curves of equal success
    (x * y / 100 = 30, 40, 50, 60 %). Each setting is a point (filled: after RL; hollow: partial credit and the SFT
    checkpoint), with arrows from where it started and a direct label (name and success)."""
    narrow = W < 500
    if narrow:
        A, H = (44, 54, W - 20, 330), 380
    else:
        A, H = (56, 40, W - 120, 380), 430
    svg = Svg(W, H, LABEL_BUY)
    x0, x1, y0, y1 = 78, 101, 20, 80
    sx, sy = scale(x0, x1, A[0], A[2]), scale(y0, y1, A[3], A[1])
    frame(svg, A, sx, sy, [80, 85, 90, 95, 100], [20, 30, 40, 50, 60, 70, 80], xtitle=T('Episodes that end with a purchase, %', '下单的局 %'),
          ytitle=T('Purchases that fully match, %', '下单后完全符合 %'))
    for s in (30, 40, 50, 60):
        pts = iso_pts(s, x0, x1, y0, y1)
        svg.path(polyline_pts(pts, sx, sy), 'leader', 'stroke-dasharray="4 3"')
        ex, ey = pts[-1]
        svg.text(sx(ex) + 5, sy(ey) + 4, T(f'{s}% success', f'成功率 {s}%'), cls='t-faint', size=FS_TICK)
    b = DATA['buy']
    for a, c in BUY_ARROWS:
        arrow(svg, sx(b[a]['bought']), sy(b[a]['precision']), sx(b[c]['bought']), sy(b[c]['precision']))
    for k in BUY_ORDER:
        x, y = sx(b[k]['bought']), sy(b[k]['precision'])
        hollow = k in ('gigpo_score', 'sft')
        inner = (ring(x, y, 4.6, 2.2, f's{IDX[k]}') if hollow else f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="dot s{IDX[k]}"/>')
        svg.mark(f'{NAME[k][0]}: {b[k]["bought"]:.1f}% buy, {b[k]["precision"]:.1f}% of purchases fully match, success {b[k]["success"]:.1f}%', inner)
        svg.text(x + 9, y + 4, T(f'{NAME[k][0]} {b[k]["success"]:.1f}%', f'{NAME[k][1]} {b[k]["success"]:.1f}%'), size=FS_TICK)
    return svg


def polyline_pts(pts, sx, sy):
    return ' '.join(f'{"M" if i == 0 else "L"}{sx(x):.1f},{sy(y):.1f}' for i, (x, y) in enumerate(pts))


INITIAL = {'scr-webshop': curves_initial, 'scr-webshop-buy': buy_initial}


# ============================================================================ round 1
from f_ws_kit import back_lines, dumbbell, scatter, stacked, val_panel, STACK  # noqa: E402
from d_kit import key_chips  # noqa: E402

BASE = dict(INITIAL)


def curves_aes(W):
    """Polish of the first drawing: (a) the 54 % reference label goes under its line (above it, it sat against the teal
    curve); the reference labels read 'name · value'. (b) a 21-step centred mean instead of 9 steps: at 9 steps the
    curves swing by 20 points and the level of each run is hard to read; y up to 40 % stays."""
    narrow = W < 500
    if narrow:
        A, B, H = (44, 112, W - 46, 312), (44, 404, W - 46, 544), 592
    else:
        A, B, H = (46, 78, 420, 308), (494, 78, W - 46, 308), 356
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    val_panel(svg, A, {'ref': 'below54'})
    back_lines(svg, B, {'half': 10})
    return svg


def curves_inno(W):
    """New idea for (b): what the policy learns about picking, as dumbbells from steps 1-20 (hollow) to steps 151-200
    (filled): opening the first result first (StepCredit-RL from the base model 20 % -> 78 %) and going back to the
    results (15 % -> 6 %); the run with the demonstrations keeps going back (27 % -> 27 %). (a) as in the aesthetic
    version."""
    narrow = W < 500
    if narrow:
        A, B, H = (44, 112, W - 46, 312), (44, 404, W - 46, 590), 640
    else:
        A, B, H = (46, 78, 420, 308), (494, 78, W - 46, 308), 356
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    val_panel(svg, A, {'ref': 'below54'})
    dumbbell(svg, B, {'row_h': 20 if not narrow else 19})
    return svg


BUY_LABELS = {'base': (10, 4, 'start'), 'grpo': (-10, -8, 'end'), 'gigpo': (-9, -9, 'end'),
              'gigpo_score': (-6, 18, 'end'), 'sft': (10, 4, 'start'), 'sft_gigpo': (10, -6, 'start')}


def buy_aes(W):
    """Polish: no arrows from the base model (three long crossing lines); arrows only for the two moves the text
    discusses (StepCredit-RL -> partial credit, dashed: a reward change; expert SFT -> RL); every label placed inside
    the plot; y from 20 to 80 stays; on phones the labels take two lines (name, then success)."""
    narrow = W < 500
    if narrow:
        A, H = (44, 54, W - 22, 360), 410
        labels = {'base': (8, 4, 'start'), 'grpo': (-8, -18, 'end'), 'gigpo': (-8, -20, 'end'),
                  'gigpo_score': (-6, 14, 'end'), 'sft': (8, 2, 'start'), 'sft_gigpo': (8, -14, 'start')}
        o = {'two_line': True, 'labels': labels, 'iso_label': 'left'}
    else:
        A, H = (56, 40, W - 110, 380), 430
        o = {'labels': BUY_LABELS}
    svg = Svg(W, H, LABEL_BUY)
    o['arrows'] = (('gigpo', 'gigpo_score', True), ('sft', 'sft_gigpo', False))
    scatter(svg, A, narrow, o)
    return svg


def buy_inno(W):
    """New idea: the same split as one 100 % bar per setting (validation episodes): success, a wrong product although a
    full match was on the first results page, other wrong purchases, no purchase. It shows directly that the demonstrations
    shrink the 'wrong product, a match was one click away' part (23 % -> 14 %) while the RL settings move episodes between
    'no purchase' and 'wrong purchase'."""
    narrow = W < 500
    A = (44 if narrow else 20, 58, W - 20, 0)
    svg = Svg(W, 340 if not narrow else 400, LABEL_BUY)
    items = [(cls, lab) for _, cls, lab in STACK]
    if narrow:
        key_chips(svg, A[0], 18, items[:2], gap=14)
        key_chips(svg, A[0], 36, items[2:], gap=14)
        A = (A[0], 80, A[2], 0)
    else:
        key_chips(svg, A[0], 18, items, gap=14)
    bottom = stacked(svg, A, narrow)
    svg.h = bottom + 6
    return svg


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': buy_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': buy_inno}


# ---------------------------------------------------------------------------- round 1, the merge
from f_ws_kit import BUY, SEL, window, ring as _ring  # noqa: E402


def dumbbell_v2(svg, B, narrow, o=None):
    """(b) dumbbells with their own key (hollow: steps 1-20, filled: steps 151-200); the early value is written faint
    next to the hollow end, the late value next to the filled end; when the two ends are within 4 points only the late
    value is written."""
    o = o or {}
    from f_ws_kit import DUMB_METRICS
    sx = scale(0, 100, B[0], B[2] - (28 if not narrow else 30))
    panel_title(svg, B[0], B[1] - 16, 'b', T('How training rollouts pick', '训练 rollout 怎样挑商品'), T('% of rollouts', '占 rollout %'))
    ky = B[1] + 4
    svg.add(_ring(B[0] + 4, ky - 4, 3.4, 1.6, 's3'))
    svg.text(B[0] + 12, ky, T('Steps 1–20', '第 1–20 步'), cls='t-muted', size=FS_TICK)
    x2 = B[0] + 12 + svg.tw('Steps 1–20', FS_TICK) + 16
    svg.circle(x2 + 4, ky - 4, 4, 's3')
    svg.text(x2 + 12, ky, T('steps 151–200', '第 151–200 步'), cls='t-muted', size=FS_TICK)
    y = ky + o.get('first_gap', 26)
    rh, gap = o.get('row_h', 19), o.get('group_gap', 12)
    for col, mlabel in DUMB_METRICS:
        svg.text(B[0], y, mlabel, cls='t-strong', size=FS_TICK)
        y += 15
        for r in CURVES:
            a, b = window(r, col, 1, 20), window(r, col, 151, 200)
            svg.line(sx(0), y, sx(100), y, 'grid')
            svg.line(sx(a), y, sx(b), y, f'line l{IDX[r]}', 'stroke-width="2.4"')
            svg.add(_ring(sx(a), y, 3.6, 1.8, f's{IDX[r]}'))
            svg.mark(f'{NAME[r][0]} · {mlabel[0]}: {a:.0f}% → {b:.0f}%', f'<circle cx="{sx(b):.1f}" cy="{y:.1f}" r="4.4" class="dot s{IDX[r]}"/>')
            right = b >= a
            svg.text(sx(b) + (8 if right else -8), y + 4, f'{b:.0f}%', cls='t-strong' if r == 'sft_gigpo' else '',
                     anchor='start' if right else 'end', size=FS_TICK)
            if abs(b - a) >= 4:
                svg.text(sx(a) + (-8 if right else 8), y + 4, f'{a:.0f}', cls='t-faint', anchor='end' if right else 'start', size=FS_TICK)
            y += rh
        y += gap
    yb = y - gap - rh + 14
    for v in (0, 50, 100):
        svg.text(sx(v), yb + 8, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return yb + 8


def curves_merged(W):
    """(a) from the aesthetic version; on phones the 54 % label is shorter ('First result matches · 54%') so it ends
    before the curves reach that height. (b) the dumbbells of the innovative version, with a key for the two ends,
    the early value next to the hollow end, and a shorter subtitle (the long one ran out of the figure)."""
    narrow = W < 500
    if narrow:
        A, B, H = (44, 112, W - 46, 312), (44, 404, W - 46, 590), 610
    else:
        A, B, H = (46, 78, 420, 308), (494, 78, W - 30, 308), 356
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54'}
    if narrow:
        o['ref54'] = T('First result matches', '第 1 条符合')
        o['ref84'] = T('Some result on page 1 matches', '第一页有符合的')
    val_panel(svg, A, o)
    bottom = dumbbell_v2(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


def stacked_v2(svg, A, narrow, o=None):
    """One 100 % bar per setting: success | wrong product although a full match was on page 1 | other wrong purchases |
    no purchase. Right of each bar: the share of episodes that buy and the share of purchases that fully match
    (success = their product)."""
    o = o or {}
    from f_ws_kit import STACK, SUCCESS_NAME
    order = o.get('order', ('base', 'grpo', 'gigpo', 'gigpo_score', 'sft', 'sft_gigpo'))
    lw = o.get('label_w', 168 if not narrow else 0)
    rw = o.get('right_w', 112 if not narrow else 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = o.get('bar_h', 16), o.get('pitch', 30 if not narrow else 44)
    y = A[1]
    if not narrow:
        svg.text(A[2], y - 10, T('buy · match', '下单 · 买对'), cls='t-muted', anchor='end', size=FS_TICK)
    for k in order:
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        if narrow:
            svg.text(A[0], y - 5, SUCCESS_NAME[k], size=FS_TICK)
            svg.text(A[2], y - 5, T(f'buy {BUY[k]["bought"]:.0f}% · match {BUY[k]["precision"]:.0f}%', f'下单 {BUY[k]["bought"]:.0f}% · 买对 {BUY[k]["precision"]:.0f}%'),
                     cls='t-muted', anchor='end', size=FS_TICK)
        else:
            svg.text(A[0] + lw - 10, y + bh / 2 + 4, SUCCESS_NAME[k], anchor='end', size=FS_TICK)
            svg.text(A[2], y + bh / 2 + 4, f'{BUY[k]["bought"]:.0f}% · {BUY[k]["precision"]:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
        x = 0.0
        for col, cls, lab in STACK:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{SUCCESS_NAME[k][0]} · {lab[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{y:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            if col == 'success':
                svg.text(sx(x + v) - 6, y + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            if col == 'wrong_product_match_on_page1' and sx(x + v) - sx(x) > 30:
                svg.text((sx(x) + sx(x + v)) / 2, y + bh / 2 + 4, f'{v:.0f}', cls='t-on', anchor='middle', size=FS_TICK)
            x += v
        y += pitch
    return y


def buy_merged(W):
    """The innovative version (bars) carries the argument better than the scatter: the part that the demonstrations
    shrink is 'wrong product although a full match was on page 1' (28 -> 23 -> 14 % of episodes), which the scatter
    cannot show; the scatter's point (success = buying x buying right) is kept as the two numbers right of each bar.
    The red part is labelled with its value."""
    narrow = W < 500
    from f_ws_kit import STACK
    svg = Svg(W, 360 if not narrow else 420, LABEL_BUY)
    items = [(cls, lab) for _, cls, lab in STACK]
    if narrow:
        key_chips(svg, 20, 18, items[:2], gap=14)
        key_chips(svg, 20, 36, items[2:], gap=14)
        A = (20, 84, W - 20, 0)
    else:
        key_chips(svg, 20, 18, items, gap=14)
        A = (20, 70, W - 20, 0)
    bottom = stacked_v2(svg, A, narrow)
    svg.h = bottom + 4
    return svg


MERGED = {'scr-webshop': curves_merged, 'scr-webshop-buy': buy_merged}
NOTES = {
    'scr-webshop': ('Aesthetic: the 54% label under its line; (b) smoothed over 21 steps (at 9 steps the curves swing by '
                    '20 points). Innovative: (b) as dumbbells, steps 1–20 -> 151–200, for opening the first result first and '
                    'going back. Merge: (a) aesthetic (shorter reference labels on phones, where the long 54% label crossed the '
                    'curves); (b) the dumbbells, which state the change directly (20% -> 78%, 15% -> 6%) where the smoothed lines '
                    'still swing; with a key for the two ends and the early values.'),
    'scr-webshop-buy': ('Aesthetic: no arrows from the base model, two short arrows for the moves the text discusses, labels '
                        'inside the plot. Innovative: one 100% bar per setting. Merge: the bars, with buy / match written right '
                        'of each bar: the bars show the part the demonstrations shrink (wrong product although a full match was on '
                        'page 1), which the scatter cannot, and keep the scatter\'s point as two numbers.'),
}
