"""WebShop figures, round 10 (2026-12-06, third batch: three more rounds before publishing). BASE = round 9's merge.

Round 10 is a consistency pass against the page's other data figures (Figures 3, 4, 6, 9): titles and units, the
scales, how a table-like column states its unit.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 11; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, SEL, Svg, T, keys, late,  # noqa: F401
                      panel_title, ring, scale, val_panel, window)
from c_kit import key_chips  # noqa: E402
import f_ws2 as R2  # noqa: E402
import f_ws7 as R7  # noqa: E402
import f_ws9 as R9  # noqa: E402

BASE = dict(R9.MERGED)
B_TITLE = T('Choosing a product', '挑选商品')
B_UNIT = T('% of rollouts', '占 rollout %')   # '% of training rollouts' ran 11 px past the figure's right edge


def band_key(svg, A, head, ymax=90):
    """The means of steps 160-200 at the bottom of the grey band, right-aligned to its right edge (as round 8)."""
    sx = scale(0, 200, A[0], A[2])
    x_right = sx(200) - 6
    rows = [(r, late(r)) for r in CURVES]
    num_w = max(svg.tw(f'{v:.1f}', FS_TICK) for _, v in rows)
    kx = x_right - 17 - num_w
    ky = A[3] - 56
    svg.text(x_right, ky, head, cls='t-muted', anchor='end', size=FS_TICK)
    for j, (r, v) in enumerate(rows):
        yy = ky + 15 + j * 14
        svg.line(kx, yy - 4, kx + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
        svg.text(kx + 17, yy, f'{v:.1f}', cls='t-strong' if r == 'sft_gigpo' else '', size=FS_TICK)


def dumbbells(svg, B, narrow, title=B_TITLE, unit=B_UNIT, ring_r=4.8, dot_r=3.4):
    """(b) as round 9 (ring under dot, numbers in a column, group heads in the label ink), with its own title and unit."""
    col_w = 58 if not narrow else 56
    sx = scale(0, 100, B[0], B[2] - (col_w + 14))
    panel_title(svg, B[0], B[1] - 16, 'b', title, unit)
    ky = B[1] + 4
    svg.add(ring(B[0] + 4, ky - 4, ring_r - 0.6, 1.6, 's3'))
    svg.text(B[0] + 12, ky, T('Steps 1–20', '第 1–20 步'), cls='t-muted', size=FS_TICK)
    x2 = B[0] + 12 + svg.tw('Steps 1–20', FS_TICK) + 14
    svg.circle(x2 + 4, ky - 4, dot_r + 0.4, 's3')
    svg.text(x2 + 12, ky, T('Steps 151–200', '第 151–200 步'), cls='t-muted', size=FS_TICK)
    top = ky + 26
    if narrow:
        rh, head, gap = 19, 15, 12
    else:
        head, gap = 17, 16
        rh = (B[3] - 22 - top - 2 * head - gap) / 6
    y = top
    for col, mlabel in R7.METRICS:
        svg.text(B[0], y, mlabel, size=FS_TICK)
        y += head
        for r in CURVES:
            a, b = window(r, col, 1, 20), window(r, col, 151, 200)
            svg.line(sx(0), y, sx(100), y, 'grid')
            svg.line(sx(a), y, sx(b), y, f'line l{IDX[r]}', 'stroke-width="2.2"')
            svg.add(ring(sx(a), y, ring_r, 1.6, f's{IDX[r]}'))
            svg.mark(f'{NAME[r][0]} · {mlabel[0]}: {a:.0f}% → {b:.0f}%', f'<circle cx="{sx(b):.1f}" cy="{y:.1f}" r="{dot_r}" class="dot s{IDX[r]}"/>')
            svg.text(B[2], y + 4, f'{a:.0f} → {b:.0f}', cls='t-muted', anchor='end', size=FS_TICK)
            y += rh
        y += gap
    yb = B[3] if not narrow else y - gap - rh + 14
    svg.line(sx(0), yb, sx(100), yb, 'axis')
    for v in (0, 50, 100):
        svg.line(sx(v), yb, sx(v), yb + 4, 'axis')
        svg.text(sx(v), yb + 16, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return yb + 16


def curves(W, ymax=90, yticks=(0, 20, 40, 60, 80), title=B_TITLE, unit=B_UNIT):
    narrow, A, B, H = R7.layout(W, wide_a=True)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None, 'ref54': R7.REF54_S if narrow else R7.REF54, 'ref84': R7.REF84_S if narrow else R7.REF84,
         'dots': 0, 'ymax': ymax, 'yticks': list(yticks)}
    val_panel(svg, A, o)
    band_key(svg, A, T('Mean, steps 160–200', '第 160–200 步均值') if not narrow else T('Mean, 160–200', '均值 160–200'), ymax=ymax)
    bottom = dumbbells(svg, B, narrow, title=title, unit=unit)
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_aes(W):
    """Polish: (b)'s title names what it measures ('Choosing a product') instead of repeating 'rollouts' in title and
    unit; the caption says the rollouts are training rollouts."""
    return curves(W)


def curves_inno(W):
    """New idea: (a) on Figure 4's scale (0-100, ticks every 25), so the page's success curves share one scale."""
    return curves(W, ymax=100, yticks=(0, 25, 50, 75, 100))


# ============================================================================ scr-webshop-buy
def bars(W, pct_in_head=True, axis=False, right_gap=78):
    """Round 9's bars (hairlines between the groups, no heads, no guide). pct_in_head: the two columns' unit in their heads
    ('Bought, %') and bare numbers below, as the 'Gain' column of Figure 3; axis: a faint 0 / 50 / 100 % scale under the
    bars with light vertical grid lines."""
    narrow = W < 500
    svg = Svg(W, 440, LABEL_BUY)
    items = [(cls, lab) for _, cls, lab in R7.KEY]
    if narrow:
        key_chips(svg, 20, 18, items[:2], gap=14)
        key_chips(svg, 20, 36, items[2:], gap=14)
    else:
        key_chips(svg, 20, 18, items, gap=14)
    A = (20, 70, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    lw, rw = (196, right_gap + 70) if not narrow else (0, 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, (27 if not narrow else 42)
    rows, y, seps = [('base', A[1])], A[1] + pitch + 4, []
    for _, ks in R2.GROUPS:
        seps.append(y - 6)
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 8
    bottom = y - 8
    if axis:
        for v in (25, 50, 75):
            svg.line(sx(v), A[1] - 4, sx(v), rows[-1][1] + bh + 4, 'grid')
    c1, c2 = A[2] - right_gap, A[2]
    if not narrow:
        h1, h2 = (T('Bought, %', '下单 %'), T('Correct buys, %', '其中买对 %')) if pct_in_head else (T('Bought', '下单'), T('Correct buys', '其中买对'))
        svg.text(c1, A[1] - 9, h1, cls='t-muted', anchor='end', size=FS_TICK)
        svg.text(c2, A[1] - 9, h2, cls='t-muted', anchor='end', size=FS_TICK)
    for sy_ in seps:
        svg.line(A[0], sy_, A[2], sy_, 'grid')
    for k, yy in rows:
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        b, m = BUY[k]['bought'], BUY[k]['precision']
        if narrow:
            svg.text(A[0], yy - 5, R7.ROW_S[k], size=FS_TICK)
            svg.text(A[2], yy - 5, T(f'bought {b:.0f}%, {m:.0f}% correct', f'下单 {b:.0f}%，其中买对 {m:.0f}%'), cls='t-muted', anchor='end', size=FS_TICK)
        else:
            svg.text(A[0] + lw - 10, yy + bh / 2 + 4, R7.ROW[k], anchor='end', size=FS_TICK)
            fmt = (lambda v: f'{v:.0f}') if pct_in_head else (lambda v: f'{v:.0f}%')
            svg.text(c1, yy + bh / 2 + 4, fmt(b), cls='t-muted', anchor='end', size=FS_TICK)
            svg.text(c2, yy + bh / 2 + 4, fmt(m), cls='t-muted', anchor='end', size=FS_TICK)
        x = 0.0
        for col, cls, lab in R7.KEY:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{R7.ROW[k][0]} · {lab[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{yy:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            w = sx(x + v) - sx(x)
            if col == 'success':
                svg.text(sx(x + v) - 6, yy + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            elif col == 'wrong_product_match_on_page1' and w > 22:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-on', anchor='middle', size=FS_TICK)
            elif col == 'no_purchase' and w > 22 and not narrow:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
            x += v
    if axis:
        ya = rows[-1][1] + bh + 10
        svg.line(sx(0), ya, sx(100), ya, 'axis')
        for v in (0, 50, 100):
            svg.line(sx(v), ya, sx(v), ya + 4, 'axis')
            svg.text(sx(v), ya + 16, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
        bottom = ya + 16
    svg.h = (bottom + 10) if narrow else (bottom + 6)
    return svg


def bars_aes(W):
    """Polish: the columns state their unit once, in the head ('Bought, %', 'Correct buys, %'), with bare numbers below,
    as Figure 3's 'Gain' column; the columns 8 px closer to the bars."""
    return bars(W)


def bars_inno(W):
    """New idea: a scale under the bars (0 / 50 / 100 %) with faint grid lines at 25, 50 and 75 %, as Figure 3's axis, so
    the segments can be read without their labels."""
    return bars(W, axis=True)


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


def bars_merged(W):
    """The innovative version (scale and faint grid) with the column heads 14 px further apart: 'Bought, %' and
    'Correct buys, %' nearly touched."""
    return bars(W, axis=True, right_gap=92)


MERGED = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_merged}
NOTES = {
    'scr-webshop': ('Aesthetic: (b) titled by what it measures, "Choosing a product". Innovative: (a) on Figure 4\'s 0-100 scale. '
                    'Merge = aesthetic: on 0-100 the three curves use half the plot height and the 54.8 / 50.9 pair, the point of '
                    'the comparison, gets harder to separate; the page\'s figures do not share one scale anyway (Figure 6 uses 0-80).'),
    'scr-webshop-buy': ('Aesthetic: the unit once in each column head, bare numbers below. Innovative: a 0 / 50 / 100 % scale and '
                        'faint grid lines, as Figure 3. Merge: the innovative version with the two heads 14 px further apart.'),
}
