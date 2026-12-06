"""WebShop figures, round 7 (2026-12-06, second batch: the user asked for three more rounds with less "AI feel").
BASE = round 6's merge (the published draft).

What reads as "AI feel" in round 6, and what this batch does about it (the yardstick is the page's other data figures,
Figures 3, 4 and 6: a key, plain panel titles with a grey unit, labels only where the text needs a number):
  - annotations the reader does not need to read the chart: the +9.1 bracket, the sentence "Step 0: 60.6 after SFT,
    22.8 from the base model", the "unchanged" double ring, the run marks before the row names, the formula
    "success = buys x matches";
  - cute or wordy titles and labels: "How rollouts pick", "Some result on page 1 fully matches";
  - more emphasis than the other figures (bold numbers in several places, numbers on every segment).
The data, colours and sizes stay; what goes out of the figures goes into the captions.

AES    = the same layout with the extras removed and the wording made plain.
INNO   = the page's house style taken further: the late means as a key at the bottom of the grey band (as "Last 5" in
         Figure 4), the dumbbells' numbers in one column at the right (as "7/24 -> 23/24" in Figure 3), no group heads
         in the bar chart.
MERGED = what goes on to round 8; NOTES give the reasons.
"""
from f_ws_kit import (BUY, CURVES, FS_TICK, IDX, LABEL_BUY, LABEL_CURVES, NAME, ORACLE, SEL, Svg, T, keys, late,  # noqa: F401
                      panel_title, ring, scale, val_panel, window)
from c_kit import key_chips, label_stack  # noqa: E402
import f_ws2 as R2  # noqa: E402
import f_ws6 as R6  # noqa: E402

BASE = dict(R6.MERGED)

# plain wording, used by every version of this batch
REF54 = T('Top result fully matches', '第 1 条完全符合')
REF84 = T('Page 1 has a full match', '第一页有完全符合的')
REF54_S = T('Top result matches', '第 1 条符合')
REF84_S = T('Page 1 has a match', '第一页有符合的')
METRICS = (('first_rank1', T('Opens the top result first', '先打开第 1 条结果')),
           ('used_back', T('Goes back to the search results', '退回搜索结果')))
ROW = {'base': T('Base model', '基座模型'), 'grpo': T('GRPO'), 'gigpo': T('StepCredit-RL'),
       'gigpo_score': T('StepCredit-RL, partial credit', 'StepCredit-RL，按完成度给分'),
       'sft': T('Expert SFT', '专家 SFT'), 'sft_gigpo': T('Expert SFT → StepCredit-RL', '专家 SFT → StepCredit-RL')}
ROW_S = dict(ROW, gigpo_score=T('+ partial credit', '+ 按完成度给分'))
KEY = (('success', 'box-fill', T('Success', '成功')),
       ('wrong_product_match_on_page1', 's-red', T('Wrong product, full match on page 1', '买错，第一页有完全符合的')),
       ('other_failed', 'pn-red', T('Other wrong purchase', '其他买错')),
       ('no_purchase', 'pn-gray', T('No purchase', '没下单')))


# ============================================================================ scr-webshop
def layout(W, wide_a=False):
    narrow = W < 500
    if narrow:
        return narrow, (44, 112, W - 46, 312), (44, 404, W - 22, 590), 610
    a_right = 420 if wide_a else 384
    return narrow, (46, 78, a_right, 308), (494 if not wide_a else 500, 78, W - 22, 308), 356


def dumbbells(svg, B, narrow, values='ends'):
    """(b) Training rollouts: each run's share of rollouts in steps 1-20 (hollow) and 151-200 (filled), two groups.
    values: 'ends' (the later value next to its dot) or 'column' ('20 → 76' in a column at the right)."""
    col_w = 0 if values == 'ends' else (58 if not narrow else 56)
    sx = scale(0, 100, B[0], B[2] - (30 if values == 'ends' else col_w + 14))
    panel_title(svg, B[0], B[1] - 16, 'b', T('Training rollouts', '训练 rollout'), T('% of rollouts', '占 rollout %'))
    ky = B[1] + 4
    svg.add(ring(B[0] + 4, ky - 4, 3.4, 1.6, 's3'))
    svg.text(B[0] + 12, ky, T('Steps 1–20', '第 1–20 步'), cls='t-muted', size=FS_TICK)
    x2 = B[0] + 12 + svg.tw('Steps 1–20', FS_TICK) + 14
    svg.circle(x2 + 4, ky - 4, 4, 's3')
    svg.text(x2 + 12, ky, T('Steps 151–200', '第 151–200 步'), cls='t-muted', size=FS_TICK)
    top = ky + 26
    if narrow:
        rh, head, gap = 19, 15, 12
    else:
        head, gap = 17, 16
        rh = (B[3] - 22 - top - 2 * head - gap) / 6
    y = top
    for col, mlabel in METRICS:
        svg.text(B[0], y, mlabel, cls='t-strong', size=FS_TICK)
        if values == 'column' and col == METRICS[0][0]:
            pass
        y += head
        for r in CURVES:
            a, b = window(r, col, 1, 20), window(r, col, 151, 200)
            svg.line(sx(0), y, sx(100), y, 'grid')
            svg.line(sx(a), y, sx(b), y, f'line l{IDX[r]}', 'stroke-width="2.2"')
            svg.add(ring(sx(a), y, 3.6, 1.8, f's{IDX[r]}'))
            svg.mark(f'{NAME[r][0]} · {mlabel[0]}: {a:.0f}% → {b:.0f}%', f'<circle cx="{sx(b):.1f}" cy="{y:.1f}" r="4.2" class="dot s{IDX[r]}"/>')
            if values == 'ends':
                right = b >= a
                svg.text(sx(b) + (8 if right else -8), y + 4, f'{b:.0f}%', anchor='start' if right else 'end', size=FS_TICK)
            else:
                svg.text(B[2], y + 4, f'{a:.0f} → {b:.0f}', cls='t-muted', anchor='end', size=FS_TICK)
            y += rh
        y += gap
    yb = B[3] if not narrow else y - gap - rh + 14
    svg.line(sx(0), yb, sx(100), yb, 'axis')
    for v in (0, 50, 100):
        svg.line(sx(v), yb, sx(v), yb + 4, 'axis')
        svg.text(sx(v), yb + 16, f'{v}%', cls='t-faint', anchor='middle', size=FS_TICK)
    return yb + 16


