import pandas as pd, numpy as np, re, warnings, collections
warnings.filterwarnings('ignore')
S = pd.read_pickle('s1.pkl')
w = S['w']
T = pd.read_pickle('s2.pkl')
P, SECT = T['P'].copy(), T['SECT']
fmt = lambda v: '' if v is None or (isinstance(v, float) and np.isnan(v)) else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')

# ---------- 入口词：按簇拆规则（哥飞 v7）----------
live = ~w['v8页面'].astype(str).str.startswith(('剔除', '暂存'))
E = w[live & w['待定标记'].isin(['登录', '下载', '取消', '退款']) & w['计入合计'] & ~w['关键词'].str.contains(r'apk|mod\b|crack|hack|for pc free download full')].copy()
E['簇'] = E['待定标记'].map({'登录': '登录', '下载': '下载/安装', '取消': '取消/退款', '退款': '取消/退款'})
rows = []
Pi0 = P.set_index('页面ID')
for (pid, c), g in E.groupby(['v8页面', '簇']):
    g = g.sort_values('us', ascending=False)
    tot = g['us_dedup'].fillna(0).sum()
    top = g.iloc[0]
    kdk = g['KD用值'].dropna()
    best = kdk.min() if len(kdk) else np.nan
    indep = True
    carrier = pid
    if pid in Pi0.index:
        indep = bool(Pi0.loc[pid, '独立URL']) if '独立URL' in Pi0.columns else True
        carrier = Pi0.loc[pid, '承载页'] if '承载页' in Pi0.columns else pid
    # 登录簇：一律不做专页
    if c == '登录':
        if tot >= 500:
            form = 'H2 段落 + 官方入口模块（登录簇一律不做专页：导航意图、官方独占，变现价值接近零）'
        else:
            form = '官方入口模块 / FAQ（登录簇一律不做专页）'
        if top['关键词'] == 'canva login':
            form = 'H2 段落 + 官方入口模块（登录簇一律不做专页；canva login 哥飞实测 62.9/91.8，天花板第 7，v7 所记 37.6 已推翻）'
    elif not indep:
        # 已降为段落的产品，入口词也只能落在承载页
        form = 'H2 段落 / 官方入口模块（产品页已降为段落，入口词不独立成页，写入 ' + str(carrier) + '）'
    elif c == '下载/安装':
        if tot >= 5000:
            if len(kdk) == 0:
                form = '专页候选（KD未查，需补KD）'
            elif best <= 50:
                form = '专页候选'
            else:
                form = f'H2 段落（量够，但簇内最低 KD {best:g}>50）'
        elif tot >= 500:
            form = 'H2 段落'
        else:
            form = '官方入口模块 / FAQ'
        if top['关键词'] == 'claude code install':
            form = '专页候选（哥飞 v7 确认：实测 27,100 / KD 45.6，专页成立；表内月均 22,200 未覆盖）'
    else:  # 取消/退款，门槛 KD≤55
        if tot >= 5000:
            if len(kdk) == 0:
                form = '专页候选（KD未查，需补KD；取消/退款优先，门槛 KD≤55）'
            elif best <= 55:
                form = '专页候选（取消/退款优先，门槛 KD≤55）'
            else:
                form = f'H2 段落（量够，但簇内最低 KD {best:g}>55；how to cancel chatgpt subscription 22,200/64.1 做段落是对的）' if top['关键词'] == 'how to cancel chatgpt subscription' or (pd.notna(best) and best > 55) else f'H2 段落（量够，但簇内最低 KD {best:g}>55）'
        elif tot >= 500:
            form = 'H2 段落（取消/退款优先，量未到专页线）'
        else:
            form = '官方入口模块 / FAQ'
    title = {'登录': '{e} 登录与账号指南 + 当前优惠', '下载/安装': '{e} 下载与安装指南 + 当前优惠', '取消/退款': '如何取消 {e} 订阅 / 退款 + 更便宜的方案与当前优惠'}[c]
    ent = Pi0.loc[pid, '产品实体'] if pid in Pi0.index else pid
    is_dedicated = form.startswith('专页')
    rows.append(dict(页面ID=pid, 产品实体=ent, 簇=c, 词数=len(g), 簇去重月均=tot, 最大词=top['关键词'], 最大词月均=top['us'],
                     最大词最新一月=top.get('最新一月', np.nan) if '最新一月' in g.columns else np.nan,
                     最大词KD=top['KD用值'], 簇内最低KD=best, 建议形式=form,
                     专页标题建议=title.format(e=ent) if is_dedicated else '',
                     前5词='；'.join(g['关键词'].head(5)), 独立URL=indep, 承载页=carrier))
