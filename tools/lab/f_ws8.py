"""WebShop figures, round 8 (2026-12-06, second batch). BASE = round 7's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 9; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, SEL, Svg, T, keys, late,  # noqa: F401
                      panel_title, ring, scale, val_panel, window)
from c_kit import key_chips  # noqa: E402
import f_ws2 as R2  # noqa: E402
import f_ws7 as R7  # noqa: E402

BASE = dict(R7.MERGED)


def band_key(svg, A, head, right_align=True):
    """The means of steps 160-200 as a key at the bottom of the grey band, right-aligned to the band's right edge so a
    longer head ('Mean, steps 160-200') can run left over the empty bottom of the plot."""
    sx, sy = scale(0, 200, A[0], A[2]), scale(0, 90, A[3], A[1])
    x_right = sx(200) - 6
    rows = [(r, late(r)) for r in CURVES]
    num_w = max(svg.tw(f'{v:.1f}', FS_TICK) for _, v in rows)
    kx = x_right - 17 - num_w if right_align else sx(160) + 6
    ky = A[3] - 56
    svg.text(x_right if right_align else kx, ky, head, cls='t-muted', anchor='end' if right_align else 'start', size=FS_TICK)
    for j, (r, v) in enumerate(rows):
        yy = ky + 15 + j * 14
        svg.line(kx, yy - 4, kx + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
        svg.text(kx + 17, yy, f'{v:.1f}', cls='t-strong' if r == 'sft_gigpo' else '', size=FS_TICK)


def dumbbells(svg, B, narrow, ring_r=4.8, dot_r=3.4, names=False):
    """(b) as round 7's column version; the hollow ring for steps 1-20 is now larger than the filled dot for steps
    151-200, so where the two coincide (the SFT run) the ring stays visible around the dot. names: the run's name on the
    first row of each group, in the label colour, left of the grid."""
    col_w = 58 if not narrow else 56
    sx = scale(0, 100, B[0], B[2] - (col_w + 14))
    panel_title(svg, B[0], B[1] - 16, 'b', T('Training rollouts', '训练 rollout'), T('% of rollouts', '占 rollout %'))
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
    for gi, (col, mlabel) in enumerate(R7.METRICS):
        svg.text(B[0], y, mlabel, cls='t-strong', size=FS_TICK)
        y += head
        for r in CURVES:
            a, b = window(r, col, 1, 20), window(r, col, 151, 200)
            svg.line(sx(0), y, sx(100), y, 'grid')
            svg.line(sx(a), y, sx(b), y, f'line l{IDX[r]}', 'stroke-width="2.2"')
            svg.mark(f'{NAME[r][0]} · {mlabel[0]}: {a:.0f}% → {b:.0f}%', f'<circle cx="{sx(b):.1f}" cy="{y:.1f}" r="{dot_r}" class="dot s{IDX[r]}"/>')
            svg.add(ring(sx(a), y, ring_r, 1.6, f's{IDX[r]}'))
            svg.text(B[2], y + 4, f'{a:.0f} → {b:.0f}', cls='t-muted', anchor='end', size=FS_TICK)
            y += rh
        y += gap
    yb = B[3] if not narrow else y - gap - rh + 14
    svg.line(sx(0), yb, sx(100), yb, 'axis')
    for v in (0, 50, 100):
        svg.line(sx(v), yb, sx(v), yb + 4, 'axis')
        svg.text(sx(v), yb + 16, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return yb + 16


def curves(W, head=T('Mean, steps 160–200', '第 160–200 步均值'), right_align=True, ring_r=4.8, dot_r=3.4):
    narrow, A, B, H = R7.layout(W, wide_a=True)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    val_panel(svg, A, {'ref': 'below54', 'key': None, 'ref54': R7.REF54_S if narrow else R7.REF54,
                       'ref84': R7.REF84_S if narrow else R7.REF84})
    band_key(svg, A, head if not narrow else T('Mean, 160–200', '均值 160–200'), right_align=right_align)
    bottom = dumbbells(svg, B, narrow, ring_r=ring_r, dot_r=dot_r)
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_aes(W):
    """Polish: the key's head says what the numbers are ('Mean, steps 160-200', as 'Mean, steps 10-100' in Figure 6),
    right-aligned at the band's edge so it runs left over the empty bottom of the plot; in (b) the ring is drawn larger
    than the dot, so the SFT run's two values, which coincide, still show as a ring around a dot."""
    return curves(W)