def late_values(svg, A, head=True):
    """The means of steps 160-200 right of the plot (no bracket); only the head says what they are."""
    sy = scale(0, 90, A[3], A[1])
    if head:
        svg.text(A[2] + 6, sy(late('sft_gigpo')) - 16, T('Steps 160–200', '第 160–200 步'), cls='t-faint', size=FS_TICK)
    label_stack(svg, A[2] + 6, [(sy(late(r)), f'{late(r):.1f}', '') for r in CURVES], min_gap=13, size=FS_TICK)


def curves_aes(W):
    """Round 6's layout with the extras out: no +9.1 bracket, no step-0 sentence, plain names for the two lines and for
    (b), the same weight for all three late means, no ring for 'unchanged'."""
    narrow, A, B, H = layout(W)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    val_panel(svg, A, {'ref': 'below54', 'key': None, 'ref54': REF54_S if narrow else REF54, 'ref84': REF84_S if narrow else REF84})
    late_values(svg, A, head=not narrow)
    bottom = dumbbells(svg, B, narrow, values='ends')
    if narrow:
        svg.h = bottom + 18
    return svg


def curves_inno(W):
    """The house style of Figure 4: the late means as a key inside the bottom of the grey band ('Steps 160-200', a
    swatch and the mean for each run), so the plot runs to the right edge of its panel; (b)'s numbers in one column."""
    narrow, A, B, H = layout(W, wide_a=True)
    svg = Svg(W, H, LABEL_CURVES)
    keys(svg, A[0], 18, narrow)
    val_panel(svg, A, {'ref': 'below54', 'key': 'band', 'ref54': REF54_S if narrow else REF54, 'ref84': REF84_S if narrow else REF84})
    bottom = dumbbells(svg, B, narrow, values='column')
    if narrow:
        svg.h = bottom + 18
    return svg


