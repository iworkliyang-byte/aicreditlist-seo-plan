# v8：在 v7 s1 上套用哥飞 v7 复核（用户 t202u 批准）。只读 v7，只写本目录。
import pandas as pd, numpy as np, re, warnings, collections
warnings.filterwarnings('ignore')
V7 = '/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v7-build-2026-11-30/'
S = pd.read_pickle(V7 + 's1.pkl')
w, pages, CHAN = S['w'].copy(), dict(S['pages']), dict(S['CHAN'])

DROP = {'PolyBuzz', 'Chai', 'Talkie', 'Replika'}
GEMINI_KEEP = {'CH-Google Gemini', 'P-Gemini API / AI Studio'}
# 哥飞本轮实测：最新一月（月均口径仍用表内 us，除非另注）
LATEST = {
    'chatgpt plans': 33100, 'chatgpt price plan': 6600, 'chatgpt pricing': 33100,
    'workbuddy': 110000, 'civitai': 60500, 'doubao': 27100, 'd-id': 301000, 'pika': 135000,
    'canva coupons code': 18100,
    'canva pro free trial': 1600,
    'github copilot price': 5400,
    'claude code install': 27100,
    'google ai pricing': 1600,
}
w['v8处理'] = w.get('v7处理', pd.Series('', index=w.index)).fillna('')
w['v8页面'] = w['v7页面']
# 保留 v7 已有的最新一月，再用本轮哥飞实测覆盖
if '最新一月' not in w.columns:
    w['最新一月'] = np.nan
w.loc[w['关键词'].isin(LATEST), '最新一月'] = w.loc[w['关键词'].isin(LATEST), '关键词'].map(LATEST)

# ----- 哥飞 v7 实测补丁（不编造，只写本轮给出的数）-----
note = lambda s, add: ('' if s is None or (isinstance(s, float) and pd.isna(s)) else str(s))
def append_note(mask, text, col='意图备注'):
    cur = w.loc[mask, col].fillna('')
    w.loc[mask, col] = cur.map(lambda s: text if s == '' else (s if text in str(s) else str(s) + '；' + text))

m = w['关键词'].eq('canva login')
w.loc[m, 'KD用值'] = 62.9
w.loc[m, 'v8处理'] = '哥飞 v7 实测推翻 v7 的 37.6：品牌口径 62.9 / 常规口径 91.8，前 6 席官网，天花板第 7，可争位仅 2（最弱 DR 80）；不做专页'
append_note(m, '登录簇不做专页。哥飞 v7 实测 KD 62.9（品牌）/ 91.8（常规），天花板第 7')

m = w['关键词'].eq('canva pro free trial')
append_note(m, '哥飞 v7：最新一月 1,600，两月内 18,100→8,100→1,600，趋势 −52%；一周后复核主打词')
w.loc[m, 'v8处理'] = '哥飞 v7：最新一月 1,600，趋势 −52%，一周后复核'

m = w['关键词'].eq('canva pro subscription')
append_note(m, '哥飞 v7 实测：品牌口径 22.7 / 常规口径 73，前 7 席 canva.com，可争位仅第 8 名（DR 37），不能当过渡主词')
w.loc[m, 'v8处理'] = '哥飞 v7：不能当过渡主词（常规口径 73，前 7 席官网）'

m = w['关键词'].eq('claude code install')
append_note(m, '哥飞 v7 实测确认：月均/最新一月 27,100，KD 45.6，可争位第 1、5 名，最弱 claudecode.pro DR 1 / 18 个月；下载簇专页成立。表内月均仍为 22,200，未覆盖')
w.loc[m, 'v8处理'] = '哥飞 v7 确认专页：实测 27,100 / KD 45.6（表内月均 22,200 保留）'

m = w['关键词'].eq('github copilot price')
append_note(m, '哥飞 v7：最新一月 5,400，从 14,800 回落，趋势 −48%；保留第 1 批，一周后复核')
w.loc[m, 'v8处理'] = '哥飞 v7：趋势 −48%（8,100→5,400），一周后复核'

m = w['关键词'].eq('gemini pricing')
append_note(m, '哥飞 v7 实测：KD 70.7，前 8 名 5 席 Google 自有域名，最弱 nocode.mba DR 60，打不动；主打仍用 google ai pricing')
w.loc[m, 'v8处理'] = '哥飞 v7 实测 KD 70.7，打不动'

m = w['关键词'].eq('google ai pricing')
append_note(m, '哥飞 v7：确认 v7 改用此词是对的（1,000 / 33.9）；最新一月 1,600')
w.loc[m, 'v8处理'] = '哥飞 v7 确认作 Gemini 订阅主打词；最新一月 1,600'

# ----- 陪聊四产品：不收 -----
drop_m = w['产品实体'].isin(DROP)
w.loc[drop_m, 'v8处理'] = '剔除：陪聊类不收（哥飞 v7 复核：与官方价格权益主题无关、内容政策风险、几乎无优惠；用户 t202u 批准）'
w.loc[drop_m, 'v8页面'] = '剔除：v8 陪聊类不收'
for name in DROP:
    pages.pop('P-' + name, None)

# ----- Gemini 家族：保留频道 + API/AI Studio，其余降为段落 -----
gemini_demote = []
for pid, p in list(pages.items()):
    if p.get('产品家族') == 'Google Gemini' and pid not in GEMINI_KEEP:
        p['独立URL'] = False
        p['承载页'] = 'CH-Google Gemini'
        p['v8变动'] = '降为段落（哥飞 v7：Gemini 家族砍到 3 页；v7 已将 API 与 AI Studio 并成 1 页，故独立 URL 为 2 页，是否补第 3 页待确认）'
        gemini_demote.append(pid)
    else:
        p['独立URL'] = True
        p['承载页'] = pid
        p.setdefault('v8变动', '')

w['承载页'] = w['v8页面'].map(lambda p: pages[p]['承载页'] if p in pages else p)
w['独立URL'] = w['v8页面'].map(lambda p: pages[p]['独立URL'] if p in pages else (False if str(p).startswith('剔除') else True))

pd.to_pickle(dict(w=w, pages=pages, CHAN=CHAN, DROP=DROP, GEMINI_KEEP=GEMINI_KEEP, gemini_demote=gemini_demote, LATEST=LATEST), 's1.pkl')
live = ~w['v8页面'].astype(str).str.startswith('剔除')
print('words', len(w), 'live', int(live.sum()), 'dropped_words', int((~live).sum()), 'pages', len(pages), 'demote', gemini_demote)
print('drop pages gone', [k for k in ['P-PolyBuzz','P-Chai','P-Talkie','P-Replika'] if k not in pages])
