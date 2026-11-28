"""scr-noop, round 2 (2026-11-28). BASE = round 1's merge (e_scr1.MERGED).

AES    = polish of the base.
INNO   = a new idea: the means move out of the plot into a margin column on the curves' own scale.
MERGED = what goes on to round 3; NOTES give the reasons.
"""
from d_kit import FS_LABEL, FS_TICK, Svg, T, dots, frame, hits, panel_title, path_line, ring, scale  # noqa: F401
import figures  # noqa: E402,F401  load figures first (see d1)
import e_scr1 as E1  # noqa: E402
from e_scr1 import DATA, IDX, NAME, ORDER, centred, keys, mean10, raw_noops, two_obj, val  # noqa: E402

BASE = dict(E1.MERGED)
LABEL = 'Observation memory, loop penalty and StepCredit-RL on ALFWorld: validation success, no-op share in training, and two-object tasks at step 100'


def noop_panel(svg, C, narrow, title_y=None):
    """(c), polished: the guide's two-line label always sits left of the guide at the top of the plot, where the
    curves are below 38 % (on desktop it ran right, into the gutter and over the first squares of (d))."""
    sx, sy = scale(0, 100, C[0], C[2]), scale(0, 50, C[3], C[1])
    panel_title(svg, C[0], title_y or C[1] - 30, 'c', T('No-op actions in training', '训练中的空转动作'), T('% of executed actions', '占已执行动作 %'))
    w0 = DATA['windows']['gigpo']['1-10']
    svg.text(C[0], C[1] - 13, T(f'About {w0:.0f}% in the first 10 steps', f'前 10 步约 {w0:.0f}%'), size=FS_TICK)
    frame(svg, C, sx, sy, [0, 50, 100], [0, 10, 20, 30, 40, 50], xtitle=T('Training step', '训练步'))
    fb = DATA['first_below']
    x76 = fb['loop']['1']
    top = C[1] + 6
    svg.line(sx(x76), top - 4, sx(x76), C[3], 'leader', 'stroke-dasharray="2 3"')
    tx = sx(x76) - 6
    svg.text(tx, top + 6, T(f'Loop penalty below 1%: step {x76}', f'循环惩罚低于 1%：第 {x76} 步'), anchor='end', size=FS_TICK)
    svg.text(tx, top + 20, T(f'StepCredit-RL: step {fb["gigpo"]["1"]}', f'StepCredit-RL：第 {fb["gigpo"]["1"]} 步'), cls='t-muted', anchor='end', size=FS_TICK)
    for r in reversed(ORDER):
        avg = centred(raw_noops(r))
        path_line(svg, avg, sx, sy, IDX[r])
        hits(svg, avg[4::5], sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}% (9-step mean)')


def units(svg, D, narrow, title_y=None, top=None):
    """(d) unit chart, polished: the title on (c)'s title line, the first row on (c)'s plot top, the group heads in
    the panel-title ink (they name what the rows count), and the squares sized so a 24-game row ends where the
    panel's text column ends on desktop."""
    panel_title(svg, D[0], title_y or D[1] - 16, 'd', T('Two-object tasks at step 100', '第 100 步的双物体任务'), T('one square per game', '每格一局'))
    sq, gapq = (7.6, 2.6) if not narrow else (6.6, 2.4)
    pitch = sq + gapq
    y = top if top is not None else D[1] + 10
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
            y += pitch + 2
        y += 18


def aes(W):
    """Polish of the round-1 merge: (c)'s label left of its guide everywhere; (c) and (d) titles on one line and their
    content starting at one height; (d)'s group heads in ink."""
    narrow, boxes, H = E1.layout(W, row2_drop=14)
    svg = Svg(W, H, LABEL)
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        E1.val_panel(svg, boxes[k], split, 'ab'[k])
    C, D = boxes[2], boxes[3]
    noop_panel(svg, C, narrow)
    units(svg, D, narrow, title_y=(D[1] - 30) if not narrow else None, top=(C[1] + 2) if not narrow else None)
    return svg


