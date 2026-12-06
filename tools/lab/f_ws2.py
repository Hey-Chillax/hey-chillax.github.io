"""WebShop figures, round 2 (2026-12-06). BASE = round 1's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 3; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, DUMB_METRICS, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, SEL, STACK,  # noqa: F401
                      SUCCESS_NAME, Svg, T, keys, late, panel_title, ring, scale, val_panel, window)
from d_kit import key_chips  # noqa: E402
import f_ws1 as R1  # noqa: E402

BASE = dict(R1.MERGED)


# ============================================================================ (b) dumbbells, round 2
def dumbbell_v3(svg, B, narrow, o=None):
    """As round 1, with: the title shortened to 'How rollouts pick' so title and subtitle fit; when the two ends are
    within 4 points the hollow ring is drawn larger, around the filled dot, so 'unchanged' reads as one mark; values
    right of the filled end."""
    o = o or {}
    sx = scale(0, 100, B[0], B[2] - (30 if not narrow else 32))
    panel_title(svg, B[0], B[1] - 16, 'b', o.get('title', T('How rollouts pick', 'rollout 怎样挑商品')), T('% of rollouts', '占 rollout %'))
    ky = B[1] + 4
    svg.add(ring(B[0] + 4, ky - 4, 3.4, 1.6, 's3'))
    svg.text(B[0] + 12, ky, T('steps 1–20', '第 1–20 步'), cls='t-muted', size=FS_TICK)
    x2 = B[0] + 12 + svg.tw('steps 1–20', FS_TICK) + 14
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
            same = abs(b - a) < 4
            if same:
                svg.add(ring(sx(a), y, 6.4, 1.6, f's{IDX[r]}'))
            else:
                svg.line(sx(a), y, sx(b), y, f'line l{IDX[r]}', 'stroke-width="2.4"')
                svg.add(ring(sx(a), y, 3.6, 1.8, f's{IDX[r]}'))
            svg.mark(f'{NAME[r][0]} · {mlabel[0]}: {a:.0f}% → {b:.0f}%', f'<circle cx="{sx(b):.1f}" cy="{y:.1f}" r="4.2" class="dot s{IDX[r]}"/>')
            right = b >= a
            off = 11 if same else 8
            svg.text(sx(b) + (off if right else -off), y + 4, f'{b:.0f}%', cls='t-strong' if r == 'sft_gigpo' else '',
                     anchor='start' if right else 'end', size=FS_TICK)
            if not same:
                svg.text(sx(a) + (-8 if right else 8), y + 4, f'{a:.0f}', cls='t-faint', anchor='end' if right else 'start', size=FS_TICK)
            y += rh
        y += gap
    yb = y - gap - rh + 14
    for v in (0, 50, 100):
        svg.text(sx(v), yb + 8, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return yb + 8


def curves_layout(W):
    narrow = W < 500
    if narrow:
        return narrow, (44, 112, W - 46, 312), (44, 404, W - 46, 590), 610
    return narrow, (46, 78, 420, 308), (494, 78, W - 22, 308), 356


def curves_aes(W):
    """Polish: (b) title and subtitle fit; an unchanged pair (expert SFT -> StepCredit-RL, 87 -> 85 %, 27 -> 27 %) is
    one ring around one dot instead of two overlapping marks; (a) unchanged."""
    narrow, A, B, H = curves_layout(W)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54'}
    if narrow:
        o.update(ref54=T('First result matches', '第 1 条符合'), ref84=T('Some result on page 1 matches', '第一页有符合的'))
    val_panel(svg, A, o)
    bottom = dumbbell_v3(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


def gap_callout(svg, A, narrow):
    """(a) the punchline at the right edge: StepCredit-RL's late mean against the first-result line, and the gap from
    StepCredit-RL to the run with the demonstrations, as a bracket labelled +9.1."""
    sy = scale(0, 90, A[3], A[1])
    x = A[2] + 6
    lo, hi = late('gigpo'), late('sft_gigpo')
    svg.path(f'M{x:.1f},{sy(lo):.1f} H{x + 5:.1f} V{sy(hi):.1f} H{x:.1f}', 'leader')
    svg.text(x + 9, (sy(lo) + sy(hi)) / 2 + 4, f'+{hi - lo:.1f}', cls='t-strong', size=FS_TICK)


def curves_inno(W):
    """New idea for (a): the late means move from a key inside the band to the right of the plot, next to where each
    curve ends, with a bracket and +9.1 between StepCredit-RL and the run with the demonstrations: the figure's point
    (one run stops at the first result, the other passes it) is read off the right edge. (b) as the aesthetic version."""
    narrow, A, B, H = curves_layout(W)
    if not narrow:
        A = (46, 78, 392, 308)
        B = (494, 78, W - 22, 308)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None}
    if narrow:
        o.update(ref54=T('First result matches', '第 1 条符合'), ref84=T('Some result on page 1 matches', '第一页有符合的'))
    val_panel(svg, A, o)
    sy = scale(0, 90, A[3], A[1])
    from c_kit import label_stack
    label_stack(svg, A[2] + 6, [(sy(late(r)), f'{late(r):.1f}', 't-strong' if r == 'sft_gigpo' else '') for r in CURVES], min_gap=13, size=FS_TICK)
    svg.text(A[2] + 6, A[1] - 2, T('160–200', '160–200'), cls='t-faint', size=FS_TICK)
    if not narrow:
        x = A[2] + 34
        lo, hi = late('gigpo'), late('sft_gigpo')
        svg.path(f'M{x:.1f},{sy(lo):.1f} H{x + 5:.1f} V{sy(hi):.1f} H{x:.1f}', 'leader')
        svg.text(x + 9, (sy(lo) + sy(hi)) / 2 + 4, f'+{hi - lo:.1f}', cls='t-strong', size=FS_TICK)
    bottom = dumbbell_v3(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


# ============================================================================ scr-webshop-buy, round 2
GROUPS = ((T('From the base model', '从基座训练'), ('grpo', 'gigpo', 'gigpo_score')),
          (T('With demonstrations', '先做专家 SFT'), ('sft', 'sft_gigpo')))


def bars_v3(svg, A, narrow, o=None):
    """As round 1's bars, in groups: the base model alone, then 'From the base model' (GRPO, StepCredit-RL, + partial
    credit) and 'With demonstrations' (expert SFT, then StepCredit-RL) under small group heads; the right-hand column
    head reads 'buys · fully matches'."""
    o = o or {}
    lw = o.get('label_w', 168 if not narrow else 0)
    rw = o.get('right_w', 118 if not narrow else 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh = o.get('bar_h', 16)
    pitch = o.get('pitch', 28 if not narrow else 42)
    y = A[1]
    if not narrow:
        svg.text(A[2], y - 22, T('buys', '下单'), cls='t-muted', anchor='end', size=FS_TICK)
        svg.text(A[2], y - 9, T('· fully matches', '· 完全符合'), cls='t-muted', anchor='end', size=FS_TICK)

    def row(k, y):
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        if narrow:
            svg.text(A[0], y - 5, SUCCESS_NAME[k], size=FS_TICK)
            svg.text(A[2], y - 5, T(f'buys {BUY[k]["bought"]:.0f}% · matches {BUY[k]["precision"]:.0f}%', f'下单 {BUY[k]["bought"]:.0f}% · 符合 {BUY[k]["precision"]:.0f}%'),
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

    row('base', y)
    y += pitch + 6
    for head, ks in GROUPS:
        if narrow:
            svg.text(A[0], y - 2, head, cls='t-strong', size=FS_TICK)
            y += 18
        else:
            svg.text(A[0], y + bh / 2 + 4 - 0, head, cls='t-strong', size=FS_TICK)
        for k in ks:
            row(k, y)
            y += pitch
        y += 8
    return y - 8


def buy_layout(W):
    narrow = W < 500
    return narrow, (20, 84 if narrow else 72, W - 20, 0)


def buy_keys(svg, narrow, x=20):
    items = [(cls, lab) for _, cls, lab in STACK]
    if narrow:
        key_chips(svg, x, 18, items[:2], gap=14)
        key_chips(svg, x, 36, items[2:], gap=14)
    else:
        key_chips(svg, x, 18, items, gap=14)


def buy_aes(W):
    """Polish: groups (the base model; from the base model; with demonstrations) with small heads in the label column;
    the right-hand head on two lines ('buys / · fully matches'); 28 px between bars."""
    narrow, A = buy_layout(W)
    svg = Svg(W, 400, LABEL_BUY)
    buy_keys(svg, narrow)
    if not narrow:
        A = (20, 92, W - 20, 0)
    bottom = bars_v3(svg, A, narrow, {'label_w': 176} if not narrow else None)
    svg.h = bottom + 6
    return svg


def buy_inno(W):
    """New idea: the change the section is about written on the figure. A bracket right of the red segments of the
    base model, StepCredit-RL and the run with the demonstrations reads 'a full match one click away: 28 -> 23 -> 14%',
    and a thin dashed guide marks 54% (the first result fully matches) across the success segments, so the bars
    show which runs pass the first result."""
    narrow, A = buy_layout(W)
    svg = Svg(W, 400, LABEL_BUY)
    buy_keys(svg, narrow)
    if not narrow:
        A = (20, 92, W - 20, 0)
    lw = 176 if not narrow else 0
    rw = 118 if not narrow else 0
    bottom = bars_v3(svg, A, narrow, {'label_w': lw} if not narrow else None)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    x54 = sx(ORACLE['result1_full_match'])
    svg.line(x54, A[1] - 6, x54, bottom - 4, 'leader', 'stroke-dasharray="2 3"')
    svg.text(x54, A[1] - 10, T(f'first result matches · {ORACLE["result1_full_match"]:.0f}%', f'第 1 条符合 · {ORACLE["result1_full_match"]:.0f}%'),
             cls='t-muted', anchor='middle', size=FS_TICK)
    svg.h = bottom + 6
    return svg


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': buy_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': buy_inno}


# ============================================================================ round 2, the merges
def late_right(svg, A, narrow, bracket=True, head=True):
    """The late means right of the plot, next to where each curve ends, with StepCredit-RL -> expert SFT ->
    StepCredit-RL bracketed (+9.1) on desktop."""
    from c_kit import label_stack
    sy = scale(0, 90, A[3], A[1])
    if head:
        svg.text(A[2] + 6, sy(late('sft_gigpo')) - 16, T('Steps 160–200', '第 160–200 步'), cls='t-faint', size=FS_TICK)
    label_stack(svg, A[2] + 6, [(sy(late(r)), f'{late(r):.1f}', 't-strong' if r == 'sft_gigpo' else '') for r in CURVES], min_gap=13, size=FS_TICK)
    if bracket and not narrow:
        x = A[2] + 36
        lo, hi = late('gigpo'), late('sft_gigpo')
        svg.path(f'M{x:.1f},{sy(lo):.1f} H{x + 5:.1f} V{sy(hi):.1f} H{x:.1f}', 'leader')
        svg.text(x + 9, (sy(lo) + sy(hi)) / 2 + 4, f'+{hi - lo:.1f}', cls='t-strong', size=FS_TICK)


def curves_merged(W):
    """The innovative version's right edge (late means next to the curve ends, +9.1 bracketed), with the head 'Steps
    160-200' over the values instead of '160-200' at the top of the plot; the band stays. (b) the aesthetic version."""
    narrow, A, B, H = curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
        B = (494, 78, W - 22, 308)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None}
    if narrow:
        o.update(ref54=T('First result matches', '第 1 条符合'), ref84=T('Some result on page 1 matches', '第一页有符合的'))
    val_panel(svg, A, o)
    late_right(svg, A, narrow, head=not narrow)
    bottom = dumbbell_v3(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


def bars_v4(svg, A, narrow, o=None):
    """Bars in groups, each group head on its own line above its rows; the right-hand column head on one line."""
    o = o or {}
    lw = o.get('label_w', 176 if not narrow else 0)
    rw = o.get('right_w', 104 if not narrow else 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh = o.get('bar_h', 16)
    pitch = o.get('pitch', 27 if not narrow else 42)
    y = A[1]
    if not narrow:
        svg.text(A[2], y - 9, T('buys · matches', '下单 · 符合'), cls='t-muted', anchor='end', size=FS_TICK)

    def row(k, y):
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        if narrow:
            svg.text(A[0], y - 5, SUCCESS_NAME[k], size=FS_TICK)
            svg.text(A[2], y - 5, T(f'buys {BUY[k]["bought"]:.0f}% · matches {BUY[k]["precision"]:.0f}%', f'下单 {BUY[k]["bought"]:.0f}% · 符合 {BUY[k]["precision"]:.0f}%'),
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

    row('base', y)
    y += pitch + 8
    for head, ks in GROUPS:
        svg.text(A[0], y + (4 if not narrow else -2), head, cls='t-strong', size=FS_TICK)
        y += 16 if not narrow else 18
        for k in ks:
            row(k, y)
            y += pitch
        y += 6
    return y - 6, sx


def buy_merged(W):
    """The aesthetic version's groups, each head on its own line, and the innovative version's dashed guide at 54 %
    (the first result fully matches) through the bars; its label above the first bar on desktop and under the last bar
    on phones (above the first bar it ran into the right-hand numbers)."""
    narrow, A = buy_layout(W)
    svg = Svg(W, 420, LABEL_BUY)
    buy_keys(svg, narrow)
    if not narrow:
        A = (20, 84, W - 20, 0)
    bottom, sx = bars_v4(svg, A, narrow)
    x54 = sx(ORACLE['result1_full_match'])
    lab = T(f'first result matches · {ORACLE["result1_full_match"]:.0f}%', f'第 1 条符合 · {ORACLE["result1_full_match"]:.0f}%')
    if narrow:
        svg.line(x54, A[1] - 4, x54, bottom + 2, 'leader', 'stroke-dasharray="2 3"')
        svg.text(x54, bottom + 16, lab, cls='t-muted', anchor='middle', size=FS_TICK)
        svg.h = bottom + 26
    else:
        svg.line(x54, A[1] - 6, x54, bottom - 4, 'leader', 'stroke-dasharray="2 3"')
        svg.text(x54, A[1] - 10, lab, cls='t-muted', anchor='middle', size=FS_TICK)
        svg.h = bottom + 6
    return svg


MERGED = {'scr-webshop': curves_merged, 'scr-webshop-buy': buy_merged}
NOTES = {
    'scr-webshop': ('Aesthetic: (b) title fits; an unchanged pair is one ring around one dot. Innovative: the late means '
                    'right of the plot next to the curve ends, with +9.1 bracketed between StepCredit-RL and the run with the '
                    'demonstrations. Merge: the innovative right edge (the point of the figure is read where the curves end), '
                    'head "Steps 160–200" over the values, the aesthetic (b).'),
    'scr-webshop-buy': ('Aesthetic: groups (base model; from the base model; with demonstrations). Innovative: a dashed guide '
                        'at 54% (the first result fully matches) through the bars. Merge: both; group heads on their own line '
                        '(next to a row label they read as part of it); the guide label under the bars on phones, where above '
                        'them it ran into the right-hand numbers.'),
}
