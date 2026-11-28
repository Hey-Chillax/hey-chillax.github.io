"""scr-noop, round 3 (2026-11-28), the last round. BASE = round 2's merge (e_scr2.MERGED); MERGED is final.

AES    = polish of the base.
INNO   = a new idea: the panels in the order of the section's argument (the no-op problem across the full width
         first, then the outcomes in one row).
MERGED = the final; NOTES give the reasons.
"""
from d_kit import FS_LABEL, FS_TICK, Svg, T, dots, frame, hits, panel_title, path_line, scale  # noqa: F401
import figures  # noqa: E402,F401  load figures first (see d1)
import e_scr1 as E1  # noqa: E402
import e_scr2 as E2  # noqa: E402
from e_scr1 import DATA, IDX, NAME, ORDER, centred, keys, mean10, raw_noops, two_obj, val  # noqa: E402

BASE = dict(E2.MERGED)
LABEL = E2.LABEL


def mean_key(svg, x, y, split):
    """The labelled key of the 10-validation means: as before, plus a tooltip on each row naming the run."""
    svg.text(x, y, T('Mean, steps 10–100', '第 10–100 步均值'), cls='t-muted', size=FS_TICK)
    for j, r in enumerate(ORDER):
        yy = y + 15 + j * 14
        m = mean10(r, split)
        svg.mark(f'{NAME[r][0]}, {split} games: mean of the 10 validations at steps 10–100 is {m:.1f}%',
                 f'<rect class="hit" x="{x - 2:.1f}" y="{yy - 11:.1f}" width="48" height="14"/>')
        svg.line(x, yy - 4, x + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
        svg.text(x + 17, yy, f'{m:.1f}', cls='t-strong' if r == 'mem' else '', size=FS_TICK)


def val_panel(svg, A, split, letter, top=80, xtitle=True):
    sx, sy = scale(0, 100, A[0], A[2]), scale(0, top, A[3], A[1])
    panel_title(svg, A[0], A[1] - 16, letter, T(f'{split.capitalize()} games', f'{split} 游戏'), T('success, %', '成功率，%'))
    frame(svg, A, sx, sy, [0, 50, 100], list(range(0, top + 1, 20)), xtitle=T('Training step', '训练步') if xtitle else None)
    for r in reversed(ORDER):
        pts = val(r, split)
        path_line(svg, pts, sx, sy, IDX[r])
        dots(svg, pts, sx, sy, IDX[r], r=2.4, ring=False)
        hits(svg, pts, sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · {split} · step {x}: {y:.1f}%')
    mean_key(svg, A[0] + 8, A[1] + 12, split)


def units(svg, D, narrow, title_y=None, top=None, sq=None, gapq=None, letter='d', row_step=None):
    """(d) as in round 2 (one square per game, filled when solved); the square size can be set, and the function
    returns the bottom of the last row so the figure can end right under it."""
    panel_title(svg, D[0], title_y or D[1] - 16, letter, T('Two-object tasks at step 100', '第 100 步的双物体任务'), T('one square per game', '每格一局'))
    if sq is None:
        sq, gapq = (7.6, 2.6) if not narrow else (6.6, 2.4)
    pitch = sq + gapq
    y = top if top is not None else D[1] + 10
    bottom = y
    for split in ('seen', 'unseen'):
        n_all = two_obj('mem', split)[1]
        svg.text(D[0], y + 2, T(f'{split.capitalize()} games ({n_all})', f'{split} 游戏（{n_all} 局）'), size=FS_TICK)
        y += 10
        for r in ORDER:
            s, n = two_obj(r, split)
            cells = []
            for i in range(n):
                cls = f's{IDX[r]}' if i < s else 'pn-gray" style="stroke-width:0.8'
                cells.append(f'<rect x="{D[0] + i * pitch:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="1.4" class="{cls}"/>')
            svg.mark(f'{NAME[r][0]}, {split}: {s}/{n}', ''.join(cells))
            svg.text(D[0] + n * pitch + 5, y + sq - 0.5, f'{s}/{n}', cls='t-strong' if r == 'mem' else '', size=FS_TICK)
            bottom = y + sq
            y += row_step or (pitch + 2)
        y += 18
    return bottom


# ============================================================================ aesthetic
def aes(W):
    """Polish of the round-2 merge: the phone figure ends 24 px under the last row of squares (it carried most of an
    empty panel height after them); a tooltip on each row of the mean key names the run and the split, and the
    curves' tooltips name the split. Nothing else moves."""
    narrow, boxes, H = E1.layout(W, row2_drop=14)
    svg = Svg(W, H, LABEL)
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        val_panel(svg, boxes[k], split, 'ab'[k])
    C, D = boxes[2], boxes[3]
    E2.noop_panel(svg, C, narrow)
    bottom = units(svg, D, narrow, title_y=(D[1] - 30) if not narrow else None, top=(C[1] + 2) if not narrow else None)
    if narrow:
        svg.h = bottom + 24
    return svg


# ============================================================================ innovative: the argument's order
def inno(W):
    """The section argues problem first (about 45 % of the actions are no-ops), then what each fix does to them, then
    the outcomes. So (a) is the no-op panel across the full width (the decline gets twice the horizontal room, and the
    guide's label room right of step 76), and (b) seen, (c) unseen and (d) the two-object units share one row under it.
    Phones keep one column in the same order."""
    narrow = W < 500
    if narrow:
        bA = (44, 126, W - 22, 256)
        y = 336
        bB = (44, y, W - 22, y + 140)
        bC = (44, y + 216, W - 22, y + 356)
        bD = (44, y + 432, W - 22, y + 572)
    else:
        bA = (46, 108, W - 30, 228)
        bB = (46, 320, 210, 450)
        bC = (256, 320, 420, 450)
        bD = (462, 320, W - 16, 450)
    svg = Svg(W, 600, 'Observation memory, loop penalty and StepCredit-RL on ALFWorld: no-op share in training, validation '
                      'success, and two-object tasks at step 100')
    keys(svg, 46 if not narrow else 44, 18, narrow)
    sx, sy = scale(0, 100, bA[0], bA[2]), scale(0, 50, bA[3], bA[1])
    panel_title(svg, bA[0], bA[1] - 30, 'a', T('No-op actions in training', '训练中的空转动作'), T('% of executed actions', '占已执行动作 %'))
    w0 = DATA['windows']['gigpo']['1-10']
    svg.text(bA[0], bA[1] - 13, T(f'About {w0:.0f}% in the first 10 steps', f'前 10 步约 {w0:.0f}%'), size=FS_TICK)
    frame(svg, bA, sx, sy, [0, 25, 50, 75, 100], [0, 25, 50], xtitle=T('Training step', '训练步'))
    fb = DATA['first_below']
    x76 = fb['loop']['1']
    top = bA[1] + 6
    svg.line(sx(x76), top - 4, sx(x76), bA[3], 'leader', 'stroke-dasharray="2 3"')
    anchor, tx = ('end', sx(x76) - 6) if narrow else ('start', sx(x76) + 6)
    svg.text(tx, top + 6, T(f'Loop penalty below 1%: step {x76}', f'循环惩罚低于 1%：第 {x76} 步'), anchor=anchor, size=FS_TICK)
    svg.text(tx, top + 20, T(f'StepCredit-RL: step {fb["gigpo"]["1"]}', f'StepCredit-RL：第 {fb["gigpo"]["1"]} 步'), cls='t-muted', anchor=anchor, size=FS_TICK)
    for r in reversed(ORDER):
        avg = centred(raw_noops(r))
        path_line(svg, avg, sx, sy, IDX[r])
        hits(svg, avg[4::5], sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}% (9-step mean)')
    for k, (split, B) in enumerate((('seen', bB), ('unseen', bC))):
        val_panel(svg, B, split, 'bc'[k])
    if narrow:
        bottom = units(svg, bD, narrow)
        svg.h = bottom + 24
    else:
        units(svg, bD, narrow, top=bD[1] + 2, sq=6.6, gapq=2.2)
        svg.h = bD[3] + 44
    return svg


# ============================================================================ the merge (final)
def final(W):
    """The aesthetic version, with the unit chart's rows 13 px apart (squares 8 / 7 px, 2.4 / 2.2 px between them):
    at 12.2 px (desktop) and 11 px (phone) the 11 px fraction labels of neighbouring rows touched (text-box check on
    the round-3 render). A 24-game row still ends inside the panel (desktop 285 of 290 px, phone 256 of 294 px)."""
    narrow, boxes, H = E1.layout(W, row2_drop=14)
    svg = Svg(W, H, LABEL)
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        val_panel(svg, boxes[k], split, 'ab'[k])
    C, D = boxes[2], boxes[3]
    E2.noop_panel(svg, C, narrow)
    sq, gapq = (8, 2.4) if not narrow else (7, 2.2)
    bottom = units(svg, D, narrow, title_y=(D[1] - 30) if not narrow else None, top=(C[1] + 2) if not narrow else None,
                   sq=sq, gapq=gapq, row_step=13)
    if narrow:
        svg.h = bottom + 24
    return svg


AES = {'scr-noop': aes}
INNO = {'scr-noop': inno}
MERGED = {'scr-noop': final}
NOTES = {'scr-noop': (
    'Aesthetic: the phone figure ends 24 px under the last row of squares (it carried most of an empty panel after '
    'them); tooltips on the mean-key rows (run, split, value) and the split in the curves\' tooltips. Innovative: the '
    'panels in the order of the section\'s argument, the no-op panel across the full width on top and seen / unseen / '
    'two-object in one row under it. Final = aesthetic: the wide no-op panel reads well, but the two success panels '
    '(the main result) shrink to 164 px, the two-object panel\'s subtitle no longer fits its column, and the row of three '
    'is denser than every other chart on the page; the 2 x 2 keeps seen and unseen side by side as in the StepCredit-RL '
    '/ GRPO chart above it. The final adds one fix found by the text-box check: the unit chart\'s rows 13 px apart, '
    'so the fraction labels of neighbouring rows no longer touch.')}
