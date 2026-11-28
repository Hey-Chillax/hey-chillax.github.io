"""Chart cycle 3 for the Scaffold-OPD page (2026-11-28), round 1: two figures.

opd-passk   new: AIME pass@k for each method trained from the base, and what GRPO adds at pass@1 and at pass@16.
opd-compute the 11-17 GPU-hour chart with a third route: Scaffold-OPD from the base, then the same GRPO on failures as
            the full pipeline (49.72 after 35.6 GPU-hours).

BASE   = the first drawing of each (opd-compute: the 11-17 final, d2.compute(caps=True), with the new route added).
AES    = polish of the base (see each function's docstring).
INNO   = a new idea per chart (restructuring allowed).
MERGED = what goes on to round 2; NOTES give the reasons.
LIVE   = the chart on the page now (opd-compute only), for reference.

Only d_kit is imported at module level (not tools/figures.py or d1-d3), so figures.py can import these modules at its
end without a circular import; LIVE imports d2 when it is called.
"""
from d_kit import (FS_LABEL, FS_TICK, OPD, Svg, T, bracket, frame, hbar, hits, label_stack, panel_title, path_line,
                   per_lang, pick, ring, scale, signed, soft_box, span, text_w)

PK = OPD['passk']
K = PK['k']                                  # 1, 2, 4, 8, 16
LK = [0, 1, 2, 3, 4]                         # log2 k: the x position
N_PROB = PK['problems']                      # 90 AIME problems (2024-26)

# the five methods trained from the base: key, label, series index, dash pattern ('' = solid)
CURVES = [('takeover_40', T('Scaffold-OPD'), 1, ''),
          ('opd_40', T('OPD'), 2, ''),
          ('sft', T('SFT'), 3, ''),
          ('grpo_60', T('GRPO'), 3, '5 4'),
          ('base', T('Base', '基座'), 3, '0.5 4')]

# gains over the starting model (paired, AIME): pair key, row label, series index
DISTILL_ROWS = [('sft-base', T('SFT', 'SFT'), 3), ('opd_40-base', T('OPD'), 2), ('takeover_40-base', T('Scaffold-OPD'), 1)]
GRPO_ROWS = [('grpo_60-base', T('From the base', '从基座'), 3),
             ('takeover_40_grpo_30-takeover_40', T('After Scaffold-OPD', '接在 Scaffold-OPD 后'), 3),
             ('pipeline_grpo_30-pipeline_takeover_40', T('After SFT → Scaffold-OPD', '接在 SFT → Scaffold-OPD 后'), 3)]


def curve(key):
    return list(zip(LK, PK['aime'][key]))


def solved(key):
    return round(PK['solved16'][key])


def pair(key):
    p = PK['pairs'][key]
    return p['pass1'], p['pass16']


def key_row(svg, x, y, items, gap=18, wrap=None):
    """Line keys with their own dash pattern: items = [(series index, label, dash)]. wrap = x limit for a second row."""
    def draw(i):
        xx, yy = x, y
        for idx, label, dash in items:
            s = pick(label, i)
            w = 24 + text_w(s, FS_LABEL) + gap
            if wrap and xx + w - gap > wrap:
                xx, yy = x, yy + 18
            svg.line(xx, yy - 4, xx + 18, yy - 4, f'line l{idx}', f'stroke-dasharray="{dash}"' if dash else '')
            svg.text(xx + 24, yy, s, size=FS_LABEL)
            xx += w
    per_lang(svg, draw)


def marker_key(svg, x, y, gap=16):
    """'● pass@1   ○ pass@16' key for the gain panel."""
    svg.circle(x + 4, y - 4, 4, 's3')
    svg.text(x + 13, y, 'pass@1', size=FS_TICK)
    x2 = x + 13 + text_w('pass@1', FS_TICK) + gap
    svg.add(ring(x2 + 4, y - 4, 3.6, 1.8, 's3'))
    svg.text(x2 + 13, y, 'pass@16', size=FS_TICK)


