"""WebShop figures, round 4 (2026-12-06). BASE = round 3's merge.

AES    = polish of the base.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 5; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, DUMB_METRICS, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, SEL, STACK,  # noqa: F401
                      SUCCESS_NAME, Svg, T, arrow, keys, late, panel_title, ring, scale, val_panel, val_pts, window)
import f_ws2 as R2  # noqa: E402
import f_ws3 as R3  # noqa: E402

BASE = dict(R3.MERGED)
REF54 = T('Result 1 fully matches', '第 1 条完全符合')
REF84 = T('Some result on page 1 fully matches', '第一页有完全符合的')
REF54_S = T('Result 1 matches', '第 1 条符合')
REF84_S = T('Some result on page 1 matches', '第一页有符合的')


def refs(narrow):
    return {'ref54': REF54_S if narrow else REF54, 'ref84': REF84_S if narrow else REF84}


def curves_aes(W):
    """Polish: the two reference lines named in the same pattern ('Result 1 fully matches · 54%', 'Some result on page 1
    fully matches · 84%'); (b)'s first group head reads 'Opens result 1 first' (the same name as the line in (a))."""
    narrow, A, B, H = R2.curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
        B = (494, 78, W - 22, 308)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    o = {'ref': 'below54', 'key': None, **refs(narrow)}
    val_panel(svg, A, o)
    R2.late_right(svg, A, narrow, head=not narrow)
    import f_ws_kit as K
    saved = K.DUMB_METRICS
    K.DUMB_METRICS = (('first_rank1', T('Opens result 1 first', '先打开第 1 条')), saved[1])
    R3.DUMB_METRICS = K.DUMB_METRICS
    try:
        bottom = R3.dumbbell_fill(svg, B, narrow)
    finally:
        K.DUMB_METRICS = saved
        R3.DUMB_METRICS = saved
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_inno(W):
    """New idea: (a) shows where the gain comes from. At step 0 a vertical arrow from the base model (22.8 %) to the
    checkpoint after expert SFT (60.6 %) is labelled 'Expert SFT +37.8'; the RL steps after it add the rest (to 63.9 %
    at steps 160-200). The base model point is drawn as a grey dot at step 0."""
    svg = curves_aes(W)
    narrow, A, _, _ = R2.curves_layout(W)
    if not narrow:
        A = (46, 78, 384, 308)
    sx, sy = R3.scale(0, 200, A[0], A[2]), R3.scale(0, 90, A[3], A[1])
    base = val_pts('gigpo')[0][1]
    sft = val_pts('sft_gigpo')[0][1]
    x = sx(0) + (14 if not narrow else 10)
    arrow(svg, x, sy(base) - 5, x, sy(sft) + 7)
    svg.circle(sx(0), sy(base), 3.4, 's3')
    lab = T(f'Expert SFT +{sft - base:.1f}', f'专家 SFT +{sft - base:.1f}')
    svg.text(x + 6, (sy(base) + sy(sft)) / 2 + 4, lab, cls='t-strong', size=FS_TICK)
    return svg


def buy_aes(W):
    """Polish: the partial-credit row reads '+ partial-credit reward'; the red segment's key reads 'Wrong product, though
    a full match was on page 1'."""
    import f_ws_kit as K
    saved_name, saved_stack = dict(K.SUCCESS_NAME), K.STACK
    K.SUCCESS_NAME['gigpo_score'] = T('+ partial-credit reward', '+ 按完成度给分')
    K.STACK = (saved_stack[0], (saved_stack[1][0], saved_stack[1][1], T('Wrong product, though a full match was on page 1', '买错商品，但第一页有完全符合的')),
               saved_stack[2], saved_stack[3])
    R2.STACK = R3.STACK = K.STACK
    R2.SUCCESS_NAME = R3.SUCCESS_NAME = K.SUCCESS_NAME
    try:
        return R3.buy_merged(W)
    finally:
        K.SUCCESS_NAME.clear()
        K.SUCCESS_NAME.update(saved_name)
        K.STACK = R2.STACK = R3.STACK = saved_stack


def buy_inno(W):
    """New idea: the runs of the curve figure keep their colours here. A short line in each run's colour (as in the
    curve figure's key) stands before GRPO, StepCredit-RL and expert SFT -> StepCredit-RL; the base model and the SFT
    checkpoint get grey and a hollow teal ring, as the start points they are."""
    svg = buy_aes(W)
    narrow, A = R2.buy_layout(W)
    A = (20, 64, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    lw = 176
    marks = {'base': 's3', 'grpo': 'l2', 'gigpo': 'l1', 'gigpo_score': 'l1', 'sft': 'ring6', 'sft_gigpo': 'l6'}
    pitch, bh = (27, 16) if not narrow else (42, 16)
    y = A[1]
    rows = [('base', y)]
    y += pitch + 8
    for _, ks in R2.GROUPS:
        y += 16 if not narrow else 18
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 6
    import f_ws_kit as K
    for k, yy in rows:
        name = K.SUCCESS_NAME[k][0] if k != 'gigpo_score' else '+ partial-credit reward'
        if narrow:
            x0, cy = A[0] + svg.tw(name, FS_TICK) + 8, yy - 9
        else:
            x0, cy = A[0] + lw - 10 - svg.tw(name, FS_TICK) - 22, yy + bh / 2
        m = marks[k]
        if m == 's3':
            svg.circle(x0 + 7, cy, 3.6, 's3')
        elif m == 'ring6':
            svg.add(ring(x0 + 7, cy, 3.6, 1.8, 's6'))
        else:
            dash = ' stroke-dasharray="3 2"' if k == 'gigpo_score' else ''
            svg.add(f'<line x1="{x0:.1f}" y1="{cy:.1f}" x2="{x0 + 14:.1f}" y2="{cy:.1f}" class="line {m}" stroke-width="2.4"{dash}/>')
    return svg


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': buy_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': buy_inno}


# ============================================================================ round 4, the merges
def buy_merged(W):
    """The innovative version (each run's mark from the curve figure before its name) with the aesthetic wording, and
    the guide named as in the curve figure: 'Result 1 fully matches · 54%' (desktop) / 'Result 1 matches · 54%' (phone)."""
    import f_ws_kit as K
    narrow = W < 500
    lab = REF54_S if narrow else REF54
    v = ORACLE['result1_full_match']
    old = T(f'first result matches · {v:.0f}%', f'第 1 条符合 · {v:.0f}%')
    new = T(f'{lab[0]} · {v:.0f}%', f'{lab[1]} · {v:.0f}%')
    svg = buy_inno(W)
    # the guide label is the only text drawn with the old wording; swap it in place
    from figlib import esc
    for i, part in enumerate(svg.parts):
        if esc(old[0]) in part:
            svg.parts[i] = part.replace(esc(old[0]), esc(new[0])).replace(esc(old[1]), esc(new[1]))
    return svg


MERGED = {'scr-webshop': curves_aes, 'scr-webshop-buy': buy_merged}
NOTES = {
    'scr-webshop': ('Aesthetic: the two reference lines named in one pattern (Result 1 fully matches · 54%, Some result on '
                    'page 1 fully matches · 84%) and (b)\'s head "Opens result 1 first". Innovative: an arrow at step 0 from '
                    'the base model to the SFT checkpoint, "Expert SFT +37.8". Merge = aesthetic: the arrow and its label sit '
                    'on the 54% label and the first curve points (desktop and phone); the same fact goes into the caption.'),
    'scr-webshop-buy': ('Aesthetic: "+ partial-credit reward"; the red key "Wrong product, though a full match was on page 1". '
                        'Innovative: each run\'s mark from the curve figure before its name. Merge: both, and the guide named as '
                        'the line in the curve figure.'),
}
