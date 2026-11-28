"""Chart cycle 3 for the Scaffold-OPD page (2026-11-28), round 2. BASE = round 1's merges (e_opd1.MERGED).

AES    = polish of the base (see each function's docstring).
INNO   = a new idea per chart.
MERGED = what goes on to round 3; NOTES give the reasons.
"""
import math

from d_kit import (FS_TICK, OPD, Svg, T, bracket, frame, hbar, hits, label_stack, panel_title, path_line, scale, soft_box,
                   span, text_w)
import e_opd1 as E1
from e_opd1 import K, LK, N_PROB, PK, PLANE_NAMES, PLANE_STEPS, curve, key_row, r1f, solved, two_part

BASE = dict(E1.MERGED)


# ============================================================================ opd-passk
def arrow_to(svg, p0, p1, bend, idx, dash='', head=7, width=2, stop=6.5):
    """e_opd1.arc_arrow, but the arrow stops `stop` px short of p1 (the point's dot and the label beside it stay
    clear), with the head on the arc's tangent there."""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    cx, cy = mx + bend * dy / L, my - bend * dx / L

    def at(t):
        return ((1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1)
    t = 1.0
    for _ in range(400):                      # walk back along the arc until the point is `stop` px from p1
        px, py = at(t)
        if math.hypot(x1 - px, y1 - py) >= stop:
            break
        t -= 0.0025
    ex, ey = at(t)
    tx, ty = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx), 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
    tl = math.hypot(tx, ty) or 1
    ux, uy = tx / tl, ty / tl
    # the stroke: the sub-curve from 0 to t (de Casteljau: its control point is p0 + t (c - p0)), stopped inside the head
    c2x, c2y = x0 + (cx - x0) * t, y0 + (cy - y0) * t
    sx_, sy_ = ex - ux * head * 0.75, ey - uy * head * 0.75
    svg.path(f'M{x0:.1f},{y0:.1f} Q{c2x:.1f},{c2y:.1f} {sx_:.1f},{sy_:.1f}', f'line l{idx}',
             (f'stroke-dasharray="{dash}" ' if dash else '') + f'stroke-width="{width}"')
    ang = math.atan2(uy, ux)
    pa = (ex - head * math.cos(ang - 0.42), ey - head * math.sin(ang - 0.42))
    pb = (ex - head * math.cos(ang + 0.42), ey - head * math.sin(ang + 0.42))
    svg.path(f'M{ex:.1f},{ey:.1f} L{pa[0]:.1f},{pa[1]:.1f} L{pb[0]:.1f},{pb[1]:.1f} Z', f's{idx}')


