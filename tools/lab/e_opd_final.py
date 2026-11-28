"""The two Scaffold-OPD charts of the 11-28 cycle (e_opd1.py, e_opd2.py, e_opd3.py): FINAL = {name: function(W)} and
TABLES = {name: function() -> the data table shown under the chart}.

opd-passk   new: each training stage as an arrow from AIME pass@1 to problems solved within 16 samples (of 90).
opd-compute replaces d_final's opd-compute: the GPU-hour chart with the route that skips SFT (Scaffold-OPD, then the
            same GRPO on failures as the full pipeline); its table replaces figures.opd_compute_table.

To use them in tools/figures.py, after the d_final block:

    import e_opd_final
    for _name, _fn in e_opd_final.FINAL.items():
        FIGS[_name] = (_fn, e_opd_final.TABLES[_name])

and add 'opd-passk' to make_figures.PAGES['projects/scaffold-opd.html'] (with a <!-- fig:opd-passk --> marker pair on
the page). The modules import only d_kit at module level, so figures.py can import this at its end.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
for _p in (str(HERE.parent), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from figlib import OPD, T, bi, data_table  # noqa: E402
import e_opd1 as E1  # noqa: E402
import e_opd3  # noqa: E402

FINAL = dict(e_opd3.MERGED)


def opd_passk_table():
    """AIME pass@1 / 4 / 16 and problems solved within 16 samples, for every model in the chart."""
    pk = OPD['passk']
    rows_ = [('base', T('Base (Qwen3-1.7B)', '基座（Qwen3-1.7B）')),
             ('grpo_60', T('GRPO, 60 steps', 'GRPO，60 步')),
             ('sft', T('SFT, 1 epoch', 'SFT，1 轮')),
             ('opd_40', T('OPD, 40 steps', 'OPD，40 步')),
             ('takeover_40', T('Scaffold-OPD, 40 steps', 'Scaffold-OPD，40 步')),
             ('takeover_40_grpo_30', T('Scaffold-OPD → GRPO on failures, 30 steps', 'Scaffold-OPD → 错题回流 GRPO，30 步')),
             ('pipeline_takeover_40', T('SFT → Scaffold-OPD', 'SFT → Scaffold-OPD')),
             ('pipeline_grpo_30', T('Full pipeline: SFT → Scaffold-OPD → GRPO on failures', '全流程：SFT → Scaffold-OPD → 错题回流 GRPO'))]
    i1, i4, i16 = pk['k'].index(1), pk['k'].index(4), pk['k'].index(16)
    rows = []
    for key, lab in rows_:
        a = pk['aime'][key]
        s = pk['solved16'][key]
        rows.append([bi(lab), f'{a[i1]:.2f}', f'{a[i4]:.2f}', f'{a[i16]:.2f}', f'{s:.1f}' if key == 'base' else f'{s:.0f}'])
    return data_table([bi(T('Model', '模型')), 'pass@1', 'pass@4', 'pass@16',
                       bi(T('Solved within 16 samples (of 90)', '16 次内解出（共 90 道）'))], rows,
                      summary=T('Data (AIME 2024–26, %)', '数据（AIME 2024–26，%）'))


def opd_compute_table():
    """Both routes: cumulative training GPU-hours, the 4-benchmark average, and the points gained per GPU-hour of the
    stage (the inset). Cumulative GPU-hours add the stages as rounded (the pipeline's unrounded total is 52.4)."""
    g, p = OPD['gpu_hours'], OPD['pipeline_avg4']
    s = OPD['skip_sft']['avg4']
    c1 = g['pipeline']['sft_incl_teacher_data']
    c2 = c1 + g['pipeline']['takeover_40']
    c3 = c2 + g['pipeline']['grpo_30']
    rate = {r[1][0] + r[0]: r[2] for r in E1._rates()}
    full, skip = T('Full pipeline', '全流程'), T('Without SFT', '跳过 SFT')
    rows = [[bi(T('Base', '基座')), '0', f'{p["base"]:.1f}', '—'],
            [bi(T(f'{full[0]} · + SFT (incl. teacher solutions)', f'{full[1]} · + SFT（含老师解答生成）')), f'{c1:.1f}', f'{p["sft"]:.1f}', f'{rate["+ SFTfull"]:.2f}'],
            [bi(T(f'{full[0]} · + Scaffold-OPD, 40 steps', f'{full[1]} · + Scaffold-OPD，40 步')), f'{c2:.1f}', f'{p["takeover_40"]:.1f}', f'{rate["+ Scaffold-OPDfull"]:.2f}'],
            [bi(T(f'{full[0]} · + GRPO on failures, 30 steps', f'{full[1]} · + 错题回流 GRPO，30 步')), f'{c3:.1f}', f'{p["grpo_30"]:.1f}', f'{rate["+ GRPOfull"]:.2f}'],
            [bi(T(f'{skip[0]} · Scaffold-OPD, 40 steps', f'{skip[1]} · Scaffold-OPD，40 步')), f'{g["skip_sft"]["takeover_40"]:.1f}', f'{s["takeover_40"]:.1f}', f'{rate["Scaffold-OPDskip"]:.2f}'],
            [bi(T(f'{skip[0]} · + GRPO on failures, 30 steps', f'{skip[1]} · + 错题回流 GRPO，30 步')), f'{g["skip_sft"]["total"]:.1f}', f'{s["grpo_30"]:.1f}', f'{rate["+ GRPOskip"]:.2f}']]
    return data_table([bi(T('Route', '路线')), bi(T('Cumulative GPU-h', '累计卡时')), bi(T('Average', '平均')),
                       bi(T('Points per GPU-h (stage)', '每卡时提分（该阶段）'))], rows)


TABLES = {'opd-passk': opd_passk_table, 'opd-compute': opd_compute_table}

# Captions (Chinese first, English translated from it), for the page's <figcaption>.
CAPTIONS = {
    'opd-passk': (
        'AIME 2024–26, 90 problems, 16 samples per problem (the base model 32). x: pass@1; y: problems solved at least once '
        'in 16 samples (pass@16 × 90). Each arrow is one training stage, coloured by method, GRPO dashed. From the base, '
        'SFT, OPD and Scaffold-OPD raise the problems solved from 28 to 51–62, GRPO only to 33; GRPO after distillation '
        'moves down and to the right both times: higher pass@1, fewer problems solved. The full pipeline (SFT → '
        'Scaffold-OPD → GRPO) matches Scaffold-OPD alone at pass@1 and solves 9 fewer problems. Scaffold-OPD here is the '
        'run without the concluding trigger, as in the budget analysis and the pipeline.',
        'AIME 2024–26 共 90 题，每题采样 16 次（基座 32 次）。横轴是 pass@1；纵轴是 16 次采样内至少答对一次的题数（pass@16 × 90）。'
        '每个箭头是一段训练，颜色对应方法，GRPO 为虚线。从基座出发，SFT、OPD、Scaffold-OPD 把能解出的题从 28 道提到 51–62 道，'
        'GRPO 只到 33 道；蒸馏之后再做 GRPO，两次都向右下方移动：pass@1 更高，能解出的题更少。全流程（SFT → Scaffold-OPD → GRPO）'
        '与直接做 Scaffold-OPD 的 pass@1 相同，能解出的题少 9 道。这里的 Scaffold-OPD 是关闭收尾触发的那次训练，与预算分析和全流程相同。'),
    'opd-compute': (
        '4-benchmark average against cumulative training GPU-hours (2 × A100). Skipping SFT, Scaffold-OPD from the base '
        'followed by the same GRPO on failures ends at 49.7, 3.2 above the full pipeline (SFT → Scaffold-OPD → GRPO on '
        'failures) with about 2/3 of its GPU-hours; Scaffold-OPD alone already matches the full pipeline with about 1/4 of '
        'its GPU-hours. Inset: points gained per GPU-hour in each stage.',
        '4 项平均分与累计训练卡时（2 张 A100）。跳过 SFT、从基座直接做 Scaffold-OPD 再接同样的错题回流 GRPO，最终 49.7，'
        '比全流程（SFT → Scaffold-OPD → 错题回流 GRPO）高 3.2，卡时约为全流程的 2/3；只做 Scaffold-OPD 时已与全流程持平，'
        '卡时约为其 1/4。右下小图：每个阶段每卡时带来的提分。'),
}
