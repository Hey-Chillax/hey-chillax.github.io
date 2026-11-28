"""scr-noop, round 1 (2026-11-28): the StepCredit-RL page's new figure on the two fixes for no-op actions.

Three runs on ALFWorld, each 100 RL steps from the base model and one change apart (tools/data/alfworld_noop.json):
  StepCredit-RL        the page's run from the base model (first 100 of its 200 steps)
  Loop penalty         0.05 per no-op action in the step-level advantage (credit-assignment side)
  Observation memory   the last 10 observations in the prompt (context side, algorithm unchanged)
What the figure has to carry (all measured, report section 9): about 45 % of the executed actions are no-ops early on;
the loop penalty takes the no-op share below 1 % at step 76 (StepCredit-RL at step 159); observation memory has the
highest validation curve (mean of the 10 validations at steps 10-100: 41.4 / 33.1, loop penalty 37.6 / 28.7,
StepCredit-RL 27.9 / 20.6); two-object tasks at step 100: 16/24 and 13/17 against 8/24 and 6/17. Step 100 itself is not
a significant difference for either fix, so nothing in the figure singles out the step-100 values as the result.

Colours: observation memory blue (s1), loop penalty orange (s2), StepCredit-RL grey (s3, as the one-update baseline
in scr-updates). Blue and orange pass the dataviz check in both themes; blue against purple does not (the PPT test).

BASE   = the first drawing (initial).
AES    = polish only.
INNO   = a new idea (restructuring allowed).
MERGED = what goes on to round 2; NOTES give the reasons.
"""
import json
import pathlib

from d_kit import (FS_LABEL, FS_TICK, Svg, T, dots, frame, hits, key_lines, label_stack, moving_avg, panel_title,
                   path_line, per_lang, pick, polyline, ring, scale, signed, span, text_w, vbar)
import figures  # noqa: E402,F401  load figures first (see d1)

DATA = json.loads((pathlib.Path(__file__).resolve().parent.parent / 'data' / 'alfworld_noop.json').read_text())
ORDER = ('mem', 'loop', 'gigpo')                      # legend and drawing order: blue, orange, grey
IDX = {'mem': 1, 'loop': 2, 'gigpo': 3}
NAME = {'mem': T('Observation memory', '观察记忆'), 'loop': T('Loop penalty', '循环惩罚'), 'gigpo': T('StepCredit-RL')}
SHORT = {'mem': T('Memory', '记忆'), 'loop': T('Loop penalty', '循环惩罚'), 'gigpo': T('StepCredit-RL')}
TWO = 'pick_two_obj_and_place'


def val(run, split):
    d = DATA['val'][run]
    return list(zip(d['step'], d[split]))


def mean10(run, split):
    d = DATA['val'][run]
    v = [x for s, x in zip(d['step'], d[split + '_solved']) if 10 <= s <= 100]
    return 100 * sum(v) / (len(v) * DATA['items'][split])


def noops(run, k=5, upto=100):
    d = DATA['train'][run]
    pts = [(s, v) for s, v in zip(d['step'], d['noop_share']) if s <= upto]
    return pts, moving_avg(pts, k)


def two_obj(run, split):
    return DATA['family_step100'][run][split][TWO]