def plane(W, guide=False, ticks=True, phone_x=40):
    """Round-1 merge, polished: every arrow stops 6.5 px short of its target, so the heads sit clear of the dots and of
    the labels beside them (the SFT head ran into 'SFT 53'); on phones '+ GRPO 59' moves below-left of its point (it
    ran off the right edge); the x axis keeps its tick marks like the other charts.
    Merge options: phone_x=45 runs the phone axis to 45 instead, so '+ GRPO 59' keeps its place right of the point
    (below-left it ran into 'SFT → Scaffold-OPD 55'); guide='left' / 'right': a dotted vertical between Scaffold-OPD 62
    and Full pipeline 53, which sit at the same pass@1, labelled '9 fewer'."""
    narrow = W < 500
    box = (52, 70, W - 34, 322) if not narrow else (36, 92, W - 12, 352)
    H = box[3] + 46
    svg = Svg(W, H, 'Each training step as an arrow from pass@1 to problems solved within 16 samples on AIME: distillation adds solvable problems, GRPO adds reliability')
    key_row(svg, box[0], 18, [(1, T('Scaffold-OPD'), ''), (2, T('OPD'), ''), (3, T('SFT'), ''), (3, T('GRPO'), '5 4')], wrap=W - 10 if narrow else None)
    xmax = phone_x if narrow else 40
    sx, sy = scale(5, xmax, box[0], box[2]), scale(25, 65, box[3], box[1])
    frame(svg, box, sx, sy, [10, 20, 30, 40], [30, 40, 50, 60], str, str, xtitle=T('AIME pass@1, %', 'AIME pass@1，%'), ticks_out=ticks)
    svg.text(box[0], box[1] - 12, T('Problems solved within 16 samples (of 90)', '16 次采样内解出的题（共 90 道）'), cls='t-muted', size=FS_TICK)
    a = PK['aime']
    P = {k: (sx(a[k][0]), sy(a[k][-1] * N_PROB / 100)) for k in PLANE_NAMES}
    if guide:
        (xa, ya), (xb, yb) = P['takeover_40'], P['pipeline_grpo_30']
        if guide == 'right':
            xg = max(xa, xb) + 10
            svg.line(xg, ya + 5, xg, yb - 5, 'leader', 'stroke-dasharray="2 3"')
            svg.text(xg + 6, (ya + yb) / 2 + 8, T('9 fewer', '少 9 道'), cls='t-muted', size=FS_TICK)
        else:
            xg = min(xa, xb) - 12
            svg.line(xg, ya + 4, xg, yb - 4, 'leader', 'stroke-dasharray="2 3"')
            svg.text(xg - 6, (ya + yb) / 2 + 4, T('9 fewer', '少 9 道'), cls='t-muted', anchor='end', size=FS_TICK)
    for k0, k1, idx, dash, bend in PLANE_STEPS:
        arrow_to(svg, P[k0], P[k1], bend * (0.55 if narrow else 1), idx, dash)
    place = {'base': ('end', -8, 4), 'grpo_60': ('start', 8, 14), 'sft': ('end', -8, 4), 'opd_40': ('start', 7, 15),
             'takeover_40': ('end', -9, -5), 'takeover_40_grpo_30': ('start', 9, 4), 'pipeline_takeover_40': ('start', 8, -7),
             'pipeline_grpo_30': ('start', 9, 14)}
    if narrow and phone_x == 40:
        place['takeover_40_grpo_30'] = ('end', 4, 17)
    for k, (px, py) in P.items():
        svg.mark(f'{PLANE_NAMES[k][0]}: pass@1 {a[k][0]:.1f}%, {solved(k)} of 90 solved within 16 samples',
                 f'<circle class="dot ink" cx="{px:.1f}" cy="{py:.1f}" r="3.4"/>')
        anc, dx, dy = place[k]
        two_part(svg, px + dx, py + dy, PLANE_NAMES[k], str(solved(k)), anchor=anc, cls_name='t-strong' if k == 'takeover_40' else '')
    return svg