EP = pd.DataFrame(rows).sort_values('簇去重月均', ascending=False)

# ---------- 第 2 URL（最多 2 个；登录一律不进）----------
cand = []
for _, r in EP[EP['建议形式'].str.startswith('专页')].iterrows():
    if r['簇'] == '登录':
        continue
    cand.append(dict(rk=(0 if r['建议形式'] == '专页候选' or r['建议形式'].startswith('专页候选（哥飞') else 1),
                     页面ID=r['页面ID'], 产品实体=r['产品实体'], 候选第2URL=r['专页标题建议'], 类型='入口词专页（' + r['簇'] + '）',
                     依据=f"簇去重月均 {fmt(r['簇去重月均'])}；最大词 {r['最大词']}（{fmt(r['最大词月均'])} / {('KD '+fmt(r['最大词KD'])) if pd.notna(r['最大词KD']) else 'KD未查'}）",
                     量=r['簇去重月均']))
st = SECT[(SECT['段落'].str.startswith('学生')) & (SECT['月均'] >= 1000) & SECT['KD'].notna() & (SECT['KD'] <= 50)]
# 只给仍独立发布的产品做学生专页
indep_pages = set(P.loc[P['独立URL'].eq(True), '页面ID'])
for _, r in st.iterrows():
    if r['页面ID'] not in indep_pages:
        continue
    cand.append(dict(rk=0, 页面ID=r['页面ID'], 产品实体=r['产品实体'], 候选第2URL=f"{r['产品实体']} 学生 / 教育优惠", 类型='学生专页',
                     依据=f"{r['段落最大词']}（{fmt(r['月均'])} / KD {fmt(r['KD'])}）", 量=r['月均']))
C2 = pd.DataFrame(cand)
if len(C2):
    C2 = C2.sort_values(['页面ID', 'rk', '量'], ascending=[True, True, False]).drop(columns='rk')
    C2['取舍'] = ''
    for pid, g in C2.groupby('页面ID'):
        C2.loc[g.index[0], '取舍'] = '首选（一个产品最多 2 个 URL）'
        C2.loc[g.index[1:], '取舍'] = '落选：改为主页 H2 段落'
    C2['前提'] = '上线前先验证与主页前十网址的重合度；重合度高就不拆，只做段落'
else:
    C2 = pd.DataFrame(columns=['页面ID', '产品实体', '候选第2URL', '类型', '依据', '量', '取舍', '前提'])