# ============================================================================ opd-passk (BASE)
def passk_base(W):
    """First drawing. (a) AIME pass@k against k (log scale) for the five methods trained from the base, each line
    ending in the number of problems it solves at least once in 16 samples (pass@16 × 90). (b) the paired gain over
    the starting model at pass@1 (dot) and pass@16 (ring), ±1 SE: three distillation runs from the base, then GRPO
    from the base, after Scaffold-OPD and after SFT → Scaffold-OPD."""
    narrow = W < 500
    if narrow:
        A = (40, 96, W - 66, 290)
        B = (150, 380, W - 16, 600)
        H = 650
    else:
        A = (46, 82, 300, 318)
        B = (556, 82, W - 18, 318)
        H = 364
    svg = Svg(W, H, 'AIME pass@k for each post-training method, and the gain at pass@1 and pass@16 from distillation and from GRPO')
    key_row(svg, A[0], 18, [(idx, lab, dash) for _, lab, idx, dash in CURVES], wrap=W - 10 if narrow else None)
    # (a) ---------------------------------------------------------------- pass@k
    panel_title(svg, A[0], A[1] - 30, 'a', T('AIME pass@k', 'AIME pass@k'), '%')
    sx, sy = scale(0, 4, A[0], A[2]), scale(0, 80, A[3], A[1])
    frame(svg, A, sx, sy, LK, [0, 20, 40, 60, 80], lambda v: str(K[v]), str, xtitle=T('k, samples per problem (log scale)', 'k：每题采样次数（对数刻度）'))
    for key, lab, idx, dash in reversed(CURVES):
        pts = curve(key)
        path_line(svg, pts, sx, sy, idx, extra=f'stroke-dasharray="{dash}"' if dash else '')
        for x, y in pts:
            svg.circle(sx(x), sy(y), 2.6, f'dot s{idx}', 'stroke-width="1.2"')
        hits(svg, pts, sx, sy, lambda x, y, n=lab[0]: f'{n} · pass@{K[x]}: {y:.1f}%')
    svg.text(A[2] + 8, A[1] - 12, T('Solved', '解出'), cls='t-muted', size=FS_TICK)
    label_stack(svg, A[2] + 8, [(sy(PK['aime'][key][-1]), f'{solved(key)}/{N_PROB}', 't-strong' if idx == 1 else '')
                                for key, _, idx, _ in CURVES], min_gap=14)
    # (b) ---------------------------------------------------------------- gains
    panel_title(svg, (B[0] - 150) if not narrow else 12, B[1] - 30, 'b', T('Gain over the start', '相对起点的提升'), T('points, ±1 SE', '分，±1 标准误'))
    marker_key(svg, (B[0] - 150) if not narrow else 12, B[1] - 12)
    sxb = scale(-10, 45, B[0], B[2])
    rows = [('h', T('Distillation from the base', '从基座蒸馏'))] + [('r',) + r for r in DISTILL_ROWS] + \
           [('h', T('GRPO', 'GRPO'))] + [('r',) + r for r in GRPO_ROWS]
    pitch = (B[3] - B[1]) / len(rows)
    frame(svg, (B[0], B[1], B[2], B[3]), sxb, None, [-10, 0, 10, 20, 30, 40], [], lambda v: signed(v, 0) if v else '0', grid='x')
    svg.line(sxb(0), B[1], sxb(0), B[3], 'axis')
    for j, row in enumerate(rows):
        y = B[1] + pitch * (j + 0.5)
        if row[0] == 'h':
            svg.text((B[0] - 150) if not narrow else 12, y + 4, row[1], cls='t-muted', size=FS_TICK)
            continue
        _, key, lab, idx = row
        (d1, s1), (d16, s16) = pair(key)
        lx = B[0] - 10
        if narrow:
            svg.text(12, y + 4, lab, size=FS_TICK)
        else:
            svg.text(lx, y + 4, lab, anchor='end', size=FS_LABEL)
        for d, s, kind in ((d1, s1, 1), (d16, s16, 16)):
            svg.line(sxb(d - s), y, sxb(d + s), y, f'line l{idx}', 'stroke-width="1.2" opacity=".55"')
        svg.mark(f'{lab[0]}: pass@1 {signed(d1)} ± {s1:.1f}', f'<circle class="s{idx}" cx="{sxb(d1):.1f}" cy="{y:.1f}" r="4.2"/>')
        svg.mark(f'{lab[0]}: pass@16 {signed(d16)} ± {s16:.1f}', ring(sxb(d16), y, 3.8, 1.8, f's{idx}'))
    return svg


# ============================================================================ opd-compute (BASE, LIVE)
def _compute_pts():
    g, p = OPD['gpu_hours']['pipeline'], OPD['pipeline_avg4']
    c1 = g['sft_incl_teacher_data']
    c2 = c1 + g['takeover_40']
    c3 = c2 + g['grpo_30']
    full = [(0, p['base']), (c1, p['sft']), (c2, p['takeover_40']), (c3, p['grpo_30'])]
    s = OPD['gpu_hours']['skip_sft']
    skip = [(0, p['base']), (s['takeover_40'], OPD['skip_sft']['avg4']['takeover_40']),
            (s['total'], OPD['skip_sft']['avg4']['grpo_30'])]
    return full, skip


def two_part(svg, x, y, name, val, anchor='start', cls_name='', cls_val='t-strong', size=FS_TICK):
    """Stage name then its score, each measured in the weight it is drawn in (d2.compute)."""
    wn = 600 if cls_name == 't-strong' else 400
    wv = 600 if cls_val == 't-strong' else 400

    def draw(i):
        nm = pick(name, i)
        if anchor == 'end':
            svg.text(x, y, val, cls=cls_val, anchor='end', size=size)
            svg.text(x - svg.tw(val, size, wv) - 4, y, nm, cls=cls_name, anchor='end', size=size)
        else:
            svg.text(x, y, nm, cls=cls_name, size=size)
            svg.text(x + svg.tw(nm, size, wn) + 4, y, val, cls=cls_val, size=size)
    per_lang(svg, draw)