def multiples(W):
    """New idea: pass@k curves again, the form ML readers know, as three small multiples, one per kind of training,
    each with its starting curve: (a) GRPO from the base lifts the curve by about the same amount at every k (+5.6 at
    k = 1, +5.4 at k = 16); (b) distillation from the base fans out with k (Scaffold-OPD +23 at k = 1, +38 at k = 16);
    (c) GRPO after distillation crosses its start: higher at k = 1, lower at k = 16, for both starts. Starting curves
    thin, trained curves 2 px; names at k = 1 inside the panel, problems solved within 16 samples at the right end."""
    narrow = W < 500
    a = PK['aime']
    panels = [
        ('a', T('GRPO from the base', '从基座做 GRPO'), [('base', 3, '', 1.3, T('Base', '基座')), ('grpo_60', 3, '5 4', 2, T('GRPO'))]),
        ('b', T('Distillation from the base', '从基座蒸馏'), [('base', 3, '', 1.3, T('Base', '基座')), ('sft', 3, '', 2, T('SFT')),
                                                              ('opd_40', 2, '', 2, T('OPD')), ('takeover_40', 1, '', 2, T('Scaffold-OPD'))]),
        ('c', T('GRPO after distillation', '蒸馏后再做 GRPO'), [('takeover_40', 1, '', 1.3, T('Scaffold-OPD')), ('takeover_40_grpo_30', 1, '5 4', 2, T('+ GRPO')),
                                                              ('pipeline_takeover_40', 3, '', 1.3, T('SFT → Scaffold-OPD')), ('pipeline_grpo_30', 3, '5 4', 2, T('+ GRPO'))]),
    ]
    if narrow:
        ph, gap = 150, 70
        boxes = [(40, 72 + j * (ph + gap), W - 34, 72 + j * (ph + gap) + ph) for j in range(3)]
        H = boxes[-1][3] + 40
    else:
        gap = 40
        pw = (W - 40 - 2 * gap - 30) / 3
        boxes = [(40 + j * (pw + gap), 70, 40 + j * (pw + gap) + pw, 290) for j in range(3)]
        H = 330
    svg = Svg(W, H, 'AIME pass@k in three small multiples: GRPO from the base, distillation from the base, and GRPO after distillation')
    key_row(svg, boxes[0][0], 18, [(1, T('Scaffold-OPD'), ''), (2, T('OPD'), ''), (3, T('SFT, base', 'SFT、基座'), ''), (3, T('After GRPO', 'GRPO 后'), '5 4')],
            wrap=W - 10 if narrow else None)
    for j, ((letter, title, lines), box) in enumerate(zip(panels, boxes)):
        sx, sy = scale(0, 4, box[0], box[2]), scale(0, 80, box[3], box[1])
        panel_title(svg, box[0], box[1] - 14, letter, title)
        frame(svg, box, sx, sy, LK, [0, 20, 40, 60, 80], lambda v: str(K[v]), (str if (j == 0 or narrow) else (lambda v: '')),
              xtitle=T('k, samples per problem', 'k：每题采样次数') if (narrow or j == 1) else None)
        for key, idx, dash, wdt, lab in lines:
            pts = curve(key)
            path_line(svg, pts, sx, sy, idx, width=wdt, extra=f'stroke-dasharray="{dash}"' if dash else '')
            hits(svg, pts, sx, sy, lambda x, y, n=lab[0]: f'{n} · pass@{K[x]}: {y:.1f}%')
        label_stack(svg, box[2] + 5, [(sy(a[key][-1]), str(solved(key)), 't-strong' if wdt == 2 else 't-muted')
                                      for key, idx, dash, wdt, lab in lines], min_gap=12, size=FS_TICK)
        # names at k = 1, just above each curve's first point, skipped where two would collide
        placed = []
        for y0, lab, wdt in sorted(((sy(a[key][0]), lab, wdt) for key, idx, dash, wdt, lab in lines), key=lambda t: -t[0]):
            ty = y0 - 7
            if placed and placed[-1] - ty < 12:
                ty = placed[-1] - 12
            placed.append(ty)
            svg.text(box[0] + 4, ty, lab, cls='' if wdt == 2 else 't-muted', size=FS_TICK)
    svg.text(boxes[2][2] + 5, boxes[2][1] - 14, T('Solved', '解出'), cls='t-muted', size=FS_TICK)
    return svg