SHORT = {'sft_gigpo': T('SFT → SC-RL', 'SFT → SC-RL'), 'gigpo': T('StepCredit-RL'), 'grpo': T('GRPO')}


def curves_inno(W):
    """New idea: (b)'s rows named, as Figure 3 names its rows, instead of colour alone: a short name over the first
    group's rows ('SFT → SC-RL', 'StepCredit-RL', 'GRPO') right of the line ends, in the muted ink."""
    narrow, A, B, H = R7.layout(W, wide_a=True)
    svg = curves_aes(W)
    if narrow:
        return svg
    # the rows of the first group: recompute their y as dumbbells() does
    ky = B[1] + 4
    top = ky + 26
    head, gap = 17, 16
    rh = (B[3] - 22 - top - 2 * head - gap) / 6
    sx = scale(0, 100, B[0], B[2] - (58 + 14))
    y = top + head
    for r in CURVES:
        a, b = window(r, 'first_rank1', 1, 20), window(r, 'first_rank1', 151, 200)
        xa = min(sx(a), sx(b)) - 8
        svg.text(xa, y + 4, SHORT[r], cls='t-faint', anchor='end', size=FS_TICK)
        y += rh
    return svg


# ============================================================================ scr-webshop-buy
def bars(W, heads_right=('Bought', 'Of these, correct'), right_gap=96, sep=False):
    """Round 7's bars (no group heads, no guide) with the right-hand columns named in full; sep: a hairline between the
    groups instead of the wider gap."""
    narrow = W < 500
    svg = Svg(W, 420, LABEL_BUY)
    items = [(cls, lab) for _, cls, lab in R7.KEY]
    if narrow:
        key_chips(svg, 20, 18, items[:2], gap=14)
        key_chips(svg, 20, 36, items[2:], gap=14)
    else:
        key_chips(svg, 20, 18, items, gap=14)
    A = (20, 70, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    lw, rw = (196, right_gap + 74) if not narrow else (0, 0)
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, (27 if not narrow else 42)
    rows, y, seps = [('base', A[1])], A[1] + pitch + 4, []
    for _, ks in R2.GROUPS:
        if sep:
            seps.append(y - 6)
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 8
    bottom = y - 8
    c1, c2 = A[2] - right_gap, A[2]
    if not narrow:
        svg.text(c1, A[1] - 9, T(heads_right[0], '下单'), cls='t-muted', anchor='end', size=FS_TICK)
        svg.text(c2, A[1] - 9, T(heads_right[1], '其中买对'), cls='t-muted', anchor='end', size=FS_TICK)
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
            svg.text(c1, yy + bh / 2 + 4, f'{b:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
            svg.text(c2, yy + bh / 2 + 4, f'{m:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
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
    svg.h = (bottom + 10) if narrow else (bottom + 6)
    return svg


def bars_aes(W):
    """Polish: the second column is 'Of these, correct' (round 7's 'Correct' can be read as success); the columns a
    little further apart; the bars 6 px lower so the column heads sit clear of the key."""
    return bars(W)


def bars_inno(W):
    """New idea: a hairline between the three groups (base model | from the base model | with demonstrations) instead
    of a wider gap, as the rules between the row groups of the page's tables."""
    return bars(W, sep=True)


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


MERGED = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_inno}
NOTES = {
    'scr-webshop': ('Aesthetic: the key\'s head names the numbers ("Mean, steps 160–200"), right-aligned at the band\'s edge; '
                    'the ring larger than the dot. Innovative: run names at the rows of (b). Merge = aesthetic: the names '
                    'needed an abbreviation ("SC-RL") the page does not use and sat at a different x in every row. To fix '
                    'in round 9: the ring is drawn after the dot, so where the two coincide (87 → 85) the dot disappears.'),
    'scr-webshop-buy': ('Aesthetic: "Of these, correct" for the second column. Innovative: a hairline between the three groups, '
                        'as the rules between row groups in the page\'s tables. Merge = innovative.'),
}
