"""WebShop figures, round 3 (2026-12-06). BASE = round 2's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 4; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, DUMB_METRICS, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, SEL, STACK,  # noqa: F401
                      SUCCESS_NAME, Svg, T, keys, late, panel_title, ring, scale, val_panel, window)
import f_ws2 as R2  # noqa: E402

BASE = dict(R2.MERGED)


# ============================================================================ (b) dumbbells that fill the panel height
def dumbbell_fill(svg, B, narrow, o=None):
    """Round 2's dumbbells, with the rows spread over the height of (a) on desktop (they ended 120 px above it), the
    0 / 50 / 100 % labels on the bottom edge of the panel, as (a)'s tick labels."""
    o = o or {}
    sx = scale(0, 100, B[0], B[2] - (30 if not narrow else 32))
    panel_title(svg, B[0], B[1] - 16, 'b', T('How rollouts pick', 'rollout 怎样挑商品'), T('% of rollouts', '占 rollout %'))
    ky = B[1] + 4
    svg.add(ring(B[0] + 4, ky - 4, 3.4, 1.6, 's3'))
    svg.text(B[0] + 12, ky, T('steps 1–20', '第 1–20 步'), cls='t-muted', size=FS_TICK)
    x2 = B[0] + 12 + svg.tw('steps 1–20', FS_TICK) + 14
    svg.circle(x2 + 4, ky - 4, 4, 's3')
    svg.text(x2 + 12, ky, T('steps 151–200', '第 151–200 步'), cls='t-muted', size=FS_TICK)
    bottom_axis = B[3] if not narrow else None
    top = ky + 26
    if narrow:
        rh, head, gap = 19, 15, 12
    else:   # spread: two heads, six rows and one gap between the groups fill top .. bottom_axis - 22
        avail = bottom_axis - 22 - top
        head, gap = 17, 16
        rh = (avail - 2 * head - gap) / 6
    y = top
    for col, mlabel in DUMB_METRICS:
        svg.text(B[0], y, mlabel, cls='t-strong', size=FS_TICK)
        y += head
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
    yb = bottom_axis if not narrow else y - gap - rh + 14
    svg.line(sx(0), yb, sx(100), yb, 'axis')
    for v in (0, 50, 100):
        svg.line(sx(v), yb, sx(v), yb + 4, 'axis')
        svg.text(sx(v), yb + 16, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return yb + 16


def curves_aes(W):
    """Polish of round 2's merge: (b) spread over the height of (a) with its scale on an axis at the same height as
    (a)'s; the 'Steps 160–200' head right-aligned over the late values so it no longer reaches into the gutter."""
    narrow, A, B, H = R2.curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
        B = (494, 78, W - 22, 308)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None}
    if narrow:
        o.update(ref54=T('First result matches', '第 1 条符合'), ref84=T('Some result on page 1 matches', '第一页有符合的'))
    val_panel(svg, A, o)
    R2.late_right(svg, A, narrow, head=not narrow)
    bottom = dumbbell_fill(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_inno(W):
    """New idea: (a) across the full width (the main result gets 640 px instead of 338), and (b) under it as one row
    of two dumbbell groups side by side (opening the first result first | going back). Phones as before."""
    narrow = W < 500
    if narrow:
        return curves_aes(W)
    A = (46, 78, W - 80, 290)
    svg = Svg(W, 520, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    val_panel(svg, A, {'ref': 'below54', 'key': None})
    R2.late_right(svg, A, narrow)
    y0 = 380
    panel_title(svg, 46, y0 - 16, 'b', T('How rollouts pick', 'rollout 怎样挑商品'), T('% of rollouts · hollow: steps 1–20, filled: steps 151–200',
                                                                                    '占 rollout % · 空心：第 1–20 步，实心：第 151–200 步'))
    cols = [(46, W / 2 - 30), (W / 2 + 20, W - 40)]
    for (x0, x1), (col, mlabel) in zip(cols, DUMB_METRICS):
        sx = scale(0, 100, x0, x1)
        y = y0 + 8
        svg.text(x0, y, mlabel, cls='t-strong', size=FS_TICK)
        y += 18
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
            svg.text(sx(b) + ((11 if same else 8) if right else -(11 if same else 8)), y + 4, f'{b:.0f}%',
                     cls='t-strong' if r == 'sft_gigpo' else '', anchor='start' if right else 'end', size=FS_TICK)
            if not same:
                svg.text(sx(a) + (-8 if right else 8), y + 4, f'{a:.0f}', cls='t-faint', anchor='end' if right else 'start', size=FS_TICK)
            y += 22
        svg.line(sx(0), y - 4, sx(100), y - 4, 'axis')
        for v in (0, 50, 100):
            svg.text(sx(v), y + 10, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    svg.h = y0 + 8 + 18 + 3 * 22 + 22
    return svg


# ============================================================================ scr-webshop-buy, round 3
def buy_aes(W):
    """Polish of round 2's merge: the key closer to the bars (the gap was 90 px); the guide's label over the first bar
    moved up so it does not touch the column head; group heads 2 px lighter spacing."""
    narrow, A = R2.buy_layout(W)
    svg = Svg(W, 420, LABEL_BUY)
    R2.buy_keys(svg, narrow)
    A = (20, 64, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    bottom, sx = R2.bars_v4(svg, A, narrow)
    x54 = sx(ORACLE['result1_full_match'])
    lab = T(f'first result matches · {ORACLE["result1_full_match"]:.0f}%', f'第 1 条符合 · {ORACLE["result1_full_match"]:.0f}%')
    if narrow:
        svg.line(x54, A[1] - 4, x54, bottom + 2, 'leader', 'stroke-dasharray="2 3"')
        svg.text(x54, bottom + 16, lab, cls='t-muted', anchor='middle', size=FS_TICK)
        svg.h = bottom + 26
    else:
        svg.line(x54, A[1] - 4, x54, bottom - 4, 'leader', 'stroke-dasharray="2 3"')
        svg.text(x54, A[1] - 9, lab, cls='t-muted', anchor='middle', size=FS_TICK)
        svg.h = bottom + 6
    return svg


def buy_inno(W):
    """New idea: every segment carries its value when it is wide enough (other wrong purchases and no purchase too),
    and the right-hand column becomes 'buys' and 'fully matching' as two aligned columns with their own heads, so the
    decomposition success = buys x matches reads as a small table next to the bars."""
    narrow, A = R2.buy_layout(W)
    svg = Svg(W, 420, LABEL_BUY)
    R2.buy_keys(svg, narrow)
    if narrow:
        return buy_aes(W)
    A = (20, 64, W - 20, 0)
    lw, rw = 176, 120
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, 27
    xa, xb = A[2] - 64, A[2]
    svg.text(xa, A[1] - 9, T('buys', '下单'), cls='t-muted', anchor='end', size=FS_TICK)
    svg.text(xb, A[1] - 9, T('matches', '符合'), cls='t-muted', anchor='end', size=FS_TICK)
    y = A[1]

    def row(k, y):
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        svg.text(A[0] + lw - 10, y + bh / 2 + 4, SUCCESS_NAME[k], anchor='end', size=FS_TICK)
        svg.text(xa, y + bh / 2 + 4, f'{BUY[k]["bought"]:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
        svg.text(xb, y + bh / 2 + 4, f'{BUY[k]["precision"]:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
        x = 0.0
        for col, cls, lab in STACK:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{SUCCESS_NAME[k][0]} · {lab[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{y:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            w = sx(x + v) - sx(x)
            if col == 'success':
                svg.text(sx(x + v) - 6, y + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            elif col == 'wrong_product_match_on_page1' and w > 26:
                svg.text((sx(x) + sx(x + v)) / 2, y + bh / 2 + 4, f'{v:.0f}', cls='t-on', anchor='middle', size=FS_TICK)
            elif w > 26:
                svg.text((sx(x) + sx(x + v)) / 2, y + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
            x += v

    row('base', y)
    y += pitch + 8
    for head, ks in R2.GROUPS:
        svg.text(A[0], y + 4, head, cls='t-strong', size=FS_TICK)
        y += 16
        for k in ks:
            row(k, y)
            y += pitch
        y += 6
    bottom = y - 6
    x54 = sx(ORACLE['result1_full_match'])
    svg.line(x54, A[1] - 4, x54, bottom - 4, 'leader', 'stroke-dasharray="2 3"')
    svg.text(x54, A[1] - 9, T(f'first result matches · {ORACLE["result1_full_match"]:.0f}%', f'第 1 条符合 · {ORACLE["result1_full_match"]:.0f}%'),
             cls='t-muted', anchor='middle', size=FS_TICK)
    svg.h = bottom + 6
    return svg


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': buy_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': buy_inno}


# ============================================================================ round 3, the merges
def bars_v5(svg, A, narrow, guide=True):
    """Desktop: the innovative version's table-like right side (two columns, 'buys' and 'matches', with heads) and a
    value on every segment wide enough; phones: round 2's rows (name, then 'buys · matches' on the right). The 54 %
    guide is drawn first, so the bars cover it and it shows in the gaps between them (drawn on top, it ran through the
    60.6 % and 63.9 % labels). Returns (bottom, x of the guide)."""
    lw, rw = (176, 120) if not narrow else (0, 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, (27 if not narrow else 42)
    order = [('base',)] + [ks for _, ks in R2.GROUPS]
    n_rows = 1 + sum(len(ks) for _, ks in R2.GROUPS)
    total = n_rows * pitch + 8 + len(R2.GROUPS) * (16 if not narrow else 18) + (len(R2.GROUPS) - 1) * 6
    x54 = sx(ORACLE['result1_full_match'])
    if guide:
        svg.line(x54, A[1] - 4, x54, A[1] + total - pitch + bh + 4, 'leader', 'stroke-dasharray="2 3"')
    xa, xb = A[2] - 64, A[2]
    if not narrow:
        svg.text(xa, A[1] - 9, T('buys', '下单'), cls='t-muted', anchor='end', size=FS_TICK)
        svg.text(xb, A[1] - 9, T('matches', '符合'), cls='t-muted', anchor='end', size=FS_TICK)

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
            svg.text(xa, y + bh / 2 + 4, f'{BUY[k]["bought"]:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
            svg.text(xb, y + bh / 2 + 4, f'{BUY[k]["precision"]:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
        x = 0.0
        for col, cls, lab in STACK:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{SUCCESS_NAME[k][0]} · {lab[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{y:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            w = sx(x + v) - sx(x)
            if col == 'success':
                svg.text(sx(x + v) - 6, y + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            elif col == 'wrong_product_match_on_page1' and w > 22:
                svg.text((sx(x) + sx(x + v)) / 2, y + bh / 2 + 4, f'{v:.0f}', cls='t-on', anchor='middle', size=FS_TICK)
            elif not narrow and w > 22:
                svg.text((sx(x) + sx(x + v)) / 2, y + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
            x += v

    y = A[1]
    row('base', y)
    y += pitch + 8
    for head, ks in R2.GROUPS:
        svg.text(A[0], y + (4 if not narrow else -2), head, cls='t-strong', size=FS_TICK)
        y += 16 if not narrow else 18
        for k in ks:
            row(k, y)
            y += pitch
        y += 6
    return y - 6, x54


def buy_merged(W):
    """The innovative desktop layout (two right-hand columns, values on every wide segment), the aesthetic spacing, the
    54 % guide under the bars; phones keep round 2's rows."""
    narrow, A = R2.buy_layout(W)
    svg = Svg(W, 420, LABEL_BUY)
    R2.buy_keys(svg, narrow)
    A = (20, 64, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    bottom, x54 = bars_v5(svg, A, narrow)
    lab = T(f'first result matches · {ORACLE["result1_full_match"]:.0f}%', f'第 1 条符合 · {ORACLE["result1_full_match"]:.0f}%')
    if narrow:
        svg.text(x54, bottom + 16, lab, cls='t-muted', anchor='middle', size=FS_TICK)
        svg.h = bottom + 26
    else:
        svg.text(x54, A[1] - 9, lab, cls='t-muted', anchor='middle', size=FS_TICK)
        svg.h = bottom + 6
    return svg


MERGED = {'scr-webshop': curves_aes, 'scr-webshop-buy': buy_merged}
NOTES = {
    'scr-webshop': ('Aesthetic: (b) spread over the height of (a), its scale on an axis level with (a)\'s. Innovative: (a) '
                    'across the full width and (b) as one row under it. Merge = aesthetic: the full-width curve reads well, but '
                    'the figure grows from 356 to 520 px and the (b) row under it is sparse; side by side keeps the two parts '
                    'of the argument next to each other.'),
    'scr-webshop-buy': ('Aesthetic: the key closer to the bars. Innovative: two right-hand columns (buys, matches) with '
                        'heads and a value on every wide segment. Merge: the innovative desktop layout with the aesthetic '
                        'spacing; the 54% guide drawn under the bars (on top it crossed the 60.6% and 63.9% labels).'),
}