# ============================================================================ scr-webshop-buy
def bars(W, heads=True, guide=True, right='columns', seg='used'):
    """Every setting as one 100 % bar of its validation episodes. heads: group heads ('From the base model', 'With
    demonstrations'); guide: the dotted 54 % line; right: 'columns' (Bought / Correct) or None; seg: which segments carry
    their value ('used' = success, wrong product and no purchase, the numbers the text quotes)."""
    narrow = W < 500
    svg = Svg(W, 420, LABEL_BUY)
    items = [(cls, lab) for _, cls, lab in KEY]
    if narrow:
        key_chips(svg, 20, 18, items[:2], gap=14)
        key_chips(svg, 20, 36, items[2:], gap=14)
    else:
        key_chips(svg, 20, 18, items, gap=14)
    A = (20, 64, W - 20, 0) if not narrow else (20, 76, W - 20, 0)
    lw, rw = (196, 112) if not narrow else (0, 0)
    if right is None and not narrow:
        rw = 0
    sx = scale(0, 100, A[0] + lw, A[2] - rw)
    bh, pitch = 16, (27 if not narrow else 42)
    rows, y, hd = [('base', A[1])], A[1] + pitch + (8 if heads else 4), []
    for head, ks in R2.GROUPS:
        if heads:
            hd.append((head, y))
            y += 16 if not narrow else 18
        for k in ks:
            rows.append((k, y))
            y += pitch
        y += 6 if heads else 8
    bottom = y - (6 if heads else 8)
    if guide:
        x54 = sx(ORACLE['result1_full_match'])
        svg.line(x54, A[1] - 4, x54, rows[-1][1] + bh + 4, 'leader', 'stroke-dasharray="2 3"')
        lab = REF54_S if narrow else REF54
        v54 = ORACLE['result1_full_match']
        if narrow:
            svg.text(x54, bottom + 16, T(f'{lab[0]} · {v54:.0f}%', f'{lab[1]} · {v54:.0f}%'), cls='t-muted', anchor='middle', size=FS_TICK)
        else:
            svg.text(x54, A[1] - 9, T(f'{lab[0]} · {v54:.0f}%', f'{lab[1]} · {v54:.0f}%'), cls='t-muted', anchor='middle', size=FS_TICK)
    if right == 'columns' and not narrow:
        svg.text(A[2] - 58, A[1] - 9, T('Bought', '下单'), cls='t-muted', anchor='end', size=FS_TICK)
        svg.text(A[2], A[1] - 9, T('Correct', '买对'), cls='t-muted', anchor='end', size=FS_TICK)
    for head, hy in hd:
        svg.text(A[0], hy + (4 if not narrow else -2), head, cls='t-muted', size=FS_TICK)
    for k, yy in rows:
        d = SEL[k]
        parts = {'success': d['success'], 'wrong_product_match_on_page1': d['wrong_product_match_on_page1'],
                 'other_failed': d['right_product_wrong_options'] + d['no_match_on_page1'], 'no_purchase': d['no_purchase']}
        b, m = BUY[k]['bought'], BUY[k]['precision']
        if narrow:
            svg.text(A[0], yy - 5, ROW_S[k], size=FS_TICK)
            if right == 'columns':
                svg.text(A[2], yy - 5, T(f'bought {b:.0f}% · correct {m:.0f}%', f'下单 {b:.0f}% · 买对 {m:.0f}%'), cls='t-muted', anchor='end', size=FS_TICK)
        else:
            svg.text(A[0] + lw - 10, yy + bh / 2 + 4, ROW[k], anchor='end', size=FS_TICK)
            if right == 'columns':
                svg.text(A[2] - 58, yy + bh / 2 + 4, f'{b:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
                svg.text(A[2], yy + bh / 2 + 4, f'{m:.0f}%', cls='t-muted', anchor='end', size=FS_TICK)
        x = 0.0
        for col, cls, lab in KEY:
            v = parts[col]
            if v <= 0:
                continue
            svg.mark(f'{ROW[k][0]} · {lab[0]}: {v:.1f}%',
                     f'<rect x="{sx(x) + 0.6:.1f}" y="{yy:.1f}" width="{max(sx(x + v) - sx(x) - 1.2, 0.5):.1f}" height="{bh}" rx="2" class="{cls}"/>')
            w = sx(x + v) - sx(x)
            if col == 'success':
                svg.text(sx(x + v) - 6, yy + bh / 2 + 4, f'{v:.1f}%', cls='t-on', anchor='end', size=FS_TICK)
            elif seg in ('used', 'all') and col == 'wrong_product_match_on_page1' and w > 22:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-on', anchor='middle', size=FS_TICK)
            elif seg in ('used', 'all') and col == 'no_purchase' and w > 22 and not narrow:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
            elif seg == 'all' and w > 22 and not narrow:
                svg.text((sx(x) + sx(x + v)) / 2, yy + bh / 2 + 4, f'{v:.0f}', cls='t-muted', anchor='middle', size=FS_TICK)
            x += v
    svg.h = (bottom + (26 if guide else 10)) if narrow else (bottom + 6)
    return svg


def bars_aes(W):
    """Round 6's bars without the run marks and the formula: two plain columns 'Bought' and 'Correct', the key in short
    words, group heads in the muted ink, values only on the segments the text quotes."""
    return bars(W, heads=True, guide=True, right='columns', seg='used')


def bars_inno(W):
    """No group heads (a wider gap between the groups does their work) and no 54 % guide (Figure 7 carries the line)."""
    return bars(W, heads=False, guide=False, right='columns', seg='used')


AES = {'scr-webshop': curves_aes, 'scr-webshop-buy': bars_aes}
INNO = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}


MERGED = {'scr-webshop': curves_inno, 'scr-webshop-buy': bars_inno}
NOTES = {
    'scr-webshop': ('Aesthetic: the extras out (bracket, step-0 sentence, double ring) and plain names; but where the SFT run '
                    'barely moves, its filled dot now hides its hollow one (85% and 27% look like single dots). Innovative: '
                    'the late means as a key at the bottom of the grey band, as "Last 5" in Figure 4, the plot one step '
                    'wider, and (b)\'s numbers in one column ("87 → 85"), which also gives the two values the dots hide. '
                    'Merge = innovative.'),
    'scr-webshop-buy': ('Aesthetic: no run marks or formula, two plain columns, short key. Innovative: also no group heads and '
                        'no 54% guide; the gap between the groups does the heads\' work and Figure 7 carries the 54% line. '
                        'Merge = innovative; "Correct" alone can be read as success, which round 8 takes up.'),
}
