"""Chart cycle 3 for the Scaffold-OPD page (2026-11-28), round 3, the last. BASE = round 2's merges (e_opd2.MERGED).

AES    = polish of the base (see each function's docstring).
INNO   = a new idea per chart.
MERGED = the finals (e_opd_final.FINAL); NOTES give the reasons.
"""
from d_kit import FS_TICK, OPD, Svg, T, bracket, frame, hbar, hits, path_line, ring, scale, soft_box, span
import e_opd1 as E1
import e_opd2 as E2
from e_opd1 import CURVES, K, LK, N_PROB, PK, PLANE_NAMES, curve, key_row, r1f, solved, two_part

BASE = dict(E2.MERGED)

# the arrows of the plane: from, to, series, dash, bend (px to the left of travel). Round 3 bends the Scaffold-OPD arc
# a little more (48) and flattens the full pipeline's GRPO arrow (4), so 'SFT → Scaffold-OPD 55' has room between them.
STEPS3 = [('base', 'grpo_60', 3, '5 4', -8), ('base', 'sft', 3, '', 30), ('base', 'opd_40', 2, '', 16), ('base', 'takeover_40', 1, '', 48),
          ('takeover_40', 'takeover_40_grpo_30', 3, '5 4', 10), ('pipeline_takeover_40', 'pipeline_grpo_30', 3, '5 4', 4)]


# ============================================================================ opd-passk
def plane3(W, inset=False):
    """Round-2 merge, polished: the y title names the benchmark ('AIME problems solved within 16 samples (of 90)', as
    the x title does); the base, where four arrows start, is a ring rather than a dot, so the start reads as a start;
    the Scaffold-OPD arc bends a little more and the full pipeline's GRPO arrow a little less, which gives the label
    'SFT → Scaffold-OPD 55' clear space between them (it touched both). inset=True (innovative): the empty lower right
    holds the familiar view as a small inset, AIME pass@k from k = 1 to 16 for the five runs from the base, so a
    reader who thinks in pass@k curves sees the same story: the GRPO curve runs parallel to the base, the
    distillation curves fan out."""
    narrow = W < 500
    box = (52, 70, W - 34, 322) if not narrow else (36, 78, W - 12, 338)     # phones: the key fits one row, so no room kept for a second
    H = box[3] + 46
    svg = Svg(W, H, 'Each training step as an arrow from pass@1 to problems solved within 16 samples on AIME: distillation adds solvable problems, GRPO adds reliability')
    key_row(svg, box[0], 18, [(1, T('Scaffold-OPD'), ''), (2, T('OPD'), ''), (3, T('SFT'), ''), (3, T('GRPO'), '5 4')], wrap=W - 10 if narrow else None)
    xmax = 45 if narrow else 40
    sx, sy = scale(5, xmax, box[0], box[2]), scale(25, 65, box[3], box[1])
    frame(svg, box, sx, sy, [10, 20, 30, 40], [30, 40, 50, 60], str, str, xtitle=T('AIME pass@1, %', 'AIME pass@1，%'))
    svg.text(box[0], box[1] - 12, T('AIME problems solved within 16 samples (of 90)', '16 次采样内解出的 AIME 题（共 90 道）'), cls='t-muted', size=FS_TICK)
    a = PK['aime']
    P = {k: (sx(a[k][0]), sy(a[k][-1] * N_PROB / 100)) for k in PLANE_NAMES}
    if inset and not narrow:
        _passk_inset(svg, (sx(27.4), sy(45.2), sx(39.6), sy(27.6)))
    for k0, k1, idx, dash, bend in STEPS3:
        E2.arrow_to(svg, P[k0], P[k1], bend * (0.55 if narrow else 1), idx, dash, stop=7.5 if k0 == 'base' else 6.5)
    place = {'base': ('end', -9, 4), 'grpo_60': ('start', 8, 14), 'sft': ('end', -8, 4), 'opd_40': ('start', 7, 15),
             'takeover_40': ('end', -9, -5), 'takeover_40_grpo_30': ('start', 9, 4), 'pipeline_takeover_40': ('start', 8, -6),
             'pipeline_grpo_30': ('start', 9, 14)}
    for k, (px, py) in P.items():
        tip = f'{PLANE_NAMES[k][0]}: pass@1 {a[k][0]:.1f}%, {solved(k)} of 90 solved within 16 samples'
        if k == 'base':
            svg.mark(tip, ring(px, py, 3.6, 1.8, 'ink'))
        else:
            svg.mark(tip, f'<circle class="dot ink" cx="{px:.1f}" cy="{py:.1f}" r="3.4"/>')
        anc, dx, dy = place[k]
        two_part(svg, px + dx, py + dy, PLANE_NAMES[k], str(solved(k)), anchor=anc, cls_name='t-strong' if k == 'takeover_40' else '')
    return svg


