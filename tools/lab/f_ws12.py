"""WebShop figures, round 12 (2026-12-06, third batch, its last round; MERGED is final, see f_ws_final.py).
BASE = round 11's merge.

AES    = the final check (wording, sizes, both themes, 375 px); nothing needed moving.
INNO   = a new idea each, both tested against the page's other figures.
MERGED = the final; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, SEL, Svg, T, keys, scale, val_panel,  # noqa: F401
                      val_pts)
import f_ws7 as R7  # noqa: E402
import f_ws10 as R10  # noqa: E402
import f_ws11 as R11  # noqa: E402

BASE = dict(R11.MERGED)


def curves_aes(W):
    """Final check: nothing moves."""
    return R11.curves_inno(W)


def curves_inno(W):
    """New idea: Figure 4's wash between the StepCredit-RL and GRPO curves (light blue where StepCredit-RL leads), drawn
    under the lines."""
    narrow, A, B, H = R11.layout(W, 240)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow, rows=[('sft_gigpo',), ('gigpo', 'grpo')])
    sx, sy = scale(0, 200, A[0], A[2]), scale(0, 90, A[3], A[1])
    g, r = val_pts('gigpo'), val_pts('grpo')
    # the wash: one polygon per stretch where StepCredit-RL is ahead
    seg = []
    for (s, a), (_, b) in zip(g, r):
        if a > b:
            seg.append((s, a, b))
        else:
            if len(seg) > 1:
                pts = [(sx(s_), sy(a_)) for s_, a_, _ in seg] + [(sx(s_), sy(b_)) for s_, _, b_ in reversed(seg)]
                svg.add('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z" class="wash"/>')
            seg = []
    if len(seg) > 1:
        pts = [(sx(s_), sy(a_)) for s_, a_, _ in seg] + [(sx(s_), sy(b_)) for s_, _, b_ in reversed(seg)]
        svg.add('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + ' Z" class="wash"/>')
    o = {'ref': 'below54', 'key': None, 'ref54': R7.REF54_S if narrow else R7.REF54, 'ref84': R7.REF84_S if narrow else R7.REF84, 'dots': 0}
    val_panel(svg, A, o)
    R10.band_key(svg, A, T('Mean, steps 160–200', '第 160–200 步均值') if not narrow else T('Mean, 160–200', '均值 160–200'))
    bottom = R10.dumbbells(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


def bars_aes(W):
    """Final check: nothing moves."""
    return R11.bars_inno(W)


def bars_inno(W):
    """New idea: every segment wide enough carries its value, 'other wrong purchase' included, so the four parts of a bar
    can be read off without the axis."""
    svg = R11.bars_inno(W)
    narrow = W < 500
    if narrow:
        return svg
    # add the 'other wrong purchase' values on desktop, where the bars are wide enough
    A = (20, 70, W - 20, 0)
    lw, rw = 196, 92 + 70
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, 27
    import f_ws2 as R2
    rows, y = [('base', A[1])], A[1] + pitch + 4
    for _, ks in R2.GROUPS:
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 8
    for k, yy in rows:
        d = SEL[k]
        x0 = d['success'] + d['wrong_product_match_on_page1']
        v = d['right_product_wrong_options'] + d['no_match_on_page1']
        if sx(x0 + v) - sx(x0) > 22:
            svg.text((sx(x0) + sx(x0 + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
    return svg


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


MERGED = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
NOTES = {
    'scr-webshop': ('Aesthetic: the final check, nothing moved. Innovative: Figure 4\'s wash between StepCredit-RL and GRPO. '
                    'Final = aesthetic: the two curves cross five times, so the wash breaks into small patches that read as '
                    'noise, and this figure is about the SFT run against both.'),
    'scr-webshop-buy': ('Aesthetic: the final check, nothing moved. Innovative: a value on every wide segment, "other wrong '
                        'purchase" included. Final = aesthetic: the text quotes none of those values, and with the scale under '
                        'the bars they are readable without labels.'),
}
