"""WebShop figures, round 9 (2026-12-06, second batch, its last round; MERGED is final, see f_ws_final.py).
BASE = round 8's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = the final; NOTES give the reasons.
"""
from f_ws_kit import (CURVES, FS_TICK, IDX, LABEL_CURVES, NAME, Svg, T, keys, panel_title, ring, scale, val_panel,  # noqa: F401
                      window)
import f_ws7 as R7  # noqa: E402
import f_ws8 as R8  # noqa: E402

BASE = dict(R8.MERGED)


def dumbbells(svg, B, narrow, ring_r=4.8, dot_r=3.4, head_cls='t-strong'):
    """(b) as round 8, with the ring drawn before the dot (a coinciding pair now shows as a dot inside its ring), and
    the group heads' ink as an option."""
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
    for col, mlabel in R7.METRICS:
        svg.text(B[0], y, mlabel, cls=head_cls, size=FS_TICK)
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


def curves(W, ref_strength=None, head_cls='t-strong', markers=2.4):
    narrow, A, B, H = R7.layout(W, wide_a=True)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None, 'ref54': R7.REF54_S if narrow else R7.REF54, 'ref84': R7.REF84_S if narrow else R7.REF84,
         'dots': markers}
    val_panel(svg, A, o)
    R8.band_key(svg, A, T('Mean, steps 160–200', '第 160–200 步均值') if not narrow else T('Mean, 160–200', '均值 160–200'))
    bottom = dumbbells(svg, B, narrow, head_cls=head_cls)
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_aes(W):
    """Polish: the ring drawn under the dot (the SFT run's 87 → 85 and 27 → 27 show both marks again); (b)'s two group
    heads in the regular label ink, one step quieter than the panel titles above them."""
    return curves(W, head_cls='')


def curves_inno(W):
    """New idea: no markers on the curves (Figure 4 draws its validation curves as plain lines); the validations stay
    readable from the polyline's corners and the data table."""
    return curves(W, head_cls='', markers=0)


def bars_aes(W):
    """Polish: nothing moves; checked: key wording, both column heads, the hairlines in the dark theme, phone rows."""
    return R8.bars_inno(W)


def bars_inno(W):
    """New idea: the second column's head shorter ('Correct buys'), so the two columns sit closer to the bars."""
    return R8.bars(W, heads_right=('Bought', 'Correct buys'), right_gap=86, sep=True)


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


MERGED = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}
NOTES = {
    'scr-webshop': ('Aesthetic: the ring under the dot, so 87 → 85 and 27 → 27 show both marks; group heads in the label ink. '
                    'Innovative: also no markers on the curves, as Figure 4. Final = innovative: with three overlapping '
                    'curves the 63 markers were most of the ink in (a); the validations stay in the data table.'),
    'scr-webshop-buy': ('Aesthetic: unchanged after the checks. Innovative: "Correct buys" for the second column, so the columns '
                        'move 10 px closer and the bars widen enough to label the SFT run\'s 7% again. Final = innovative.'),
}
