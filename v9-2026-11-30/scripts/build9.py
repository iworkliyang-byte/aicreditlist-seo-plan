# v9：在 v8 s1 上套用用户 t210u 批准的哥飞 v8 三处改动。只读 v8，只写本目录。
# 本轮不做任何付费 KD / 搜索量 / SERP 查询；只写入哥飞 v8 复核已给出的实测数字。
import pandas as pd, numpy as np, warnings
warnings.filterwarnings('ignore')
V8 = '/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-build-2026-11-30/'
S = pd.read_pickle(V8 + 's1.pkl')
w, pages, CHAN = S['w'].copy(), dict(S['pages']), dict(S['CHAN'])

GEMINI_KEEP = {'CH-Google Gemini', 'P-Gemini API / AI Studio'}

# 哥飞 v8 复核实测：最新一月（月均口径仍用表内 us，不覆盖）
LATEST_V9 = {
    'canva pro price': 6600,
    'canva pro free trial': 1600,          # 已在 v8 写入，再确认
    'google ai studio free tier': 1600,
    'grok price': 8100,
    'claude price': 49500,
    'claude coding pricing': 22200,
    'claude api price': 5400,
    'google ai pricing': 1600,             # 已在 v8 写入，再确认
    'github copilot price': 5400,
}
# 哥飞 v8 实测 KD（哥飞版 KD，不是预筛难度，可以写入 KD用值）
KD_V9 = {
    'google flow free': 92.6,
}

if '最新一月' not in w.columns:
    w['最新一月'] = np.nan
w.loc[w['关键词'].isin(LATEST_V9), '最新一月'] = w.loc[w['关键词'].isin(LATEST_V9), '关键词'].map(LATEST_V9)
for kw, kd in KD_V9.items():
    w.loc[w['关键词'].eq(kw), 'KD用值'] = kd

w['v9处理'] = w.get('v8处理', pd.Series('', index=w.index)).fillna('')

def append_note(mask, text, col='意图备注'):
    cur = w.loc[mask, col].fillna('')
    w.loc[mask, col] = cur.map(lambda s: text if s == '' else (s if text in str(s) else str(s) + '；' + text))

m = w['关键词'].eq('canva pro price')
append_note(m, '哥飞 v8：改为 Canva 频道主打词（14,800 / 最新一月 6,600 / KD 23.2，A档）；比 canva pro free trial 现在的量高约 4 倍')
w.loc[m, 'v9处理'] = '哥飞 v8：升为 Canva 频道主打词；最新一月 6,600，趋势 −34%；KD 23.2（v8 已有，本轮沿用）'

m = w['关键词'].eq('canva pro free trial')
append_note(m, '哥飞 v8：不再作频道主打词，降为页内 H2，继续收长尾（最新一月 1,600，趋势 −52%）')
w.loc[m, 'v9处理'] = '哥飞 v8：降为页内 H2，不再作主打词'

m = w['关键词'].eq('google flow free')
append_note(m, '哥飞 v8 实测 KD 92.6（极难）；前六含 flow.google.com（DR 100）、labs.google（DR 82）；否掉独立 URL，保留为频道段落')
w.loc[m, 'v9处理'] = '哥飞 v8 实测 KD 92.6，否掉独立 URL'

m = w['关键词'].eq('google ai studio free tier')
append_note(m, '哥飞 v8：最新一月 1,600，趋势 −74%；26-05~07 曾到 18,100，月均 5,400 被爆量拉高，判断分量用 1,600，表内月均不覆盖')
w.loc[m, 'v9处理'] = '哥飞 v8：判断分量用最新一月 1,600（月均 5,400 保留）'

m = w['关键词'].eq('grok price')
append_note(m, '哥飞 v8 确认：量 5,400、最新一月 8,100、趋势 +70%；KD 0 确认；前 6 名里 4 个是 .lol/.info 弱站，上线后盯点击率')
w.loc[m, 'v9处理'] = '哥飞 v8 确认量与 KD 0；最新一月 8,100，+70%'

for kw, note, tag in [
    ('claude price', '哥飞 v8：与 claude pricing 同组；最新一月 49,500；与 claude coding pricing、claude api price 是三份不同的量，不是同一归组拆页。前十网址重合度仍待验证。', '哥飞 v8：量独立确认；前十重合度待验证'),
    ('claude coding pricing', '哥飞 v8：与 claude code pricing 同组，独立一组；最新一月 22,200（月均 33,100 波动大）。与 claude price / claude api price 前十重合度待验证。', '哥飞 v8：量独立确认；前十重合度待验证'),
    ('claude api price', '哥飞 v8：独立一组；最新一月 5,400，API 侧在腰斩。与另外两个 Claude 主打词的前十重合度待验证。', '哥飞 v8：量独立确认；前十重合度待验证'),
    ('google ai pricing', '哥飞 v8：与 google ai studio free tier 的前十网址重合度待验证；重合度高则把 AI Studio 并入本频道页做段落。', '哥飞 v8：与 AI Studio 页前十重合度待验证'),
]:
    append_note(w['关键词'].eq(kw), note)
    w.loc[w['关键词'].eq(kw), 'v9处理'] = tag

# Gemini 家族：明确定为 2 个独立 URL（v8 已是 2 页；本轮写死，不补第 3 页）
for pid, p in list(pages.items()):
    if p.get('产品家族') == 'Google Gemini' and pid not in GEMINI_KEEP:
        p['独立URL'] = False
        p['承载页'] = 'CH-Google Gemini'
        if pid == 'P-Google Flow':
            p['v9变动'] = '哥飞 v8 实测 google flow free KD 92.6（极难），否掉独立 URL；保留为频道段落'
        else:
            p['v9变动'] = p.get('v8变动', '') or '降为段落（Gemini 家族定为 2 个独立 URL，其余保持段落）'
        p['v8变动'] = p.get('v8变动', '')
    else:
        p.setdefault('独立URL', True)
        p.setdefault('承载页', pid)
        p.setdefault('v8变动', '')
        p.setdefault('v9变动', '')

pd.to_pickle(dict(w=w, pages=pages, CHAN=CHAN, LATEST_V9=LATEST_V9, KD_V9=KD_V9, GEMINI_KEEP=GEMINI_KEEP), 's1.pkl')
print('words', len(w), 'pages', len(pages))
print('canva pro price latest', w.loc[w['关键词'].eq('canva pro price'), '最新一月'].tolist(), 'KD', w.loc[w['关键词'].eq('canva pro price'), 'KD用值'].tolist())
print('google flow free KD', w.loc[w['关键词'].eq('google flow free'), 'KD用值'].tolist())
print('studio latest', w.loc[w['关键词'].eq('google ai studio free tier'), '最新一月'].tolist())
print('gemini indep', [pid for pid,p in pages.items() if p.get('产品家族')=='Google Gemini' and p.get('独立URL', True)])