# ---------- 批次 ----------
B1 = [
    ('HOME', '前轮实测：前十有 DR 1、DR 5 的弱站'),
    ('HUB-免费额度', '给站点一个权益侧的定位信号'),
    ('CH-Claude', '前轮实测：前十 9 席全第三方，最弱 DR 9 / 14 个月'),
    ('CH-OpenAI API', '前轮实测：第 1 名全站仅 512 流量'),
    ('P-Perplexity', '盘面最干净'),
    ('P-GitHub Copilot', '官方占 3 席，可争位约 7 个；哥飞 v7：趋势 −48%（8,100→5,400，峰值 14,800），保留第 1 批，一周后复核'),
    ('P-Grok', '哥飞 v8 确认：量 5,400、最新一月 8,100、趋势 +70%；KD 0 确认；前 6 名里 4 个是 .lol/.info 弱站，上线后盯点击率'),
]
PIN = {
    # Canva 不再钉批次：主打词已换成 A 档 canva pro price，按分数进入第 2 批即可定稿（哥飞 v8；第 1 批 7 页不动）
    'CH-ChatGPT': (3, '沿用 v8：从第 6 批提前到第 3 批（chatgpt plans 18,100→33,100，+71%；KD 47.4 不能进第 1 批）'),
}
RECHECK = {
    'P-GitHub Copilot': '一周后复核主打词（趋势 −48%；沿用 v8 已批准安排）',
}
Pi = P.set_index('页面ID')
placed = {p: 1 for p, _ in B1}
# 池子：独立 URL、有 KD 档、过第一层、有主打词；产品地图提前
elig = P['独立URL'].eq(True) & ~P['页面ID'].isin(placed) & P['KD档'].isin(['A', 'B', 'C']) & P['第一层通过'] & (P['主打词'].fillna('') != '')
pool = P[elig].copy()
pool = pd.concat([pool, P[P['页面ID'].eq('HUB-产品地图') & ~P['页面ID'].isin(placed)]])
pool = pool.drop_duplicates('页面ID')
pool['k'] = pool['KD档'].map({'A': 0, 'B': 1, 'C': 2}).fillna(-1)
pool.loc[pool['页面ID'].isin(['HUB-产品地图', 'HUB-学生', 'HUB-API平台']), 'k'] = -1
pool['score'] = pool['判断用月均'].fillna(pool['主打词月均']) / (pool['主打词KD'] + 10)
pool = pool.sort_values(['k', 'score'], ascending=[True, False])
queue = [pid for pid in pool['页面ID'] if pid not in PIN]
seq = []
b = 2
while True:
    cur = []
    fams = set()
    # 先放本批钉住的页
    for pid, (bn, _) in PIN.items():
        if bn != b or pid in placed or pid in cur:
            continue
        r = Pi.loc[pid]
        f, par = r['产品家族'], r['上级']
        if f in fams:
            continue
        if par in Pi.index and par not in placed and par not in cur and par != '首页':
            continue
        cur.append(pid); fams.add(f)
    for pid in list(queue):
        if pid in placed or pid in cur:
            continue
        r = Pi.loc[pid]
        f, par = r['产品家族'], r['上级']
        if f in fams:
            continue
        if par in Pi.index and par not in placed and par not in cur and par != '首页':
            continue
        if pid == 'CH-ChatGPT' and b < 3:
            continue
        cur.append(pid); fams.add(f); queue.remove(pid)
        if len(cur) == 10:
            break
    if not cur:
        break
    for pid in cur:
        placed[pid] = b
    seq.append(cur)
    b += 1
    if b > 40:
        break

rows = []
for i, (pid, why) in enumerate(B1, 1):
    r = Pi.loc[pid]
    rows.append(dict(批次='第1批', 序号=i, 页面ID=pid, 层级=r['层级'], 产品家族=r['产品家族'], 主打词=r['主打词'],
                     月均=r['主打词月均'], 判断用月均=r.get('判断用月均', r['主打词月均']), 最新一月=r['主打词最新一月'], KD=r['主打词KD'], KD档=r['KD档'], 依据=why,
                     一周后复核=RECHECK.get(pid, '')))
n = len(B1)
for bi, cur in enumerate(seq, 2):
    for pid in cur:
        n += 1
        r = Pi.loc[pid]
        if pid in PIN:
            why = PIN[pid][1]
        elif pid == 'HUB-产品地图':
            why = '导航页：优惠信息完整的入口'
        elif pid in ('HUB-学生', 'HUB-API平台'):
            why = '类型频道：优惠信息完整的入口，提前'
        elif pid == 'CH-Canva':
            why = '哥飞 v8：主打词改为 canva pro price（14,800 / 最新 6,600 / KD 23.2，A档），按分数进入第 2 批，可定稿；不再等一周复核。canva pro free trial 降为页内 H2'
        elif isinstance(r.get('可选过渡词'), str) and r['可选过渡词']:
            why = '可选过渡词 ' + r['可选过渡词']
        else:
            why = ''
        rows.append(dict(批次=f'第{bi}批', 序号=n, 页面ID=pid, 层级=r['层级'], 产品家族=r['产品家族'], 主打词=r['主打词'],
                         月均=r['主打词月均'], 判断用月均=r.get('判断用月均', r['主打词月均']), 最新一月=r['主打词最新一月'], KD=r['主打词KD'], KD档=r['KD档'], 依据=why,
                         一周后复核=RECHECK.get(pid, '')))
BT = pd.DataFrame(rows)

# ---------- 待补 KD 分流（只针对仍独立发布、过第一层、有主打、KD 未查的页）----------
base_pend = P[(P['独立URL'].eq(True)) & (P['KD档'] == 'D') & P['第一层通过'] & (P['主打词'].fillna('') != '')].copy()
base_pend['分流'] = np.where(base_pend['主打词月均'] < 200,
                           '低量分流（主打词月均<200，不查KD；作产品主页段落或归入信息层）',
                           '批量难度预筛候选（主打词月均≥200；本次未跑付费查询）')