# ============================================================================ innovative: means in a margin column
def val_margin(svg, A, split, letter, narrow, top=80):
    """(a) (b) with the mean of the 10 validations as a dot column right of the plot, on the plot's own y scale, so
    the mean sits next to the curves it summarises; the values are printed beside the dots."""
    sx, sy = scale(0, 100, A[0], A[2]), scale(0, top, A[3], A[1])
    panel_title(svg, A[0], A[1] - 16, letter, T(f'{split.capitalize()} games', f'{split} 游戏'), T('success, %', '成功率，%'))
    frame(svg, A, sx, sy, [0, 50, 100], list(range(0, top + 1, 20)), xtitle=T('Training step', '训练步'))
    for r in reversed(ORDER):
        pts = val(r, split)
        path_line(svg, pts, sx, sy, IDX[r])
        dots(svg, pts, sx, sy, IDX[r], r=2.4, ring=False)
        hits(svg, pts, sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}%')
    mx = A[2] + 16
    svg.line(mx, A[1] + 4, mx, A[3], 'grid')
    svg.text(mx, A[1] - 4, T('Mean', '均值'), cls='t-muted', anchor='middle', size=FS_TICK)
    placed = []
    for r in sorted(ORDER, key=lambda r: -mean10(r, split)):
        m = mean10(r, split)
        svg.mark(f'{NAME[r][0]}: mean of the 10 validations at steps 10–100, {m:.1f}%',
                 f'<circle class="dot s{IDX[r]}" cx="{mx:.1f}" cy="{sy(m):.1f}" r="3.6" stroke-width="1.5"/>')
        ty = sy(m) + 4
        if placed and ty - placed[-1] < 13:
            ty = placed[-1] + 13
        placed.append(ty)
        svg.text(mx + 8, ty, f'{m:.1f}', cls='t-strong' if r == 'mem' else '', size=FS_TICK)


def inno(W):
    """(a) (b): the means of steps 10-100 leave the plot for a margin column on the curves' scale (the top-left key
    sat on the grid and needed a heading to explain three bare numbers); the plots get narrower to make room. (c) (d)
    as in the aesthetic version."""
    narrow, boxes, H = E1.layout(W, row2_drop=14)
    if narrow:
        boxes = [(b[0], b[1], b[2] - 44, b[3]) if i < 2 else b for i, b in enumerate(boxes)]
    else:
        boxes = [(boxes[0][0], boxes[0][1], boxes[0][2] - 26, boxes[0][3]), (boxes[1][0], boxes[1][1], boxes[1][2] - 46, boxes[1][3])] + boxes[2:]
    svg = Svg(W, H, LABEL)
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        val_margin(svg, boxes[k], split, 'ab'[k], narrow)
    C, D = boxes[2], boxes[3]
    noop_panel(svg, C, narrow)
    units(svg, D, narrow, title_y=(D[1] - 30) if not narrow else None, top=(C[1] + 2) if not narrow else None)
    if not narrow:
        svg.text(boxes[1][2] + 16, boxes[1][3] + 32, T('Steps 10–100', '第 10–100 步'), cls='t-muted', anchor='middle', size=FS_TICK)
    return svg


AES = {'scr-noop': aes}
INNO = {'scr-noop': inno}
MERGED = {'scr-noop': aes}
NOTES = {'scr-noop': (
    'Aesthetic: (c)\'s two-line label moves left of the step-76 guide on desktop too (it ran into the gutter and over the '
    'first squares of (d)); (c) and (d) titles on one line and their content starting at one height; (d)\'s group heads '
    'in ink. Innovative: the means of steps 10-100 leave the plot for a margin column of dots on the curves\' own scale. '
    'Merge = aesthetic: the margin dots sit right next to the line ends at step 100 and read as a fourth point of each '
    'curve, the column needs its own heading ("Mean", "Steps 10-100") that does not fit the phone, and the plots get '
    'narrower; the labelled key at the top left, where the curves are low, says what the numbers are in one line.')}
