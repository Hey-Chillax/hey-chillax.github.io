"""WebShop figures, round 11 (2026-12-06, third batch): phones and the dark theme. BASE = round 10's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 12; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, SEL, Svg, T, keys, late, panel_title,  # noqa: F401
                      ring, scale, val_panel, window)
from c_kit import key_chips  # noqa: E402
import f_ws2 as R2  # noqa: E402
import f_ws7 as R7  # noqa: E402
import f_ws10 as R10  # noqa: E402

BASE = dict(R10.MERGED)


def layout(W, phone_plot_h=200):
    narrow = W < 500
    if narrow:
        a_top = 112
        A = (44, a_top, W - 46, a_top + phone_plot_h)
        b_top = A[3] + 92
        return narrow, A, (44, b_top, W - 22, b_top + 186), b_top + 206
    return narrow, (46, 78, 420, 308), (500, 78, W - 22, 308), 356


def curves(W, phone_plot_h=200, phone_key_rows=(('sft_gigpo',), ('gigpo', 'grpo'))):
    narrow, A, B, H = layout(W, phone_plot_h)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow, rows=list(phone_key_rows))
    o = {'ref': 'below54', 'key': None, 'ref54': R7.REF54_S if narrow else R7.REF54, 'ref84': R7.REF84_S if narrow else R7.REF84,
         'dots': 0}
    val_panel(svg, A, o)
    R10.band_key(svg, A, T('Mean, steps 160–200', '第 160–200 步均值') if not narrow else T('Mean, 160–200', '均值 160–200'))
    bottom = R10.dumbbells(svg, B, narrow)
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_aes(W):
    """Polish: on phones the key lists the runs in the order of (b)'s rows and of the desktop key, the SFT run first
    (it was StepCredit-RL, GRPO, then the SFT run on a second row)."""
    return curves(W)


def curves_inno(W):
    """New idea for phones: (a) 40 px taller, so the StepCredit-RL and GRPO curves, 4 points apart late in training,
    separate on a 375-px screen."""
    return curves(W, phone_plot_h=240)


# ============================================================================ scr-webshop-buy
def bars(W, phone_compact=False):
    """Round 10's merge; phone_compact: on phones the two numbers in one column at the right of the name line with a
    head over the first row ('Bought · correct, %'), as the desktop's columns."""
    narrow = W < 500
    if not narrow or not phone_compact:
        return R10.bars(W, axis=True, right_gap=92)
    svg = Svg(W, 440, LABEL_BUY)
    items = [(cls, lab) for _, cls, lab in R7.KEY]
    key_chips(svg, 20, 18, items[:2], gap=14)
    key_chips(svg, 20, 36, items[2:], gap=14)
    A = (20, 92, W - 20, 0)
    sx = scale(0, 100, A[0], A[2])
    bh, pitch = 16, 42
    rows, y, seps = [('base', A[1])], A[1] + pitch + 4, []
    for _, ks in R2.GROUPS:
        seps.append(y - 24)
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 8
    for v in (25, 50, 75):
        svg.line(sx(v), A[1] - 4, sx(v), rows[-1][1] + bh + 4, 'grid')
    svg.text(A[2], A[1] - 26, T('Bought · correct, %', '下单 · 其中买对 %'), cls='t-muted', anchor='end', size=FS_TICK)
    for sy_ in seps:
        svg.line(A[0], sy_, A[2], sy_, 'grid')
    for k, yy in rows:
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        b, m = BUY[k]['bought'], BUY[k]['precision']
        svg.text(A[0], yy - 5, R7.ROW_S[k], size=FS_TICK)
        svg.text(A[2], yy - 5, f'{b:.0f} · {m:.0f}', cls='t-muted', anchor='end', size=FS_TICK)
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
            x += v
    ya = rows[-1][1] + bh + 10
    svg.line(sx(0), ya, sx(100), ya, 'axis')
    for v in (0, 50, 100):
        svg.line(sx(v), ya, sx(v), ya + 4, 'axis')
        svg.text(sx(v), ya + 16, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    svg.h = ya + 26
    return svg


def bars_aes(W):
    """Polish: checked in both themes and at 375 px; nothing moves."""
    return bars(W)


def bars_inno(W):
    """New idea for phones: the two numbers as one compact column ('96 · 57') under a single head, as the desktop's two
    columns, instead of 'bought 96%, 57% correct' on every row."""
    return bars(W, phone_compact=True)


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


MERGED = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}
NOTES = {
    'scr-webshop': ('Aesthetic: the phone key in the desktop\'s order (SFT run first, as in (b)). Innovative: also (a) 40 px taller '
                    'on phones, where StepCredit-RL and GRPO, about 4 points apart late in training, ran together. Merge = innovative; '
                    'the desktop is unchanged.'),
    'scr-webshop-buy': ('Aesthetic: unchanged after the checks. Innovative: on phones the two numbers as one column ("96 · 57") under '
                        'one head, as the desktop\'s two columns, instead of a sentence on every row. Merge = innovative.'),
}
