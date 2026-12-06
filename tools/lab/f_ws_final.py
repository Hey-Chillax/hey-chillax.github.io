"""The WebShop figures of the StepCredit-RL page, final drawings and data tables (2026-12-06):
FINAL maps a figure name to its drawing function, TABLES to its data-table function, CAPTIONS to its caption T(en, zh).

Six rounds in f_ws1.py ... f_ws6.py, three more in f_ws7.py ... f_ws9.py (12-06 second batch: less "AI feel") and
three more in f_ws10.py ... f_ws12.py (third batch: consistency with the page's other figures, phones, final check),
each base, aesthetic, innovative, merge (NOTES give the picks), shown side by side by f_ws_rounds.py. The finals are
round 12's merge. Data: tools/data/webshop.json, built by
Agent-R1/notes/data/resume_experiments/webshop_homepage_json.py and checked against resume-experiments-report.md
section 12.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
for _p in (str(HERE.parent), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from figlib import T, bi  # noqa: E402
import f_ws12  # noqa: E402
from f_ws_kit import BUY, CURVES, NAME, SEL, late, val_pts, window  # noqa: E402

FINAL = dict(f_ws12.MERGED)


def _table(head, rows):
    th = ''.join(f'<th>{h}</th>' for h in head)
    body = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def curves_table():
    """Validation success at every validation, with the mean of steps 160-200; then the training rollouts' picking in
    steps 1-20 and 151-200."""
    head1 = [bi(T('Step', '步'))] + [bi(NAME[r]) for r in CURVES]
    pts = {r: dict(val_pts(r)) for r in CURVES}
    rows1 = [[str(s)] + [f'{pts[r][s]:.1f}' for r in CURVES] for s in sorted(pts['gigpo'])]
    rows1.append([bi(T('Mean, steps 160–200', '第 160–200 步均值'))] + [f'{late(r):.1f}' for r in CURVES])
    head2 = [bi(T('Training rollouts, %', '训练 rollout，%'))] + [bi(NAME[r]) for r in CURVES]
    rows2 = []
    for col, lab in (('first_rank1', T('Opens the top result first', '先打开第 1 条结果')),
                     ('used_back', T('Goes back to the search results', '退回搜索结果'))):
        for lo, hi in ((1, 20), (151, 200)):
            rows2.append([bi(T(f'{lab[0]}, steps {lo}–{hi}', f'{lab[1]}，第 {lo}–{hi} 步'))] + [f'{window(r, col, lo, hi):.1f}' for r in CURVES])
    return f'<details class="fig-data"><summary>{bi(T("Data", "数据"))}</summary>' + _table(head1, rows1) + _table(head2, rows2) + '</details>'


def bars_table():
    order = ('base', 'grpo', 'gigpo', 'gigpo_score', 'sft', 'sft_gigpo')
    name = {'base': T('Base model', '基座模型'), 'grpo': T('GRPO'), 'gigpo': T('StepCredit-RL'),
            'gigpo_score': T('StepCredit-RL, partial credit', 'StepCredit-RL，按完成度给分'),
            'sft': T('After expert SFT', '专家 SFT 后'), 'sft_gigpo': T('Expert SFT → StepCredit-RL', '专家 SFT → StepCredit-RL')}
    head = [bi(T('Setting', '设定')), bi(T('Validation', '验证')), bi(T('Success', '成功')),
            bi(T('Wrong product, full match on page 1', '买错，第一页有完全符合的')), bi(T('Other wrong purchases', '其他买错')),
            bi(T('No purchase', '没下单')), bi(T('Bought', '下单')), bi(T('Correct buys', '其中买对'))]
    rows = []
    for k in order:
        d, b = SEL[k], BUY[k]
        win = T('step 0', '第 0 步') if b['window'] == 'step 0' else T('steps 160–200', '第 160–200 步')
        rows.append([bi(name[k]), bi(win), f'{d["success"]:.1f}', f'{d["wrong_product_match_on_page1"]:.1f}',
                     f'{d["right_product_wrong_options"] + d["no_match_on_page1"]:.1f}', f'{d["no_purchase"]:.1f}',
                     f'{b["bought"]:.1f}', f'{b["precision"]:.1f}'])
    return f'<details class="fig-data"><summary>{bi(T("Data", "数据"))}</summary>' + _table(head, rows) + '</details>'


TABLES = {'scr-webshop': curves_table, 'scr-webshop-buy': bars_table}

# Captions (Chinese written first, English translated from it), for the <figcaption> elements on projects/stepcredit-rl.html.
CAPTIONS = {
    'scr-webshop': T(
        'WebShop, 500 test goals, greedy decoding every 10 steps. (a) Validation success of StepCredit-RL and GRPO trained from '
        'the base model, and of StepCredit-RL trained after expert SFT (its step 0 is the SFT checkpoint). The grey band marks '
        'steps 160–200, and the key in its lower right gives the mean of those five validations. The dashed lines come from '
        'StepCredit-RL\'s first search results pages: the top result fully matches the instruction in 54% of the episodes, and '
        'some result of the first ten in 84%. (b) Share of training rollouts that open the top result first and that go back to '
        'the search results, steps 1–20 (hollow) against steps 151–200 (filled); both values are listed at the right.',
        'WebShop，500 个测试目标，每 10 步贪心解码验证一次。(a) 从基座训练的 StepCredit-RL、GRPO，以及专家 SFT 后再训练的 '
        'StepCredit-RL（第 0 步即 SFT 后的模型）的验证成功率；灰色区间为第 160–200 步，右下角是这 5 次验证的均值。两条虚线来自 '
        'StepCredit-RL 第一次搜索的结果页：第 1 条完全符合指令的占 54%，前 10 条中有完全符合商品的占 84%。(b) 训练 rollout 中先打开'
        '第 1 条结果、退回搜索结果的比例，第 1–20 步（空心）对第 151–200 步（实心），右侧列出两个数值。'),
    'scr-webshop-buy': T(
        'Outcome of the validation episodes, steps 160–200 (base model and expert SFT: step 0), as a share of all episodes: '
        'success; a wrong product although a fully matching one was among the first ten results; other wrong purchases; no '
        'purchase within 15 steps. The two columns at the right give the share of episodes that end with a purchase and the '
        'share of those purchases that are correct; success is their product. The scale under the bars marks 0, 50 and 100%.',
        '验证局的结局，第 160–200 步（基座和专家 SFT 后为第 0 步），占全部局的比例：成功；买错商品，但第一次搜索的前 10 条中有完全'
        '符合的；其他买错；15 步内没有下单。右侧两列是下单的局所占比例，以及其中买对的比例，成功率等于两者的乘积；条形下方是 0、50%、100% 的刻度。'),
}
