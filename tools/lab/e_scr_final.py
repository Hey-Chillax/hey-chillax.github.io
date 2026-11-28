"""scr-noop, the final drawing and its data table (2026-11-28): FINAL = {name: function(W)}, TABLES = {name: function()}.

Three rounds in e_scr1.py, e_scr2.py, e_scr3.py (each: base, aesthetic, innovative, merge; NOTES give the picks), shown
side by side by e_scr_rounds.py. The final is round 3's merge. Data: tools/data/alfworld_noop.json, built from
Agent-R1/notes/data/resume_experiments and checked against resume-experiments-report.md section 9.

tools/figures.py can take these like d_final.FINAL / TABLES:
    import e_scr_final
    FIGS['scr-noop'] = (e_scr_final.FINAL['scr-noop'], e_scr_final.TABLES['scr-noop'])
and tools/make_figures.py lists 'scr-noop' under projects/stepcredit-rl.html.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
for _p in (str(HERE.parent), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from figlib import T, bi  # noqa: E402
import e_scr3  # noqa: E402
from e_scr1 import DATA, NAME, ORDER, mean10  # noqa: E402

FINAL = dict(e_scr3.MERGED)


def _table(head, rows):
    th = ''.join(f'<th>{h}</th>' for h in head)
    body = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def scr_noop_table():
    """Two tables under one 'Data' toggle: validation success at every validation with the 10-validation mean, and the
    no-op share of the training rollouts by window with the first step below 1 %."""
    v = DATA['val']
    head1 = [bi(T('Step', '步'))] + [bi(T(f'{NAME[r][0]} (seen / unseen)', f'{NAME[r][1]}（seen / unseen）')) for r in ORDER]
    rows1 = [[str(s)] + [f'{v[r]["seen"][i]:.1f} / {v[r]["unseen"][i]:.1f}' for r in ORDER] for i, s in enumerate(v['gigpo']['step'])]
    rows1.append([bi(T('Mean, steps 10–100', '第 10–100 步均值'))] + [f'{mean10(r, "seen"):.1f} / {mean10(r, "unseen"):.1f}' for r in ORDER])
    w, fb = DATA['windows'], DATA['first_below']
    head2 = [bi(T('Training steps', '训练步')) + ' · ' + bi(T('no-op share, %', '空转占比 %'))] + [bi(NAME[r]) for r in ORDER]
    rows2 = [[k.replace('-', '–')] + [f'{w[r][k]:.1f}' for r in ORDER] for k in w['gigpo']]
    rows2.append([bi(T('First step below 1%', '首次低于 1% 的步'))] + [str(fb[r]['1']) if fb[r]['1'] else bi(T('not by step 100', '100 步内未低于')) for r in ORDER])
    return (f'<details class="fig-data"><summary>{bi(T("Data", "数据"))}</summary>' + _table(head1, rows1) + _table(head2, rows2) + '</details>')


TABLES = {'scr-noop': scr_noop_table}

# Caption (Chinese first, English translated from it), for the <figcaption> on projects/stepcredit-rl.html:
CAPTION = T(
    'The loop penalty, observation memory and StepCredit-RL, each trained for 100 RL steps from the base model and one '
    'change apart. (a, b) Validation success on seen and unseen games (greedy decoding, every 10 steps); the key at the '
    'top left gives the mean of the 10 validations from step 10 to 100. (c) Share of no-op actions among the executed '
    'actions in the training rollouts, as a centred 9-step moving average; the dotted line marks step 76, where the loop '
    'penalty first falls below 1%. StepCredit-RL ran for 200 steps, of which the first 100 are drawn, and first falls '
    'below 1% at step 159. (d) Two-object tasks at step 100, one square per game, filled when solved.',
    '循环惩罚、观察记忆与 StepCredit-RL：三者都从基座训练 100 步 RL，只差一处改动。(a)(b) seen、unseen 游戏的验证成功率'
    '（贪心解码，每 10 步一次），左上角是第 10–100 步 10 次验证的均值。(c) 训练 rollout 中空转动作占已执行动作的比例，'
    '9 步居中滑动平均；虚线标出第 76 步，循环惩罚在这一步首次低于 1%。StepCredit-RL 共训练 200 步，图中画前 100 步，'
    '它在第 159 步首次低于 1%。(d) 第 100 步的双物体任务，每格一局，实心为解出。')