LOW = base_pend[base_pend['主打词月均'] < 200].sort_values('主打词月均', ascending=False)
PRE = base_pend[base_pend['主打词月均'] >= 200].sort_values('主打词月均', ascending=False)
PEND = PRE.copy()  # 分流后仍待补 KD / 预筛的页
INFO = P[(P['独立URL'].eq(True)) & ((~P['第一层通过']) | ((P['主打词'].fillna('') == '') & P['层级'].eq('产品主页')))].copy()
DEMOTED = P[P['独立URL'].eq(False)].copy()

def batch_label(p):
    if p in placed:
        return f'第{placed[p]}批'
    if p == 'HUB-新用户':
        return '导航（noindex，不进 sitemap）'
    if p in set(DEMOTED['页面ID']):
        return '降为段落（Gemini 家族砍页，不独立发布）'
    if p in set(LOW['页面ID']):
        return '低量分流（主打词月均<200，不查KD；作段落或信息层）'
    if p in set(PEND['页面ID']):
        return '待批量预筛后定批次（主打词月均≥200，KD未查）'
    return '信息完整页（记录保留，当前 noindex / 不上线，不进 sitemap）'

P['候选批次'] = P['页面ID'].map(batch_label)

# ---------- 三层索引策略（脚本断言）----------
# 六字段：价格、免费档、试用、学生、API 额度、优惠码。当前全部未核验。
P['六字段核验'] = '未核验'
P['核验日期'] = ''
P['官方出处'] = ''
P.loc[P['页面ID'] == 'HUB-新用户', '六字段核验'] = '不适用（导航 noindex 页）'

def index_plan(r):
    if r['页面ID'] == 'HUB-新用户':
        return pd.Series(dict(索引层='导航 noindex', 计划索引策略='noindex / 不上线', 计划进sitemap='否',
                              当前索引策略='noindex / 不上线', 当前进sitemap='否'))
    if not r['独立URL']:
        return pd.Series(dict(索引层='降为段落（不独立 URL）', 计划索引策略='不上线独立 URL（内容写入承载页）', 计划进sitemap='否',
                              当前索引策略='不上线独立 URL', 当前进sitemap='否'))
    # 打词页：过第一层且已排进批次
    if r['第一层通过'] and str(r['候选批次']).startswith('第'):
        return pd.Series(dict(索引层='打词页（核验通过并上线后）', 计划索引策略='索引', 计划进sitemap='是（六字段核验通过并上线后）',
                              当前索引策略='noindex / 不上线（六字段尚未核验）', 当前进sitemap='否'))
    # 其余独立 URL：待核验信息页（含原信息完整页、低量分流、待预筛）
    return pd.Series(dict(索引层='待核验页', 计划索引策略='核验通过后改「已核验信息页」：索引 + sitemap；未核验则 noindex / 不上线', 计划进sitemap='否（未核验不得进入）',
                          当前索引策略='noindex / 不上线', 当前进sitemap='否'))

IX = P.apply(index_plan, axis=1)
P = pd.concat([P, IX], axis=1)

# 断言
assert (P['当前进sitemap'] == '是').sum() == 0, '未核验页不得进入当前 sitemap'
assert (P.loc[P['六字段核验'] == '未核验', '当前进sitemap'] == '否').all()
assert P.loc[P['页面ID'] == 'HUB-新用户', '当前进sitemap'].eq('否').all()
assert P.loc[P['页面ID'] == 'HUB-新用户', '计划进sitemap'].eq('否').all()
info_ids = set(INFO['页面ID'])
assert P.loc[P['页面ID'].isin(info_ids), '当前进sitemap'].eq('否').all()
assert P.loc[P['页面ID'].isin(info_ids), '当前索引策略'].str.contains('noindex|不上线').all()
assert P.loc[P['独立URL'].eq(False), '当前进sitemap'].eq('否').all()
assert P.loc[P['独立URL'].eq(False), '计划进sitemap'].eq('否').all()
kw_pages = P[P['索引层'].str.startswith('打词页')]
assert len(kw_pages) == len(BT)
assert kw_pages['计划进sitemap'].str.startswith('是').all()
assert kw_pages['当前进sitemap'].eq('否').all()
# 信息完整页起步全部 noindex（51-4=47，另计）
assert len(INFO) == int(P['候选批次'].str.startswith('信息完整页').sum())
print('index assertions passed', 'keyword', len(kw_pages), 'info', len(INFO), 'low', len(LOW), 'prescreen', len(PRE), 'demoted', len(DEMOTED))