def _passk_inset(svg, box):
    """Small AIME pass@k chart (k = 1 … 16, log scale) for the five runs trained from the base, on a background box."""
    x0, y0, x1, y1 = box
    soft_box(svg, x0 - 34, y0 - 22, x1 - x0 + 44, y1 - y0 + 44)
    svg.text(x0 - 26, y0 - 8, T('AIME pass@k, %', 'AIME pass@k，%'), cls='t-strong', size=FS_TICK)
    sxi, syi = scale(0, 4, x0, x1), scale(0, 80, y1, y0)
    frame(svg, (x0, y0, x1, y1), sxi, syi, LK, [0, 40, 80], lambda v: str(K[v]), str)
    for key, lab, idx, dash in reversed(CURVES):
        path_line(svg, curve(key), sxi, syi, idx, width=1.6, extra=f'stroke-dasharray="{dash}"' if dash else '')
    svg.text(x1, y1 + 30, T('k', 'k'), cls='t-muted', anchor='end', size=FS_TICK)


# ============================================================================ opd-compute
def compute3(W, polish=True, ledger=False):
    """Round-2 merge, polished: the bracket's two lines ('+3.2', '2/3 the GPU-hours') are centred on the bracket as a
    block instead of hanging below it; the inset sits 4 px lower, so there is more air under '+ Scaffold-OPD 42.6'; the
    inset's route names line up with its title. ledger=True (innovative): the inset is replaced by a two-row cost
    ledger under the axis, one bar per route on the plot's own GPU-hour scale, segmented by stage, totals 35.6 and
    52.4 at the bar ends; the bracket stays, the ≈ 4× span stays."""
    full, skip = E1._compute_pts()
    narrow = W < 500
    base_h = 340 if not narrow else 370
    H = base_h + (58 if ledger else 0)
    box = (46, 52, W - (52 if narrow else 118), base_h - 44)
    svg = Svg(W, H, 'Score against cumulative training GPU-hours: the full pipeline, and Scaffold-OPD without SFT followed by the same GRPO on failures'
              + (', with the GPU-hours of each stage' if ledger else ', and the points gained per GPU-hour of each stage'))
    from d_kit import key_lines
    key_lines(svg, box[0], 16, [(2, T('Full pipeline', '全流程')), (1, T('Without SFT', '跳过 SFT'))])
    sx, sy = scale(0, 56, box[0], box[2]), scale(20, 55, box[3], box[1])
    frame(svg, box, sx, sy, [0, 10, 20, 30, 40, 50], [20, 30, 40, 50], xtitle=None if ledger else T('Cumulative training GPU-hours (2 × A100)', '累计训练卡时（2 × A100）'))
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
            else:
                two_part(svg, sx(x) - 8, sy(y) - 8, lab, f'{y:.1f}', anchor='end')
        else:
            two_part(svg, sx(x) + 6, sy(y) + 17, lab, f'{y:.1f}')
    svg.mark(f'Scaffold-OPD: {alone[1]:.2f} after {alone[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(alone[0]):.1f}" cy="{sy(alone[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(alone[0]) + 9, sy(alone[1]) + 16, T('Scaffold-OPD'), f'{alone[1]:.1f}', cls_name='t-strong')
    svg.mark(f'+ GRPO on failures: {end[1]:.2f} after {end[0]:.1f} GPU-hours', f'<circle class="dot s1" cx="{sx(end[0]):.1f}" cy="{sy(end[1]):.1f}" r="4.5"/>')
    two_part(svg, sx(end[0]) - 8, sy(end[1]) - 9, T('+ GRPO on failures', '+ 错题回流 GRPO') if not narrow else T('+ GRPO'), f'{end[1]:.1f}', anchor='end', cls_name='t-strong')
    gain = r1f(end[1] - full[-1][1], True)
    xb = box[2] + 10
    svg.line(sx(end[0]) + 6, sy(end[1]), xb - 6, sy(end[1]), 'leader', 'stroke-dasharray="2 3"')
    bracket(svg, xb, sy(end[1]), sy(full[-1][1]))
    ym = (sy(end[1]) + sy(full[-1][1])) / 2
    if narrow:
        svg.text(xb + 6, ym + 4.2, gain, cls='t-strong', size=12)
        svg.text(W - 4, ym + 20, T('2/3 GPU-h', '卡时 2/3'), cls='t-muted', anchor='end', size=FS_TICK)
    elif polish:
        svg.text(xb + 6, ym - 2, gain, cls='t-strong', size=12)
        svg.text(xb + 6, ym + 12, T('2/3 the GPU-hours', '卡时为 2/3'), cls='t-muted', size=FS_TICK)
    else:
        svg.text(xb + 6, ym + 4.2, gain, cls='t-strong', size=12)
        svg.text(xb + 6, ym + 19.2, T('2/3 the GPU-hours', '卡时为 2/3'), cls='t-muted', size=FS_TICK)
    if ledger:
        g = OPD['gpu_hours']
        yl = box[3] + 24
        rows_ = [(T('Without SFT', '跳过 SFT'), 's1', [(T('Scaffold-OPD'), g['skip_sft']['takeover_40']), (T('GRPO'), g['skip_sft']['grpo_30'])], g['skip_sft']['total']),
                 (T('Full pipeline', '全流程'), 's2', [(T('SFT'), g['pipeline']['sft_incl_teacher_data']), (T('Scaffold-OPD'), g['pipeline']['takeover_40']),
                                                     (T('GRPO'), g['pipeline']['grpo_30'])], g['pipeline']['total'])]
        for j, (name, cls, segs, total) in enumerate(rows_):
            yy = yl + j * 16
            x_ = 0
            for k, (lab, h) in enumerate(segs):
                op = ('', ' opacity=".62"', ' opacity=".38"')[k]
                svg.mark(f'{name[0]}, {lab[0]}: {h:.1f} GPU-hours', f'<rect x="{sx(x_) + (1 if k else 0):.1f}" y="{yy:.1f}" width="{sx(x_ + h) - sx(x_) - (1 if k else 0):.1f}" height="9" rx="2" class="{cls}"{op}/>')
                x_ += h
            svg.text(sx(x_) + 6, yy + 8.5, f'{total:.1f}', cls='t-strong' if j == 0 else '', size=FS_TICK)
        svg.text((box[0] + box[2]) / 2, H - 8, T('Cumulative training GPU-hours (2 × A100); bars: GPU-hours of each stage', '累计训练卡时（2 × A100）；条形为各阶段卡时'),
                 cls='t-muted', anchor='middle', size=FS_TICK)
        return svg
    if not narrow:
        rates = E1._rates()
        ix0, ix1 = sx(40), sx(53)
        top = sy(37.2) + (4 if polish else 0)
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


AES = {'opd-passk': plane3, 'opd-compute': compute3}
INNO = {'opd-passk': lambda W: plane3(W, inset=True), 'opd-compute': lambda W: compute3(W, ledger=True)}
MERGED = {'opd-passk': plane3, 'opd-compute': compute3}
NOTES = {
    'opd-passk': 'Final: aesthetic. The y title names AIME, the base is a ring (four arrows start there), and "SFT → Scaffold-OPD 55" '
                 'has room between the Scaffold-OPD arc and its own GRPO arrow. The innovative inset (pass@k curves in the empty '
                 'lower right) needed its own axes, ran into the x axis labels and "OPD 51", and repeats the plane in a second '
                 'encoding; the page keeps one picture per claim.',
    'opd-compute': 'Final: aesthetic ("+3.2" and "2/3 the GPU-hours" centred on the bracket as one block, the inset 4 px lower). '
                   'The innovative ledger (stage bars under the axis) only repeats the x positions of the points and drops the '
                   'per-GPU-hour rates, the one thing the plot itself does not show.',
}