# ============================================================================ the first drawing
def initial(W):
    """2 x 2 on desktop, one column on phones. (a)(b) validation success on seen / unseen games, steps 0-100, with the
    mean of the 10 validations in a small key at the top left of each panel (the curves are low there); (c) no-op share
    of the executed actions in training, 5-step moving average, with the step the loop penalty first goes below 1 %;
    (d) two-object tasks solved at step 100."""
    narrow = W < 500
    if narrow:
        H = 900
        boxes = [(44, 76, W - 56, 216), (44, 292, W - 56, 432), (44, 508, W - 56, 648), (44, 724, W - 20, 852)]
    else:
        H = 500
        boxes = [(46, 72, W / 2 - 52, 212), (W / 2 + 52, 72, W - 50, 212), (46, 300, W / 2 - 52, 440), (W / 2 + 52, 300, W - 50, 440)]
    svg = Svg(W, H, 'Observation memory, loop penalty and StepCredit-RL on ALFWorld: validation success, no-op share in '
                    'training, and two-object tasks at step 100')
    key_lines(svg, boxes[0][0], 18, [(IDX[r], NAME[r]) for r in ORDER])

    # (a) (b) validation success
    for k, split in enumerate(('seen', 'unseen')):
        A = boxes[k]
        sx, sy = scale(0, 100, A[0], A[2]), scale(0, 80, A[3], A[1])
        panel_title(svg, A[0], A[1] - 16, 'ab'[k], T(f'{split.capitalize()} games', f'{split} 游戏'), T('success, %', '成功率，%'))
        frame(svg, A, sx, sy, [0, 50, 100], [0, 20, 40, 60, 80], xtitle=T('Training step', '训练步') if narrow or k else None)
        for r in reversed(ORDER):
            pts = val(r, split)
            path_line(svg, pts, sx, sy, IDX[r])
            dots(svg, pts, sx, sy, IDX[r], r=2.4, ring=False)
            hits(svg, pts, sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}%')
        label_stack(svg, A[2] + 7, [(sy(val(r, split)[-1][1]), f'{val(r, split)[-1][1]:.1f}', 't-strong' if r == 'mem' else '') for r in ORDER], min_gap=13)
        # mean of the 10 validations, top left
        kx, ky = A[0] + 8, A[1] + 12
        svg.text(kx, ky, T('Mean, steps 10–100', '第 10–100 步均值'), cls='t-muted', size=FS_TICK)
        for j, r in enumerate(ORDER):
            yy = ky + 15 + j * 14
            svg.line(kx, yy - 4, kx + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
            svg.text(kx + 17, yy, f'{mean10(r, split):.1f}', cls='t-strong' if r == 'mem' else '', size=FS_TICK)

    # (c) no-op share in training
    C = boxes[2]
    sx, sy = scale(0, 100, C[0], C[2]), scale(0, 50, C[3], C[1])
    panel_title(svg, C[0], C[1] - 16, 'c', T('No-op actions in training', '训练中的空转动作'), T('% of executed actions', '占已执行动作 %'))
    frame(svg, C, sx, sy, [0, 50, 100], [0, 10, 20, 30, 40, 50], str, lambda v: f'{v}%' if v else '0', xtitle=T('Training step', '训练步'))
    for r in reversed(ORDER):
        raw, avg = noops(r)
        path_line(svg, avg, sx, sy, IDX[r])
        hits(svg, avg[4::5], sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}% (5-step mean)')
    fb = DATA['first_below']
    x76 = fb['loop']['1']
    y76 = dict(noops('loop')[1])[x76]
    svg.circle(sx(x76), sy(y76), 3.2, 'dot s2', 'stroke-width="1.5"')
    svg.text(sx(x76), sy(y76) - 12, T(f'Below 1% at step {x76}', f'第 {x76} 步低于 1%'), cls='t-strong', anchor='middle', size=FS_TICK)
    svg.text(C[2], C[1] + 2, T(f'StepCredit-RL: step {fb["gigpo"]["1"]}', f'StepCredit-RL：第 {fb["gigpo"]["1"]} 步'), cls='t-muted', anchor='end', size=FS_TICK)
    w0 = DATA['windows']['gigpo']['1-10']
    svg.text(sx(0) + 6, sy(w0) - 8, T(f'{w0:.0f}% in the first 10 steps', f'前 10 步 {w0:.0f}%'), cls='t-muted', size=FS_TICK)

    # (d) two-object tasks at step 100
    D = boxes[3]
    panel_title(svg, D[0], D[1] - 16, 'd', T('Two-object tasks at step 100', '第 100 步的双物体任务'), T('solved', '解出'))
    sy = scale(0, 100, D[3], D[1])
    frame(svg, D, lambda v: v, sy, [], [0, 50, 100], str, lambda v: f'{v}%' if v else '0')
    gw = (D[2] - D[0]) / 2
    bw = 18 if not narrow else 16
    for g, split in enumerate(('seen', 'unseen')):
        cx = D[0] + gw * (g + 0.5)
        for j, r in enumerate(ORDER):
            s, n = two_obj(r, split)
            x = cx + (j - 1) * (bw + 6) - bw / 2
            v = 100 * s / n
            svg.mark(f'{NAME[r][0]}, {split}: {s}/{n}', f'<path class="bar s{IDX[r]}" d="{vbar(x, sy(0), sy(v), bw, 3)}"/>')
            svg.text(x + bw / 2, sy(v) - 6, f'{s}/{n}', cls='t-strong' if r == 'mem' else '', anchor='middle', size=FS_TICK)
        svg.text(cx, D[3] + 16, T(f'{split.capitalize()} games', f'{split} 游戏'), cls='t-muted', anchor='middle', size=FS_TICK)
    return svg


# ============================================================================ shared panel helpers (rounds 1-3)
def centred(pts, half=4):
    """Centred moving average (window 2*half+1, shorter at the ends): no lag, so a step on the axis lines up."""
    out = []
    for i in range(len(pts)):
        win = [y for (_, y) in pts[max(0, i - half):i + half + 1]]
        out.append((pts[i][0], sum(win) / len(win)))
    return out


def raw_noops(run, upto=100):
    d = DATA['train'][run]
    return [(s, v) for s, v in zip(d['step'], d['noop_share']) if s <= upto]


def keys(svg, x, y, narrow, gap=18, rows=None):
    """The key row: one row on desktop, two on phones (the three full names do not fit 360 px)."""
    if not narrow:
        key_lines(svg, x, y, [(IDX[r], NAME[r]) for r in ORDER], gap=gap)
        return
    rows = rows or [('mem', 'loop'), ('gigpo',)]
    for j, row in enumerate(rows):
        key_lines(svg, x, y + j * 18, [(IDX[r], NAME[r]) for r in row], gap=gap)


def mean_key(svg, x, y, split, head=T('Mean, steps 10–100', '第 10–100 步均值'), pitch=14):
    svg.text(x, y, head, cls='t-muted', size=FS_TICK)
    for j, r in enumerate(ORDER):
        yy = y + 15 + j * pitch
        svg.line(x, yy - 4, x + 12, yy - 4, f'line l{IDX[r]}', 'stroke-width="2"')
        svg.text(x + 17, yy, f'{mean10(r, split):.1f}', cls='t-strong' if r == 'mem' else '', size=FS_TICK)


def val_panel(svg, A, split, letter, xtitle=True, ends=False, top=80, key_at=None, ring_end=False):
    sx, sy = scale(0, 100, A[0], A[2]), scale(0, top, A[3], A[1])
    panel_title(svg, A[0], A[1] - 16, letter, T(f'{split.capitalize()} games', f'{split} 游戏'), T('success, %', '成功率，%'))
    frame(svg, A, sx, sy, [0, 50, 100], list(range(0, top + 1, 20)), xtitle=T('Training step', '训练步') if xtitle else None)
    for r in reversed(ORDER):
        pts = val(r, split)
        path_line(svg, pts, sx, sy, IDX[r])
        dots(svg, pts, sx, sy, IDX[r], r=2.4, ring=False)
        hits(svg, pts, sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}%')
    if ends:
        label_stack(svg, A[2] + 7, [(sy(val(r, split)[-1][1]), f'{val(r, split)[-1][1]:.1f}', '') for r in ORDER], min_gap=13)
    kx, ky = key_at or (A[0] + 8, A[1] + 12)
    mean_key(svg, kx, ky, split)
    return sx, sy


def noop_lines(svg, C, narrow, reading=True, guide=True, half=4, compact=False):
    """(c) as lines: the per-step no-op share, centred moving average. The loop penalty's first step below 1 % is a
    vertical guide at that step, labelled at the top; StepCredit-RL's (past the 100 steps drawn) is the second line.
    compact=True (round-1 merge): two label lines instead of three, right of the guide on desktop (it runs into the
    gutter between the panels) and left of it at the top of the plot on phones, where the curves are below ~36 %."""
    sx, sy = scale(0, 100, C[0], C[2]), scale(0, 50, C[3], C[1])
    yt = C[1] - (30 if reading else 16)
    panel_title(svg, C[0], yt, 'c', T('No-op actions in training', '训练中的空转动作'), T('% of executed actions', '占已执行动作 %'))
    if reading:
        w0 = DATA['windows']['gigpo']['1-10']
        svg.text(C[0], C[1] - 13, T(f'About {w0:.0f}% in the first 10 steps', f'前 10 步约 {w0:.0f}%'), size=FS_TICK)
    frame(svg, C, sx, sy, [0, 50, 100], [0, 10, 20, 30, 40, 50], xtitle=T('Training step', '训练步'))
    fb = DATA['first_below']
    if guide and compact:
        x76 = fb['loop']['1']
        top = C[1] + (6 if narrow else 22)
        svg.line(sx(x76), top - 4, sx(x76), C[3], 'leader', 'stroke-dasharray="2 3"')
        anchor = 'end' if narrow else 'start'
        tx = sx(x76) + (-6 if narrow else 6)
        svg.text(tx, top + 6, T(f'Loop penalty below 1%: step {x76}', f'循环惩罚低于 1%：第 {x76} 步'), anchor=anchor, size=FS_TICK)
        svg.text(tx, top + 20, T(f'StepCredit-RL: step {fb["gigpo"]["1"]}', f'StepCredit-RL：第 {fb["gigpo"]["1"]} 步'), cls='t-muted', anchor=anchor, size=FS_TICK)
    elif guide:
        x76 = fb['loop']['1']
        svg.line(sx(x76), C[1] + 30, sx(x76), C[3], 'leader', 'stroke-dasharray="2 3"')
        anchor = 'end' if narrow else 'start'
        tx = sx(x76) + (-6 if narrow else 6)
        svg.text(tx, C[1] + 34, T(f'Step {x76}: loop penalty', f'第 {x76} 步：循环惩罚'), anchor=anchor, size=FS_TICK)
        svg.text(tx, C[1] + 48, T('first below 1%', '首次低于 1%'), anchor=anchor, size=FS_TICK)
        svg.text(tx, C[1] + 62, T(f'StepCredit-RL: step {fb["gigpo"]["1"]}', f'StepCredit-RL：第 {fb["gigpo"]["1"]} 步'), cls='t-muted', anchor=anchor, size=FS_TICK)
    for r in reversed(ORDER):
        avg = centred(raw_noops(r), half)
        path_line(svg, avg, sx, sy, IDX[r])
        hits(svg, avg[4::5], sx, sy, lambda x, y, r=r: f'{NAME[r][0]} · step {x}: {y:.1f}% (9-step mean)')
    return sx, sy


def two_bars(svg, D, narrow, sub=T('% solved', '解出 %')):
    panel_title(svg, D[0], D[1] - 16, 'd', T('Two-object tasks at step 100', '第 100 步的双物体任务'), sub)
    sy = scale(0, 100, D[3], D[1])
    frame(svg, D, lambda v: v, sy, [], [0, 50, 100])
    gw = (D[2] - D[0]) / 2
    bw, gap = (16, 9) if narrow else (18, 7)
    for g, split in enumerate(('seen', 'unseen')):
        cx = D[0] + gw * (g + 0.5)
        for j, r in enumerate(ORDER):
            s, n = two_obj(r, split)
            x = cx + (j - 1) * (bw + gap) - bw / 2
            v = 100 * s / n
            svg.mark(f'{NAME[r][0]}, {split}: {s}/{n}', f'<path class="bar s{IDX[r]}" d="{vbar(x, sy(0), sy(v), bw, 3)}"/>')
            svg.text(x + bw / 2, sy(v) - 6, f'{s}/{n}', cls='t-strong' if r == 'mem' else '', anchor='middle', size=FS_TICK)
        svg.text(cx, D[3] + 16, T(f'{split.capitalize()} games', f'{split} 游戏'), cls='t-muted', anchor='middle', size=FS_TICK)


def layout(W, row2_drop=0, phone_gap=0):
    """Panel boxes: 2 x 2 on desktop, one column on phones; the second row moves down by row2_drop (a reading line)."""
    narrow = W < 500
    if narrow:
        y0 = 96
        hs = 140
        step = 216 + phone_gap
        boxes = [(44, y0 + i * step + (row2_drop if i >= 2 else 0), W - 22, y0 + i * step + hs + (row2_drop if i >= 2 else 0)) for i in range(4)]
        H = boxes[-1][3] + 44
    else:
        boxes = [(46, 72, W / 2 - 40, 212), (W / 2 + 40, 72, W - 30, 212),
                 (46, 306 + row2_drop, W / 2 - 40, 446 + row2_drop), (W / 2 + 40, 306 + row2_drop, W - 30, 446 + row2_drop)]
        H = boxes[-1][3] + 44
    return narrow, boxes, H


# ============================================================================ round 1, aesthetic
def aes(W):
    """Polish of the first drawing, same four panels. The key row wraps to two rows on phones (the third name was cut
    off). (a) (b) lose the step-100 end values: step 100 is not a significant difference for either fix, and printing
    it (loop penalty highest) pulled the eye away from the means, which carry the comparison; the x title now sits under
    every line panel. (c) is a centred 9-step mean (the trailing 5-step mean lagged and stayed jagged), with ticks in
    plain numbers like (a) (b) (the unit is in the subtitle); the 45 % moves into a reading line under the title, out of
    the lines; the loop penalty's first step below 1 % is a dotted guide at step 76, labelled above the curves, with
    StepCredit-RL's step 159 under it (the first drawing put a dot on the smoothed line, which is not below 1 % there).
    (d) the bars a little further apart so the phone labels (6/17 6/17) do not touch; the subtitle says '% solved'."""
    narrow, boxes, H = layout(W, row2_drop=14)
    svg = Svg(W, H, 'Observation memory, loop penalty and StepCredit-RL on ALFWorld: validation success, no-op share in '
                    'training, and two-object tasks at step 100')
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        val_panel(svg, boxes[k], split, 'ab'[k])
    noop_lines(svg, boxes[2], narrow)
    two_bars(svg, boxes[3], narrow)
    return svg


# ============================================================================ round 1, innovative
def milestones(svg, C, narrow):
    """(c) as milestones: for each no-op level (20 %, 10 %, 5 %, 1 % of the executed actions), the first training step
    at or below it, one dot per run on a shared step axis to 160 — StepCredit-RL ran 200 steps, the two fixes 100, so
    the steps past 100 are shaded and observation memory's 1 % row ends in an open marker at 100 ('not by step 100')."""
    fb = DATA['first_below']
    levels = ['20', '10', '5', '1']
    lab_w = 34
    x0 = C[0] + lab_w
    sx = scale(0, 160, x0, C[2])
    panel_title(svg, C[0], C[1] - 30, 'c', T('No-op actions fall below …', '空转动作降到……以下'), T('first training step', '首次的训练步'))
    w0 = DATA['windows']['gigpo']['1-10']
    svg.text(C[0], C[1] - 13, T(f'From about {w0:.0f}% of the executed actions in the first 10 steps', f'前 10 步约占已执行动作的 {w0:.0f}%'), size=FS_TICK)
    svg.rect(sx(100), C[1], sx(160) - sx(100), C[3] - C[1], 'band')
    svg.text((sx(100) + sx(160)) / 2, C[1] + 12, T('StepCredit-RL only', '仅 StepCredit-RL'), cls='t-faint', anchor='middle', size=FS_TICK)
    pitch = (C[3] - C[1] - 20) / len(levels)
    frame(svg, (x0, C[1], C[2], C[3]), sx, None, [0, 50, 100, 150], [], grid='x', xtitle=T('Training step', '训练步'))
    for i, lv in enumerate(levels):
        y = C[1] + 22 + i * pitch + pitch / 2
        svg.text(x0 - 8, y + 4, f'{lv}%', cls='t-strong' if lv == '1' else '', anchor='end', size=FS_LABEL)
        svg.line(x0, y, C[2], y, 'grid')
        for r in ORDER:
            s = fb[r][lv]
            if s is None:
                svg.mark(f'{NAME[r][0]}: not below {lv}% by step 100', ring(sx(100), y, 3.6, 1.8, f's{IDX[r]}'))
                svg.text(sx(100) - 8, y + 4, T('not by 100', '100 步内未到'), cls='t-muted', anchor='end', size=FS_TICK)
            else:
                svg.mark(f'{NAME[r][0]}: first below {lv}% at step {s}', f'<circle class="dot s{IDX[r]}" cx="{sx(s):.1f}" cy="{y:.1f}" r="4.2" stroke-width="1.5"/>')
        if lv == '1':
            for r in ('loop', 'gigpo'):
                s = fb[r][lv]
                svg.text(sx(s), y + 17, str(s), cls='t-strong' if r == 'loop' else 't-muted', anchor='middle', size=FS_TICK)


def two_units(svg, D, narrow):
    """(d) as a unit chart: one square per game, filled when solved — 24 seen and 17 unseen two-object games, a row
    per run, so 16 of 24 against 8 of 24 reads as twice the filled squares."""
    panel_title(svg, D[0], D[1] - 16, 'd', T('Two-object tasks at step 100', '第 100 步的双物体任务'), T('one square per game', '每格一局'))
    sq = 7.4 if not narrow else 6.6
    pitch = sq + 2.4
    lab_w = 0
    y = D[1] + 10
    for split in ('seen', 'unseen'):
        n_all = two_obj('mem', split)[1]
        svg.text(D[0], y + 2, T(f'{split.capitalize()} games ({n_all})', f'{split} 游戏（{n_all} 局）'), cls='t-muted', size=FS_TICK)
        y += 10
        for r in ORDER:
            s, n = two_obj(r, split)
            cells = []
            for i in range(n):
                cls = f's{IDX[r]}' if i < s else 'pn-gray" style="stroke-width:0.8'
                cells.append(f'<rect x="{D[0] + lab_w + i * pitch:.1f}" y="{y:.1f}" width="{sq}" height="{sq}" rx="1.4" class="{cls}"/>')
            svg.mark(f'{NAME[r][0]}, {split}: {s}/{n}', ''.join(cells))
            svg.text(D[0] + lab_w + n * pitch + 6, y + sq - 0.5, f'{s}/{n}', cls='t-strong' if r == 'mem' else '', size=FS_TICK)
            y += pitch + 2
        y += 16


def inno(W):
    """New idea for (c) and (d); (a) (b) as in the aesthetic version. (c) becomes the milestones the text quotes —
    the first step each run's no-op share falls to 20 %, 10 %, 5 % and 1 % — so StepCredit-RL's step 159 sits on the
    same axis instead of in a note. (d) becomes a unit chart, one square per game."""
    narrow, boxes, H = layout(W, row2_drop=14)
    svg = Svg(W, H, 'Observation memory, loop penalty and StepCredit-RL on ALFWorld: validation success, the first step the '
                    'no-op share falls below each level, and two-object tasks at step 100')
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        val_panel(svg, boxes[k], split, 'ab'[k])
    milestones(svg, boxes[2], narrow)
    two_units(svg, boxes[3], narrow)
    return svg


# ============================================================================ round 1, merge
def merged(W):
    """(a) (b) and (c) from the aesthetic version, (c)'s label cut to two lines; (d) the innovative unit chart."""
    narrow, boxes, H = layout(W, row2_drop=14)
    svg = Svg(W, H, 'Observation memory, loop penalty and StepCredit-RL on ALFWorld: validation success, no-op share in '
                    'training, and two-object tasks at step 100')
    keys(svg, boxes[0][0], 18, narrow)
    for k, split in enumerate(('seen', 'unseen')):
        val_panel(svg, boxes[k], split, 'ab'[k])
    noop_lines(svg, boxes[2], narrow, compact=True)
    two_units(svg, boxes[3], narrow)
    return svg


BASE = {'scr-noop': initial}
AES = {'scr-noop': aes}
INNO = {'scr-noop': inno}
MERGED = {'scr-noop': merged}
NOTES = {'scr-noop': (
    'Base: the first drawing (2 x 2; phone one column). Aesthetic: the phone key wraps to two rows (StepCredit-RL was cut '
    'off); no step-100 end values in (a) (b) (step 100 is not a significant difference, and the printed values put the '
    'loop penalty on top while the means carry the comparison); x title under every line panel; (c) a centred 9-step '
    'mean, plain tick numbers, the 45 % as a reading under the title, the first step below 1 % as a dotted guide at step '
    '76 (the base put a dot on the smoothed line, which is not below 1 % there). Innovative: (c) as milestones (first '
    'step below 20 / 10 / 5 / 1 %, axis to 160 so StepCredit-RL\'s 159 fits) and (d) as a unit chart, one square per '
    'game. Merge: the milestone panel reads slower than the falling curves and its labels collide ("not by 100" over the '
    '76 dot), so (c) stays the line panel, its label cut to two lines; the unit chart is kept: 16 of 24 squares against '
    '8 of 24 shows "twice" without an axis, and the small totals (24, 17) are visible.')}
