"""WebShop figures, round 5 (2026-12-06). BASE = round 4's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 6; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, FS_TICK, LABEL_BUY, LABEL_CURVES, ORACLE, SEL, STACK, SUCCESS_NAME, Svg, T, keys,  # noqa: F401
                      ring, scale, val_panel, val_pts)
import f_ws2 as R2  # noqa: E402
import f_ws3 as R3  # noqa: E402
import f_ws4 as R4  # noqa: E402

BASE = dict(R4.MERGED)


# ============================================================================ scr-webshop
def curves_aes(W):
    """Polish: the late values right of the plot get a short tick in their run's colour (they are matched to a curve by
    position only; StepCredit-RL's 54.8 and GRPO's 50.9 sit 13 px apart, next to two curves that cross there)."""
    svg = R4.curves_aes(W)
    narrow, A, _, _ = R2.curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
    from c_kit import label_stack  # noqa: F401
    sy = scale(0, 90, A[3], A[1])
    from f_ws_kit import IDX, late
    placed, prev = [], None
    for r in sorted(CURVES, key=lambda r: sy(late(r))):
        ty = sy(late(r)) + 4
        if prev is not None and ty - prev < 13:
            ty = prev + 13
        prev = ty
        placed.append((r, ty))
    # the values were drawn at A[2] + 6; put a 6-px tick in the run's colour between the plot edge and the value
    for r, ty in placed:
        svg.add(f'<line x1="{A[2] + 1:.1f}" y1="{ty - 4:.1f}" x2="{A[2] + 5:.1f}" y2="{ty - 4:.1f}" class="line l{IDX[r]}" stroke-width="2"/>')
    return svg


def shift_values(svg, A):
    """Move the late values 6 px right to make room for the ticks (they are the only texts at x = A[2] + 6)."""
    x_old = f'x="{A[2] + 6:.1f}"'
    x_new = f'x="{A[2] + 9:.1f}"'
    svg.parts = [p.replace(x_old, x_new) if p.startswith('<text') and x_old in p else p for p in svg.parts]
    return svg


def curves_aes2(W):
    narrow, A, _, _ = R2.curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
    return shift_values(curves_aes(W), A)


def curves_inno(W):
    """New idea: the start of the teal curve is labelled 'after SFT 60.6' (its step 0 is the SFT checkpoint, the blue
    and orange curves start from the base model at 22.8 / 22.4); the label sits above the curve's first points, under
    the 84 % line."""
    svg = curves_aes2(W)
    narrow, A, _, _ = R2.curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
    sx, sy = scale(0, 200, A[0], A[2]), scale(0, 90, A[3], A[1])
    s0 = val_pts('sft_gigpo')[0][1]
    b0 = val_pts('gigpo')[0][1]
    svg.text(sx(0) + 6, sy(s0) - 10, T(f'Step 0: {s0:.1f} after SFT, {b0:.1f} from the base model', f'第 0 步：SFT 后 {s0:.1f}，基座 {b0:.1f}')
             if not narrow else T(f'Step 0 after SFT: {s0:.1f}', f'SFT 后第 0 步：{s0:.1f}'), cls='t-muted', size=FS_TICK)
    return svg


# ============================================================================ scr-webshop-buy
def buy_aes(W):
    """Polish: on phones the run's mark goes before its name, as on desktop (after the name it read as part of the
    right-hand numbers)."""
    if W >= 500:
        return R4.buy_merged(W)
    svg = R4.buy_merged(W)
    # rebuild the phone rows' names with the mark in front: move every row name 20 px right and draw the marks at x=20
    import re
    names = {SUCCESS_NAME[k][0] for k in SUCCESS_NAME} | {'+ partial-credit reward'}
    out = []
    for p in svg.parts:
        m = re.match(r'<text x="20\.0" y="([\d.]+)" font-size="11">(.*?)</text>', p)
        if m and m.group(2).replace('&gt;', '>') in names | {n.replace('→', '→') for n in names}:
            p = p.replace('x="20.0"', 'x="40.0"', 1)
        out.append(p)
    # drop the old marks (drawn right of the names) and draw new ones at x = 20
    keep = []
    for p in out:
        if (p.startswith('<line') and 'stroke-width="2.4"' in p and 'class="line l' in p) or \
           (p.startswith('<circle') and 'class="s3"' in p and 'r="3.6"' in p) or \
           (p.startswith('<circle') and 'class="s6"' in p and 'r="4.5' in p) or \
           (p.startswith('<circle') and 'class="box"' in p and 'r="2.7' in p):
            continue
        keep.append(p)
    svg.parts = keep
    A = (20, 76, W - 20, 0)
    pitch = 42
    y = A[1]
    rows = [('base', y)]
    y += pitch + 8
    for _, ks in R2.GROUPS:
        y += 18
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 6
    marks = {'base': 's3', 'grpo': 'l2', 'gigpo': 'l1', 'gigpo_score': 'l1', 'sft': 'ring6', 'sft_gigpo': 'l6'}
    for k, yy in rows:
        cy, x0 = yy - 9, 20
        m = marks[k]
        if m == 's3':
            svg.circle(x0 + 7, cy, 3.6, 's3')
        elif m == 'ring6':
            svg.add(ring(x0 + 7, cy, 3.6, 1.8, 's6'))
        else:
            dash = ' stroke-dasharray="3 2"' if k == 'gigpo_score' else ''
            svg.add(f'<line x1="{x0:.1f}" y1="{cy:.1f}" x2="{x0 + 14:.1f}" y2="{cy:.1f}" class="line {m}" stroke-width="2.4"{dash}/>')
    return svg


def buy_inno(W):
    """New idea: the right-hand side written as the decomposition it is, 'success = buys x matches', with the head
    on one line and each row as '96% × 57%'. Desktop only; phones as the aesthetic version."""
    if W < 500:
        return buy_aes(W)
    svg = R4.buy_merged(W)
    import re
    A = (20, 64, W - 20, 0)
    xa, xb = A[2] - 64, A[2]
    out = []
    for p in svg.parts:
        if p.startswith('<text') and (f'x="{xa:.1f}"' in p or f'x="{xb:.1f}"' in p):
            continue     # the two old columns and their heads
        out.append(p)
    svg.parts = out
    svg.text(A[2], A[1] - 9, T('success = buys × matches', '成功率 = 下单 × 符合'), cls='t-muted', anchor='end', size=FS_TICK)
    pitch, bh = 27, 16
    y = A[1]
    rows = [('base', y)]
    y += pitch + 8
    for _, ks in R2.GROUPS:
        y += 16
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 6
    for k, yy in rows:
        svg.text(A[2], yy + bh / 2 + 4, f'{BUY[k]["bought"]:.0f}% × {BUY[k]["precision"]:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
    return svg


AES = {'scr-webshop': curves_aes2, 'scr-webshop-buy': buy_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': buy_inno}


# ============================================================================ round 5, the merges (clean drawings)
from f_ws_kit import DUMB_METRICS, IDX, NAME, late, panel_title, window  # noqa: E402

METRICS = (('first_rank1', T('Opens result 1 first', '先打开第 1 条')), DUMB_METRICS[1])
MARKS = {'base': 'dot3', 'grpo': 'l2', 'gigpo': 'l1', 'gigpo_score': 'l1-dash', 'sft': 'ring6', 'sft_gigpo': 'l6'}


def run_mark(svg, x, cy, k):
    m = MARKS[k]
    if m == 'dot3':
        svg.circle(x + 7, cy, 3.6, 's3')
    elif m == 'ring6':
        svg.add(ring(x + 7, cy, 3.6, 1.8, 's6'))
    else:
        cls = m.replace('-dash', '')
        dash = ' stroke-dasharray="3 2"' if m.endswith('-dash') else ''
        svg.add(f'<line x1="{x:.1f}" y1="{cy:.1f}" x2="{x + 14:.1f}" y2="{cy:.1f}" class="line {cls}" stroke-width="2.4"{dash}/>')


def curves_clean(W, step0=True, step0_dy=-10):
    """The round-4 merge drawn in one place, with the step-0 note of round 5's innovative version over the teal curve's
    first points: 'Step 0: 60.6 after SFT, 22.8 from the base model' (phones: 'Step 0 after SFT: 60.6')."""
    narrow = W < 500
    if narrow:
        A, B, H = (44, 112, W - 46, 312), (44, 404, W - 46, 590), 610
    else:
        A, B, H = (46, 78, 384, 308), (494, 78, W - 22, 308), 356
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None, **R4.refs(narrow)}
    val_panel(svg, A, o)
    R2.late_right(svg, A, narrow, head=not narrow)
    if step0:
        sx, sy = scale(0, 200, A[0], A[2]), scale(0, 90, A[3], A[1])
        s0, b0 = val_pts('sft_gigpo')[0][1], val_pts('gigpo')[0][1]
        lab = (T(f'Step 0: {s0:.1f} after SFT, {b0:.1f} from the base model', f'第 0 步：SFT 后 {s0:.1f}，基座 {b0:.1f}') if not narrow
               else T(f'Step 0 after SFT: {s0:.1f}', f'SFT 后第 0 步：{s0:.1f}'))
        svg.text(sx(0) + 6, sy(s0) + step0_dy, lab, cls='t-muted', size=FS_TICK)
    import f_ws_kit as K
    saved = K.DUMB_METRICS
    K.DUMB_METRICS = R3.DUMB_METRICS = METRICS
    try:
        bottom = R3.dumbbell_fill(svg, B, narrow)
    finally:
        K.DUMB_METRICS = R3.DUMB_METRICS = saved
    if narrow:
        svg.h = bottom + 18
    return svg


def bars_clean(W, formula=True):
    """The bars drawn in one place: key; the 54 % guide under the bars; the base model, then two groups with heads; each
    row with its run's mark before the name (desktop and phones); success, the red part and (desktop) every wide segment
    labelled; right of the bars 'success = buys × matches' with '96% × 57%' per row (phones: 'buys 96% · matches 57%'
    over the bar)."""
    narrow = W < 500
    svg = Svg(W, 420, LABEL_BUY)
    R2.buy_keys(svg, narrow)
    A = (20, 64, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    lw, rw = (176, 120) if not narrow else (0, 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, (27 if not narrow else 42)
    rows, y = [('base', A[1])], A[1] + pitch + 8
    heads = []
    for head, ks in R2.GROUPS:
        heads.append((head, y))
        y += 16 if not narrow else 18
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 6
    bottom = y - 6
    x54 = sx(ORACLE['result1_full_match'])
    svg.line(x54, A[1] - 4, x54, rows[-1][1] + bh + 4, 'leader', 'stroke-dasharray="2 3"')
    v54 = ORACLE['result1_full_match']
    lab = R4.REF54_S if narrow else R4.REF54
    if narrow:
        svg.text(x54, bottom + 16, T(f'{lab[0]} · {v54:.0f}%', f'{lab[1]} · {v54:.0f}%'), cls='t-muted', anchor='middle', size=FS_TICK)
    else:
        svg.text(x54, A[1] - 9, T(f'{lab[0]} · {v54:.0f}%', f'{lab[1]} · {v54:.0f}%'), cls='t-muted', anchor='middle', size=FS_TICK)
        svg.text(A[2], A[1] - 9, T('success = buys × matches', '成功率 = 下单 × 符合') if formula else T('buys · matches', '下单 · 符合'),
                 cls='t-muted', anchor='end', size=FS_TICK)
    for head, hy in heads:
        svg.text(A[0], hy + (4 if not narrow else -2), head, cls='t-strong', size=FS_TICK)
    name_of = dict(SUCCESS_NAME)
    name_of['gigpo_score'] = T('+ partial-credit reward', '+ 按完成度给分')
    for k, yy in rows:
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        b, m = BUY[k]['bought'], BUY[k]['precision']
        if narrow:
            run_mark(svg, A[0], yy - 9, k)
            svg.text(A[0] + 22, yy - 5, name_of[k], size=FS_TICK)
            svg.text(A[2], yy - 5, T(f'buys {b:.0f}% · matches {m:.0f}%', f'下单 {b:.0f}% · 符合 {m:.0f}%'), cls='t-muted', anchor='end', size=FS_TICK)
        else:
            nx = A[0] + lw - 10
            svg.text(nx, yy + bh / 2 + 4, name_of[k], anchor='end', size=FS_TICK)
            run_mark(svg, nx - svg.tw(name_of[k][0], FS_TICK) - 22, yy + bh / 2, k)
            svg.text(A[2], yy + bh / 2 + 4, f'{b:.0f}% × {m:.0f}%' if formula else f'{b:.0f}% · {m:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
        x = 0.0
        for col, cls, lab2 in STACK:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{name_of[k][0]} · {lab2[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{yy:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            w = sx(x + v) - sx(x)
            if col == 'success':
                svg.text(sx(x + v) - 6, yy + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            elif col == 'wrong_product_match_on_page1' and w > 22:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-on', anchor='middle', size=FS_TICK)
            elif not narrow and w > 22:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
            x += v
    svg.h = (bottom + 26) if narrow else (bottom + 6)
    return svg


MERGED = {'scr-webshop': curves_clean, 'scr-webshop-buy': bars_clean}
NOTES = {
    'scr-webshop': ('Aesthetic: a tick in each run\'s colour next to its late value. Innovative: a note over the teal curve\'s '
                    'start, "Step 0: 60.6 after SFT, 22.8 from the base model". Merge: the note (it says where each curve starts, '
                    'which the key cannot); not the ticks: two of the three sit under the curve-end dots. Drawn in one function '
                    '(curves_clean) instead of patching round 4.'),
    'scr-webshop-buy': ('Aesthetic: on phones the run marks before the names (the patch moved the marks but not the names). '
                        'Innovative: "success = buys × matches" with "96% × 57%" per row. Merge: both, in one function '
                        '(bars_clean) that draws the marks before the names on desktop and phones.'),
}