# 入口词里待补 KD 的下载/取消专页候选，列入预筛附单（本次也不跑）
entry_need = EP[EP['建议形式'].str.contains('KD未查')].copy()
entry_need['预筛类型'] = '入口词专页候选（下载/取消；登录已全部划掉）'

# ---------- v9 断言 ----------
def _band(k):
    return 'D' if k is None or (isinstance(k, float) and pd.isna(k)) else ('A' if k <= 30 else 'B' if k <= 50 else 'C')

# 1) Canva 主打词
canva = P[P['页面ID'].eq('CH-Canva')].iloc[0]
assert canva['主打词'] == 'canva pro price', canva['主打词']
assert abs(float(canva['主打词月均']) - 14800) < 1
assert abs(float(canva['主打词KD']) - 23.2) < 0.05
assert canva['KD档'] == 'A'
assert placed.get('CH-Canva') == 2, placed.get('CH-Canva')
assert 'CH-Canva' not in [p for p,_ in B1]

# 2) Gemini 家族只有 2 个独立 URL；google flow free 否掉
gem = P[P['产品家族'].eq('Google Gemini')]
gem_indep = gem[gem['独立URL'].eq(True)]['页面ID'].tolist()
assert set(gem_indep) == {'CH-Google Gemini', 'P-Gemini API / AI Studio'}, gem_indep
flow = P[P['页面ID'].eq('P-Google Flow')].iloc[0]
assert flow['独立URL'] in (False, 0)
assert abs(float(flow['主打词KD']) - 92.6) < 0.05, flow['主打词KD']
assert flow['KD档'] == 'C'
assert flow['承载页'] == 'CH-Google Gemini'
assert flow['主打词'] == 'google flow free'

# 3) 预筛难度不得填入 KD / KD档
assert (P['预筛难度'].fillna('').astype(str).isin(['', '未跑', 'nan'])).all()
assert P['KD档'].astype(str).str.contains('预筛').sum() == 0
chk = P[P['KD档'].isin(['A', 'B', 'C', 'D'])]
for _, r in chk.iterrows():
    exp = _band(r['主打词KD'])
    assert r['KD档'] == exp, (r['页面ID'], r['KD档'], exp, r['主打词KD'])

# 第 1 批 7 页不变
assert [p for p,_ in B1] == ['HOME', 'HUB-免费额度', 'CH-Claude', 'CH-OpenAI API', 'P-Perplexity', 'P-GitHub Copilot', 'P-Grok']
assert list(BT[BT['批次'].eq('第1批')]['页面ID']) == ['HOME', 'HUB-免费额度', 'CH-Claude', 'CH-OpenAI API', 'P-Perplexity', 'P-GitHub Copilot', 'P-Grok']

print('v9 assertions passed: Canva head, Gemini 2 URLs, Flow KD 92.6 demoted, prescreen not in KD/KD档, batch 1 pinned')

pd.to_pickle(dict(P=P, SECT=SECT, EP=EP, C2=C2, BT=BT, PEND=PEND, LOW=LOW, PRE=PRE, INFO=INFO, DEMOTED=DEMOTED,
                  E=E, base_pend=base_pend, entry_need=entry_need, placed=placed, PIN=PIN, B1=B1), 's3.pkl')

print(BT.groupby('批次', sort=False).agg(n=('页面ID', 'size'), 档=('KD档', lambda s: '/'.join(sorted(set(map(str, s))))), fams=('产品家族', 'nunique')).to_string())
print(BT[BT['批次'].isin(['第1批', '第2批', '第3批'])][['批次', '页面ID', '主打词', '月均', '判断用月均', '最新一月', 'KD', '一周后复核']].to_string())
print('pending>=200', len(PEND), 'low<200', len(LOW), 'info', len(INFO), 'demoted', len(DEMOTED))
print(P['候选批次'].value_counts().head(20).to_string())
print('entry dedicated', EP[EP['建议形式'].str.startswith('专页')][['产品实体', '簇', '最大词', '最大词月均', '最大词KD', '建议形式']].to_string())
print('C2 n', len(C2))