def compute_base(W):
    """First drawing: the 11-17 final with the third route. The blue route now runs base → Scaffold-OPD (13.2 GPU-h,
    46.4) → + GRPO on failures (35.6 GPU-h, 49.7). The y axis reaches 55 so the ≈ 4× span can sit above the new point;
    a bracket on the right gives the +3.2 between the two routes' ends, and the inset gains the new stage's rate."""
    full, skip = _compute_pts()
    narrow = W < 500
    H = 340 if not narrow else 370
    box = (46, 52, W - (34 if narrow else 118), H - 44)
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
                two_part(svg, sx(x) - 7, sy(y) + 17, lab, f'{y:.1f}', anchor='end')
            else:
                two_part(svg, sx(x) + 8, sy(y) + 16, lab, f'{y:.1f}')
        else:
            two_part(svg, sx(x) + 6, sy(y) + 17, lab, f'{y:.1f}')
    svg.mark(f'Scaffold-OPD: {alone[1]:.2f} after {alone[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(alone[0]):.1f}" cy="{sy(alone[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(alone[0]) + 9, sy(alone[1]) + 16, T('Scaffold-OPD'), f'{alone[1]:.1f}', cls_name='t-strong')
    svg.mark(f'+ GRPO on failures: {end[1]:.2f} after {end[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(end[0]):.1f}" cy="{sy(end[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(end[0]) - 8, sy(end[1]) - 9, T('+ GRPO on failures', '+ 错题回流 GRPO'), f'{end[1]:.1f}', anchor='end', cls_name='t-strong')
    # +3.2: the two routes' ends, on a bracket at the right of the plot
    xb = box[2] + 10
    svg.line(sx(end[0]) + 6, sy(end[1]), xb - 6, sy(end[1]), 'leader', 'stroke-dasharray="2 3"')
    bracket(svg, xb, sy(end[1]), sy(full[-1][1]), signed(end[1] - full[-1][1]) if not narrow else None)
    if not narrow:
        g = OPD['gpu_hours']
        p = OPD['pipeline_avg4']
        rates = [(T('Scaffold-OPD', 'Scaffold-OPD'), (alone[1] - full[0][1]) / alone[0], 's1', ''),
                 (T('+ GRPO', '+ GRPO'), (end[1] - alone[1]) / g['skip_sft']['grpo_30'], 's1', ' opacity=".6"'),
                 (T('+ SFT'), (p['sft'] - p['base']) / g['pipeline']['sft_incl_teacher_data'], 's2', ' opacity=".75"'),
                 (T('+ Scaffold-OPD'), (p['takeover_40'] - p['sft']) / g['pipeline']['takeover_40'], 's2', ' opacity=".75"'),
                 (T('+ GRPO', '+ GRPO'), (p['grpo_30'] - p['takeover_40']) / g['pipeline']['grpo_30'], 's2', ' opacity=".75"')]
        ix0, ix1 = sx(40), sx(53)
        iy = sy(36.0)
        lx = ix0 - 100
        soft_box(svg, lx - 8, iy - 15, ix1 - lx + 40, 5 * 14 + 34)
        svg.text(lx, iy, T('Points gained per GPU-hour', '每卡时提分'), cls='t-strong', size=FS_TICK)
        sxi = scale(0, 1.7, ix0, ix1)
        for j, (lab, r_, cls, op) in enumerate(rates):
            yy = iy + 9 + j * 14 + (3 if j else 0) + (4 if j >= 2 else 0)
            svg.text(ix0 - 8, yy + 7.5, lab, anchor='end', size=FS_TICK)
            svg.mark(f'{lab[0]}: {r_:.2f} points per GPU-hour', f'<path class="bar {cls}"{op} d="{hbar(ix0, yy, sxi(r_), 8, 2)}"/>')
            svg.text(sxi(r_) + 5, yy + 7.5, f'{r_:.2f}', cls='t-strong' if j == 0 else '', size=FS_TICK)
    return svg


def compute_live(W):
    """The chart on the page now (d2.compute(caps=True)), for reference."""
    import d2
    return d2.compute(W, caps=True)


def r1f(v, signed_=False):
    """One decimal, halves rounded up (3.15 -> 3.2, as the page's other figures round 6.16 -> 6.2); − for minus."""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(str(round(v, 6))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    s = (f'{q:+}' if signed_ else f'{q}')
    return s.replace('-', '−')


# ============================================================================ opd-passk, round 1
def passk_aes(W):
    """Polish of the base. (b): the two markers of a row sit 3.5 px above and below the row line, so a row whose
    pass@1 and pass@16 gains coincide (GRPO from the base, +5.6 / +5.4) shows both; the error bars are a shade
    darker; the title says 'starting model'; the row labels start on the panel title's left edge and the group
    headers are dropped for a thin rule between the two groups, with the group named at the rule. (a): markers a size
    smaller (2.2) so the five lines read as lines; the 'Solved' header says 'Solved in 16'. Both titles on one
    baseline."""
    narrow = W < 500
    if narrow:
        A = (40, 100, W - 66, 290)
        B = (152, 392, W - 16, 600)
        H = 640
    else:
        A = (46, 82, 300, 318)
        B = (566, 82, W - 18, 318)
        H = 364
    svg = Svg(W, H, 'AIME pass@k for each post-training method, and the gain at pass@1 and pass@16 from distillation and from GRPO')
    key_row(svg, A[0], 18, [(idx, lab, dash) for _, lab, idx, dash in CURVES], wrap=W - 10 if narrow else None)
    panel_title(svg, A[0], A[1] - 30, 'a', T('AIME pass@k', 'AIME pass@k'), '%')
    sx, sy = scale(0, 4, A[0], A[2]), scale(0, 80, A[3], A[1])
    frame(svg, A, sx, sy, LK, [0, 20, 40, 60, 80], lambda v: str(K[v]), str, xtitle=T('k, samples per problem (log scale)', 'k：每题采样次数（对数刻度）'))
    for key, lab, idx, dash in reversed(CURVES):
        pts = curve(key)
        path_line(svg, pts, sx, sy, idx, extra=f'stroke-dasharray="{dash}"' if dash else '')
        for x, y in pts:
            svg.circle(sx(x), sy(y), 2.2, f'dot s{idx}', 'stroke-width="1"')
        hits(svg, pts, sx, sy, lambda x, y, n=lab[0]: f'{n} · pass@{K[x]}: {y:.1f}%')
    svg.text(A[2] + 8, A[1] - 12, T('Solved in 16', '16 次内解出'), cls='t-muted', size=FS_TICK)
    label_stack(svg, A[2] + 8, [(sy(PK['aime'][key][-1]), f'{solved(key)}/{N_PROB}', 't-strong' if idx == 1 else '')
                                for key, _, idx, _ in CURVES], min_gap=14)
    lx = 12 if narrow else 372
    panel_title(svg, lx, B[1] - 30 if not narrow else B[1] - 44, 'b', T('Gain over the starting model', '相对起点的提升'), T('points, ±1 SE', '分，±1 标准误'))
    marker_key(svg, lx, (B[1] - 12) if not narrow else (B[1] - 26))
    sxb = scale(-10, 45, B[0], B[2])
    rows = [('r',) + r for r in DISTILL_ROWS] + [('rule', T('GRPO', 'GRPO'))] + [('r',) + r for r in GRPO_ROWS]
    pitch = (B[3] - B[1]) / (len(rows) - 0.4)
    frame(svg, B, sxb, None, [-10, 0, 10, 20, 30, 40], [], lambda v: signed(v, 0) if v else '0', grid='x')
    svg.line(sxb(0), B[1], sxb(0), B[3], 'axis')
    y = B[1] + pitch * 0.5
    svg.text(lx, B[1] + 2, T('Distillation from the base', '从基座蒸馏'), cls='t-muted', size=FS_TICK)
    for row in rows:
        if row[0] == 'rule':
            yr = y - pitch * 0.3
            svg.line(lx, yr, B[2], yr, 'grid')
            svg.text(lx, yr + 14, row[1], cls='t-muted', size=FS_TICK)
            y += pitch * 0.6
            continue
        _, key, lab, idx = row
        (d1, s1), (d16, s16) = pair(key)
        if narrow:
            svg.text(lx, y + 4, lab, size=FS_TICK)
        else:
            svg.text(lx + 12, y + 4, lab, size=FS_LABEL)
        for d, s, dy in ((d1, s1, -3.5), (d16, s16, 3.5)):
            svg.line(sxb(d - s), y + dy, sxb(d + s), y + dy, f'line l{idx}', 'stroke-width="1.2" opacity=".75"')
        svg.mark(f'{lab[0]}: pass@1 {signed(d1)} ± {s1:.1f}', f'<circle class="s{idx}" cx="{sxb(d1):.1f}" cy="{y - 3.5:.1f}" r="4"/>')
        svg.mark(f'{lab[0]}: pass@16 {signed(d16)} ± {s16:.1f}', ring(sxb(d16), y + 3.5, 3.6, 1.8, f's{idx}'))
        y += pitch
    return svg


def arc_arrow(svg, p0, p1, bend, idx, dash='', head=7, width=2):
    """Quadratic arc from p0 to p1 (pixels), bulging `bend` px to the left of the direction of travel, with an
    arrowhead along the arc's end tangent. Stroke and head in series idx."""
    import math
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    cx, cy = mx + bend * dy / L, my - bend * dx / L          # left normal in screen coordinates
    tx, ty = x1 - cx, y1 - cy
    tl = math.hypot(tx, ty) or 1
    ux, uy = tx / tl, ty / tl
    ex, ey = x1 - ux * head * 0.75, y1 - uy * head * 0.75     # stop the stroke inside the head
    svg.path(f'M{x0:.1f},{y0:.1f} Q{cx:.1f},{cy:.1f} {ex:.1f},{ey:.1f}', f'line l{idx}',
             (f'stroke-dasharray="{dash}" ' if dash else '') + f'stroke-width="{width}"')
    ang = math.atan2(uy, ux)
    pa = (x1 - head * math.cos(ang - 0.42), y1 - head * math.sin(ang - 0.42))
    pb = (x1 - head * math.cos(ang + 0.42), y1 - head * math.sin(ang + 0.42))
    svg.path(f'M{x1:.1f},{y1:.1f} L{pa[0]:.1f},{pa[1]:.1f} L{pb[0]:.1f},{pb[1]:.1f} Z', f's{idx}')


def passk_inno(W):
    """New idea: one plane instead of two panels. x = AIME pass@1 (how reliably the model solves), y = problems solved
    at least once in 16 samples (how many it can solve, of 90). Every training step is an arrow: from the base, the three
    distillation runs climb steeply (new problems), GRPO moves right (the same problems, solved more often); after
    distillation, GRPO moves right and slightly down, twice. Arrows in the colour of the step's method, GRPO dashed."""
    narrow = W < 500
    box = (48, 70, W - 22, 330) if not narrow else (40, 96, W - 14, 356)
    H = box[3] + 46
    svg = Svg(W, H, 'Each training step as an arrow from pass@1 to problems solved within 16 samples on AIME: distillation adds solvable problems, GRPO adds reliability')
    key_row(svg, box[0], 18, [(1, T('Scaffold-OPD'), ''), (2, T('OPD'), ''), (3, T('SFT'), ''), (3, T('GRPO'), '5 4')], wrap=W - 10 if narrow else None)
    sx, sy = scale(5, 40, box[0], box[2]), scale(20, 70, box[3], box[1])
    frame(svg, box, sx, sy, [10, 20, 30, 40], [20, 30, 40, 50, 60, 70], str, str,
          xtitle=T('AIME pass@1, %', 'AIME pass@1，%'))
    svg.text(box[0], box[1] - 12, T('Problems solved within 16 samples (of 90)', '16 次采样内解出的题（共 90 道）'), cls='t-muted', size=FS_TICK)
    a = PK['aime']
    used = ('base', 'grpo_60', 'sft', 'opd_40', 'takeover_40', 'takeover_40_grpo_30', 'pipeline_takeover_40', 'pipeline_grpo_30')
    P = {k: (sx(a[k][0]), sy(a[k][-1] * N_PROB / 100)) for k in used}
    steps =[('base', 'grpo_60', 3, '5 4', -10), ('base', 'sft', 3, '', 26), ('base', 'opd_40', 2, '', 14), ('base', 'takeover_40', 1, '', 18),
             ('takeover_40', 'takeover_40_grpo_30', 3, '5 4', 10), ('pipeline_takeover_40', 'pipeline_grpo_30', 3, '5 4', 10)]
    for k0, k1, idx, dash, bend in steps:
        arc_arrow(svg, P[k0], P[k1], bend * (0.6 if narrow else 1), idx, dash)
    names = {'base': T('Base', '基座'), 'grpo_60': T('GRPO'), 'sft': T('SFT'), 'opd_40': T('OPD'), 'takeover_40': T('Scaffold-OPD'),
             'takeover_40_grpo_30': T('+ GRPO'), 'pipeline_takeover_40': T('SFT → Scaffold-OPD'), 'pipeline_grpo_30': T('+ GRPO')}
    place = {'base': ('end', -8, 4), 'grpo_60': ('start', 8, 14), 'sft': ('end', -8, 4), 'opd_40': ('start', 6, 16),
             'takeover_40': ('end', -8, -6), 'takeover_40_grpo_30': ('start', 8, 4), 'pipeline_takeover_40': ('start', 8, -6),
             'pipeline_grpo_30': ('start', 8, 14)}
    for k, (px, py) in P.items():
        svg.mark(f'{names[k][0]}: pass@1 {a[k][0]:.1f}%, {solved(k)} of 90 solved within 16 samples',
                 f'<circle class="dot ink" cx="{px:.1f}" cy="{py:.1f}" r="3.4"/>')
        anc, dx, dy = place[k]
        two_part(svg, px + dx, py + dy, names[k], str(solved(k)), anchor=anc, cls_name='t-strong' if k == 'takeover_40' else '')
    return svg


# ============================================================================ opd-compute, round 1
def _rates():
    """Points gained per GPU-hour of each stage: (route, stage label, rate)."""
    g, p = OPD['gpu_hours'], OPD['pipeline_avg4']
    s = OPD['skip_sft']['avg4']
    return [('skip', T('Scaffold-OPD'), (s['takeover_40'] - p['base']) / g['skip_sft']['takeover_40']),
            ('skip', T('+ GRPO'), (s['grpo_30'] - s['takeover_40']) / g['skip_sft']['grpo_30']),
            ('full', T('+ SFT'), (p['sft'] - p['base']) / g['pipeline']['sft_incl_teacher_data']),
            ('full', T('+ Scaffold-OPD'), (p['takeover_40'] - p['sft']) / g['pipeline']['takeover_40']),
            ('full', T('+ GRPO'), (p['grpo_30'] - p['takeover_40']) / g['pipeline']['grpo_30'])]


def compute_r1(W, inset='groups', ledger=False, spans=False, bracket2=False, phone_above=False):
    """Round-1 drawing of the GPU-hour chart.
    inset='groups' (aesthetic): the base with its phone collision fixed (the pipeline's last label moves below-left of
      its point as '+ GRPO 46.6', the plot leaves room on the right for the bracket's '+3.2'), +3.2 rounded half up
      like the page's +6.2, and the per-GPU-hour inset split into its two routes, each named once in muted text, so
      the two '+ GRPO' rows are no longer ambiguous.
    ledger=True, spans=True (innovative): the inset gives way to a cost ledger under the axis: one bar per route on
      the plot's own GPU-hour scale, segmented by stage (Scaffold-OPD 13.2 + GRPO 22.4; SFT 16.8 + Scaffold-OPD 15.4
      + GRPO 20.0), so ≈ 4× and 2/3 are lengths you can compare; the two comparisons are two spans: '≈ 4×' at the
      top as before, and '+3.2 with 2/3 the GPU-hours' between the two routes' ends."""
    full, skip = _compute_pts()
    narrow = W < 500
    base_h = 340 if not narrow else 370
    H = base_h + (70 if ledger else 0)
    box = (46, 52, W - (52 if narrow else 118), base_h - 44)
    svg = Svg(W, H, 'Score against cumulative training GPU-hours: the full pipeline, and Scaffold-OPD without SFT followed by the same GRPO on failures'
              + (', with the GPU-hours of each stage' if ledger else ''))
    from d_kit import key_lines
    key_lines(svg, box[0], 16, [(2, T('Full pipeline', '全流程')), (1, T('Without SFT', '跳过 SFT'))])
    sx, sy = scale(0, 56, box[0], box[2]), scale(20, 55, box[3], box[1])
    frame(svg, box, sx, sy, [0, 10, 20, 30, 40, 50], [20, 30, 40, 50],
          xtitle=None if ledger else T('Cumulative training GPU-hours (2 × A100)', '累计训练卡时（2 × A100）'))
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
            if narrow and phone_above:
                two_part(svg, sx(x) - 6, sy(y) - 8, T('+ GRPO'), f'{y:.1f}', anchor='end')
            elif narrow:
                two_part(svg, sx(x) - 7, sy(y) + 17, T('+ GRPO'), f'{y:.1f}', anchor='end')
            else:
                two_part(svg, sx(x) + 8, sy(y) + 16, lab, f'{y:.1f}')
        else:
            two_part(svg, sx(x) + 6, sy(y) + 17, lab, f'{y:.1f}')
    svg.mark(f'Scaffold-OPD: {alone[1]:.2f} after {alone[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(alone[0]):.1f}" cy="{sy(alone[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(alone[0]) + 9, sy(alone[1]) + 16, T('Scaffold-OPD'), f'{alone[1]:.1f}', cls_name='t-strong')
    svg.mark(f'+ GRPO on failures: {end[1]:.2f} after {end[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(end[0]):.1f}" cy="{sy(end[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(end[0]) - 8, sy(end[1]) - 9, T('+ GRPO on failures', '+ 错题回流 GRPO') if not narrow else T('+ GRPO'), f'{end[1]:.1f}', anchor='end', cls_name='t-strong')
    gain = r1f(end[1] - full[-1][1], True)
    if spans:
        span(svg, sx(end[0]), sx(c3x), sy(51.6), T(f'{gain} with {end[0] / c3x * 3:.0f}/3 the GPU-hours', f'{gain}，卡时为 {end[0] / c3x * 3:.0f}/3'),
             drops=[(sx(c3x), sy(full[-1][1]) - 8)], cls='', size=FS_TICK)
    else:
        xb = box[2] + 10
        svg.line(sx(end[0]) + 6, sy(end[1]), xb - 6, sy(end[1]), 'leader', 'stroke-dasharray="2 3"')
        bracket(svg, xb, sy(end[1]), sy(full[-1][1]), gain)
        if bracket2:
            yb = (sy(end[1]) + sy(full[-1][1])) / 2 + 4.2
            if narrow:
                svg.text(W - 4, yb + 18, T('2/3 GPU-h', '卡时 2/3'), cls='t-muted', anchor='end', size=FS_TICK)
            else:
                svg.text(xb + 6, yb + 15, T('2/3 the GPU-hours', '卡时为 2/3'), cls='t-muted', size=FS_TICK)
    if ledger:
        g = OPD['gpu_hours']
        yl = box[3] + 30
        rows_ = [(T('Without SFT', '跳过 SFT'), 's1', [(T('Scaffold-OPD'), g['skip_sft']['takeover_40']), (T('GRPO'), g['skip_sft']['grpo_30'])]),
                 (T('Full pipeline', '全流程'), 's2', [(T('SFT'), g['pipeline']['sft_incl_teacher_data']), (T('Scaffold-OPD'), g['pipeline']['takeover_40']),
                                                     (T('GRPO'), g['pipeline']['grpo_30'])])]
        for j, (name, cls, segs) in enumerate(rows_):
            yy = yl + j * 22
            x_ = 0
            for k, (lab, h) in enumerate(segs):
                op = ('', ' opacity=".62"', ' opacity=".38"')[k]
                svg.mark(f'{name[0]}, {lab[0]}: {h:.1f} GPU-hours', f'<rect x="{sx(x_) + (1 if k else 0):.1f}" y="{yy:.1f}" width="{sx(x_ + h) - sx(x_) - (1 if k else 0):.1f}" height="11" rx="2" class="{cls}"{op}/>')
                if not narrow:
                    svg.text((sx(x_) + sx(x_ + h)) / 2, yy - 3, T(f'{lab[0]} {h:.1f}', f'{lab[1]} {h:.1f}'), cls='t-muted', anchor='middle', size=FS_TICK)
                x_ += h
            svg.text(sx(x_) + 6, yy + 9.5, f'{x_:.1f}', cls='t-strong', size=FS_TICK)
        svg.text((box[0] + box[2]) / 2, H - 8, T('Cumulative training GPU-hours (2 × A100)', '累计训练卡时（2 × A100）'), cls='t-muted', anchor='middle', size=FS_TICK)
        return svg
    if not narrow and inset == 'rows':          # each route's name on its own muted line above its rows
        rates = _rates()
        ix0, ix1 = sx(40), sx(53)
        top = sy(37.2)
        lx = ix0 - 96
        soft_box(svg, lx - 8, top - 14, ix1 - lx + 42, 116)
        svg.text(lx, top, T('Points gained per GPU-hour', '每卡时提分'), cls='t-strong', size=FS_TICK)
        sxi = scale(0, 1.7, ix0, ix1)
        yb, last = top, None
        for route, lab, r_ in rates:
            if route != last:
                yb += 14
                svg.text(lx, yb, T('Without SFT', '跳过 SFT') if route == 'skip' else T('Full pipeline', '全流程'), cls='t-muted', size=FS_TICK)
                last = route
            yb += 13
            cls, op = ('s1', '') if route == 'skip' else ('s2', ' opacity=".75"')
            svg.text(ix0 - 8, yb, lab, anchor='end', size=FS_TICK)
            svg.mark(f'{lab[0]}: {r_:.2f} points per GPU-hour', f'<path class="bar {cls}"{op} d="{hbar(ix0, yb - 7.5, sxi(r_), 8, 2)}"/>')
            svg.text(sxi(r_) + 5, yb, f'{r_:.2f}', cls='t-strong' if r_ > 1 else '', size=FS_TICK)
    elif not narrow:
        rates = _rates()
        ix0, ix1 = sx(40), sx(53)
        top = sy(37.2)
        lx = ix0 - 96
        soft_box(svg, lx - 8, top - 14, ix1 - lx + 42, 118)
        svg.text(lx, top, T('Points gained per GPU-hour', '每卡时提分'), cls='t-strong', size=FS_TICK)
        sxi = scale(0, 1.7, ix0, ix1)
        yy = top + 6
        last = None
        for route, lab, r_ in rates:
            if route != last:
                yy += 15
                svg.text(lx, yy + 7.5, T('Without SFT', '跳过 SFT') if route == 'skip' else T('Full pipeline', '全流程'), cls='t-muted', size=FS_TICK)
                last = route
            else:
                yy += 13
            cls, op = ('s1', '') if route == 'skip' else ('s2', ' opacity=".75"')
            svg.text(ix0 - 8, yy + 7.5, lab, anchor='end', size=FS_TICK)
            svg.mark(f'{lab[0]}: {r_:.2f} points per GPU-hour', f'<path class="bar {cls}"{op} d="{hbar(ix0, yy, sxi(r_), 8, 2)}"/>')
            svg.text(sxi(r_) + 5, yy + 7.5, f'{r_:.2f}', cls='t-strong' if r_ > 1 else '', size=FS_TICK)
    return svg


# ============================================================================ round-1 merges
PLANE_NAMES = {'base': T('Base', '基座'), 'grpo_60': T('GRPO'), 'sft': T('SFT'), 'opd_40': T('OPD'), 'takeover_40': T('Scaffold-OPD'),
               'takeover_40_grpo_30': T('+ GRPO'), 'pipeline_takeover_40': T('SFT → Scaffold-OPD'), 'pipeline_grpo_30': T('Full pipeline', '全流程')}
PLANE_STEPS = [('base', 'grpo_60', 3, '5 4', -8), ('base', 'sft', 3, '', 30), ('base', 'opd_40', 2, '', 16), ('base', 'takeover_40', 1, '', 40),
               ('takeover_40', 'takeover_40_grpo_30', 3, '5 4', 10), ('pipeline_takeover_40', 'pipeline_grpo_30', 3, '5 4', 10)]


def passk_plane(W):
    """Round-1 merge: the innovative plane, tidied. The y axis is cut to 25-65 problems and the x axis to 5-40 so the
    cluster of distillation results gets 30% more room; the Scaffold-OPD arc bends further (40 px) so the
    SFT → Scaffold-OPD point no longer sits on it; the full pipeline's end is named 'Full pipeline' (it is SFT →
    Scaffold-OPD → GRPO), so 'Scaffold-OPD 62' and 'Full pipeline 53' read as the two routes' results at the same pass@1;
    every point label is the method and its count in semibold for Scaffold-OPD only."""
    narrow = W < 500
    box = (52, 70, W - 34, 322) if not narrow else (36, 92, W - 12, 352)
    H = box[3] + 46
    svg = Svg(W, H, 'Each training step as an arrow from pass@1 to problems solved within 16 samples on AIME: distillation adds solvable problems, GRPO adds reliability')
    key_row(svg, box[0], 18, [(1, T('Scaffold-OPD'), ''), (2, T('OPD'), ''), (3, T('SFT'), ''), (3, T('GRPO'), '5 4')], wrap=W - 10 if narrow else None)
    sx, sy = scale(5, 40, box[0], box[2]), scale(25, 65, box[3], box[1])
    frame(svg, box, sx, sy, [10, 20, 30, 40], [30, 40, 50, 60], str, str, xtitle=T('AIME pass@1, %', 'AIME pass@1，%'))
    svg.text(box[0], box[1] - 12, T('Problems solved within 16 samples (of 90)', '16 次采样内解出的题（共 90 道）'), cls='t-muted', size=FS_TICK)
    a = PK['aime']
    P = {k: (sx(a[k][0]), sy(a[k][-1] * N_PROB / 100)) for k in PLANE_NAMES}
    for k0, k1, idx, dash, bend in PLANE_STEPS:
        arc_arrow(svg, P[k0], P[k1], bend * (0.55 if narrow else 1), idx, dash)
    place = {'base': ('end', -8, 4), 'grpo_60': ('start', 8, 14), 'sft': ('end', -8, 4), 'opd_40': ('start', 7, 15),
             'takeover_40': ('end', -9, -5), 'takeover_40_grpo_30': ('start', 9, 4), 'pipeline_takeover_40': ('start', 8, -7),
             'pipeline_grpo_30': ('start', 9, 14)}
    for k, (px, py) in P.items():
        svg.mark(f'{PLANE_NAMES[k][0]}: pass@1 {a[k][0]:.1f}%, {solved(k)} of 90 solved within 16 samples',
                 f'<circle class="dot ink" cx="{px:.1f}" cy="{py:.1f}" r="3.4"/>')
        anc, dx, dy = place[k]
        two_part(svg, px + dx, py + dy, PLANE_NAMES[k], str(solved(k)), anchor=anc, cls_name='t-strong' if k == 'takeover_40' else '')
    return svg


def compute_m1(W):
    """Round-1 merge: the aesthetic version, fixed. The inset names each route on its own muted line above the route's
    rows (the round-1 group names sat on the rows' baseline and ran into them); the bracket gives '+3.2' and, under
    it in muted text, '2/3 the GPU-hours', the second half of the comparison; on phones both routes' end labels sit
    above-left of their points ('+ GRPO 49.7', '+ GRPO 46.6'), clear of the Scaffold-OPD label."""
    return compute_r1(W, inset='rows', bracket2=True, phone_above=True)


LIVE = {'opd-compute': compute_live}
BASE = {'opd-passk': passk_base, 'opd-compute': compute_base}
AES = {'opd-passk': passk_aes, 'opd-compute': compute_r1}
INNO = {'opd-passk': passk_inno, 'opd-compute': lambda W: compute_r1(W, ledger=True, spans=True)}
MERGED = {'opd-passk': passk_plane, 'opd-compute': compute_m1}
NOTES = {
    'opd-passk': 'Pick: innovative, tidied. The plane (x = pass@1, y = problems solved within 16 samples) says the section in one '
                 'picture: distillation arrows climb (new problems: 28 → 51 / 53 / 62), GRPO arrows run right (28 → 33 from the '
                 'base) or right and down after distillation (62 → 59, 55 → 53), and Scaffold-OPD 62 sits straight above the full '
                 'pipeline 53 at the same pass@1. The aesthetic two-panel version is complete (curves plus gains ± SE) but asks the '
                 'reader to decode dot vs ring and two axes. Merge: y cut to 25-65 and x to 5-40 (more room for the cluster), the '
                 'Scaffold-OPD arc bent further so the SFT → Scaffold-OPD point is off it, the pipeline end named "Full pipeline".',
    'opd-compute': 'Pick: aesthetic, fixed. The innovative ledger (cost bars under the axis) repeats what the x axis already shows '
                   'and its second span ran into the first; the per-GPU-hour inset adds information the plot does not have. Merge: '
                   'the inset names each route on its own line (the group names had run into the row labels), the bracket adds '
                   '"2/3 the GPU-hours" under "+3.2", and on phones the pipeline end label moves above-left of its point.',
}