# ============================================================================ opd-compute
def compute(W, end_below=True, slopes=False, end_above=False):
    """Round-1 merge, polished: on desktop the full pipeline's end label moves below-left of its point (it sat where
    the bracket's second line goes), and the bracket reads '+3.2' over '2/3 the GPU-hours'. slopes=True (innovative):
    the inset goes; its numbers move onto the segments they describe, as small muted 'n.nn / GPU-h' labels at each
    segment's middle, since the slope of a segment in this plot is its points per GPU-hour."""
    full, skip = E1._compute_pts()
    narrow = W < 500
    H = 340 if not narrow else 370
    box = (46, 52, W - (52 if narrow else 118), H - 44)
    svg = Svg(W, H, 'Score against cumulative training GPU-hours: the full pipeline, and Scaffold-OPD without SFT followed by the same GRPO on failures')
    from d_kit import key_lines
    key_lines(svg, box[0], 16, [(2, T('Full pipeline', '全流程')), (1, T('Without SFT', '跳过 SFT'))])
    sx, sy = scale(0, 56, box[0], box[2]), scale(20, 55, box[3], box[1])
    frame(svg, box, sx, sy, [0, 10, 20, 30, 40, 50], [20, 30, 40, 50], xtitle=T('Cumulative training GPU-hours (2 × A100)', '累计训练卡时（2 × A100）'))
    svg.text(box[0], box[1] - 12, T('4-benchmark average', '4 项平均分'), cls='t-muted', size=FS_TICK)
    path_line(svg, full, sx, sy, 2)
    path_line(svg, skip, sx, sy, 1)
    alone, end = skip[1], skip[2]
    c3x = full[-1][0]
    span(svg, sx(alone[0]), sx(c3x), sy(53.5), T(f'Same score · ≈ {c3x / alone[0]:.0f}× the GPU-hours', f'分数相同 · 卡时约 {c3x / alone[0]:.0f} 倍'),
         drops=[(sx(alone[0]), sy(alone[1]) - 8), (sx(c3x), sy(full[-1][1]) - 8)])
    labels = [T('Base', '基座'), T('+ SFT'), T('+ Scaffold-OPD'), T('+ GRPO on failures', '+ 错题回流 GRPO')]
    for k, ((x, y), lab) in enumerate(zip(full, labels)):
        svg.mark(f'{lab[0]}: {y:.2f} after {x:.1f} GPU-hours', f'<circle class="dot s2" cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4"/>')
        if k == 0:
            two_part(svg, sx(x) + 8, sy(y) + 15, lab, f'{y:.1f}', cls_name='t-muted', cls_val='t-muted')
        elif k == 3:
            if narrow:
                two_part(svg, sx(x) - 6, sy(y) - 8, T('+ GRPO'), f'{y:.1f}', anchor='end')
            elif end_above:          # above-left: between the blue route's dotted guide and the orange line
                two_part(svg, sx(x) - 8, sy(y) - 8, lab, f'{y:.1f}', anchor='end')
            elif end_below:
                two_part(svg, sx(x) - 6, sy(y) + 18, lab, f'{y:.1f}', anchor='end')
            else:
                two_part(svg, sx(x) + 8, sy(y) + 16, lab, f'{y:.1f}')
        else:
            two_part(svg, sx(x) + 6, sy(y) + 17, lab, f'{y:.1f}')
    svg.mark(f'Scaffold-OPD: {alone[1]:.2f} after {alone[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(alone[0]):.1f}" cy="{sy(alone[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(alone[0]) + 9, sy(alone[1]) + 16, T('Scaffold-OPD'), f'{alone[1]:.1f}', cls_name='t-strong')
    svg.mark(f'+ GRPO on failures: {end[1]:.2f} after {end[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(end[0]):.1f}" cy="{sy(end[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(end[0]) - 8, sy(end[1]) - 9, T('+ GRPO on failures', '+ 错题回流 GRPO') if not narrow else T('+ GRPO'), f'{end[1]:.1f}', anchor='end', cls_name='t-strong')
    gain = r1f(end[1] - full[-1][1], True)
    xb = box[2] + 10
    svg.line(sx(end[0]) + 6, sy(end[1]), xb - 6, sy(end[1]), 'leader', 'stroke-dasharray="2 3"')
    bracket(svg, xb, sy(end[1]), sy(full[-1][1]), gain)
    yb = (sy(end[1]) + sy(full[-1][1])) / 2 + 4.2
    if narrow:
        svg.text(W - 4, yb + 18, T('2/3 GPU-h', '卡时 2/3'), cls='t-muted', anchor='end', size=FS_TICK)
    else:
        svg.text(xb + 6, yb + 15, T('2/3 the GPU-hours', '卡时为 2/3'), cls='t-muted', size=FS_TICK)
    rates = E1._rates()
    if slopes:
        segs = [(skip[0], skip[1], rates[0][2], 'below'), (skip[1], skip[2], rates[1][2], 'above'),
                (full[0], full[1], rates[2][2], 'below'), (full[1], full[2], rates[3][2], 'below'), (full[2], full[3], rates[4][2], 'above')]
        for (xa, ya), (xb_, yb_), r_, where in segs:
            mx, my = (sx(xa) + sx(xb_)) / 2, (sy(ya) + sy(yb_)) / 2
            svg.text(mx + (10 if where == 'below' else -2), my + (18 if where == 'below' else -8), f'{r_:.2f}/h' if narrow else f'{r_:.2f} / GPU-h',
                     cls='t-muted', anchor='start' if where == 'below' else 'middle', size=FS_TICK)
        return svg
    if not narrow:
        ix0, ix1 = sx(40), sx(53)
        top = sy(37.2)
        lx = ix0 - 96
        soft_box(svg, lx - 8, top - 14, ix1 - lx + 42, 116)
        svg.text(lx, top, T('Points gained per GPU-hour', '每卡时提分'), cls='t-strong', size=FS_TICK)
        sxi = scale(0, 1.7, ix0, ix1)
        yb2, last = top, None
        for route, lab, r_ in rates:
            if route != last:
                yb2 += 14
                svg.text(lx, yb2, T('Without SFT', '跳过 SFT') if route == 'skip' else T('Full pipeline', '全流程'), cls='t-muted', size=FS_TICK)
                last = route
            yb2 += 13
            cls, op = ('s1', '') if route == 'skip' else ('s2', ' opacity=".75"')
            svg.text(ix0 - 8, yb2, lab, anchor='end', size=FS_TICK)
            svg.mark(f'{lab[0]}: {r_:.2f} points per GPU-hour', f'<path class="bar {cls}"{op} d="{hbar(ix0, yb2 - 7.5, sxi(r_), 8, 2)}"/>')
            svg.text(sxi(r_) + 5, yb2, f'{r_:.2f}', cls='t-strong' if r_ > 1 else '', size=FS_TICK)
    return svg


AES = {'opd-passk': plane, 'opd-compute': compute}
INNO = {'opd-passk': multiples, 'opd-compute': lambda W: compute(W, slopes=True)}
MERGED = {'opd-passk': lambda W: plane(W, phone_x=45),
          'opd-compute': lambda W: compute(W, end_above=True)}
NOTES = {
    'opd-passk': 'Pick: aesthetic (the plane), with the phone axis run to 45. The small multiples bring back the familiar pass@k '
                 'curves and read well in (a) GRPO from the base and (b) distillation from the base, but (c) piles four crossing '
                 'curves and their names into one corner, and the last finding (Scaffold-OPD 62 straight above the full pipeline '
                 '53 at the same pass@1) is lost. On phones the axis now runs to 45, so "+ GRPO 59" keeps its place right of the '
                 'point (below-left it ran into "SFT → Scaffold-OPD 55"). Tried and dropped in the merge: a dotted "9 fewer" '
                 'guide between Scaffold-OPD 62 and the full pipeline 53; on either side of the two points its label lands on '
                 '"SFT → Scaffold-OPD 55", and the two points already sit one above the other.',
    'opd-compute': 'Pick: aesthetic, with the end label moved again. Below-left, "+ GRPO on failures 46.6" lay on the orange line; '
                   'it now sits above-left of its point, between the blue route\'s dotted guide and the orange line, which '
                   'leaves the right of the point to the bracket ("+3.2" over "2/3 the GPU-hours"). The innovative per-segment '
                   'rates ("1.59 / GPU-h" on the slopes) crossed the other route\'s line and added five labels to the plot; the '
                   'inset keeps them in one place.',
}
