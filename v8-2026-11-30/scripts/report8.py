import pandas as pd, numpy as np, re, os, json, warnings
warnings.filterwarnings('ignore')
D = '/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/'
TAG = '2026-11-30-PST'
names = [
    'report.md', 'workbook.xlsx', 'pages.csv', 'page-sections.csv', 'batches-candidate.csv',
    'pending-kd.csv', 'pending-kd-triage.csv', 'prescreen-candidates.csv', 'info-pages.csv',
    'entry-word-plan.csv', 'second-url-candidates.csv', 'coverage.csv', 'new-products.csv',
    'dropped-products.csv', 'kd48-status.csv', 'word-assignment.csv', 'index-layers.csv',
    'structure-mermaid.md',
]
OUT = {n: D + f'channel-split-v8-{n.rsplit(".",1)[0]}-{TAG}.{n.rsplit(".",1)[1]}' for n in names}
# 给哥飞的草稿不走 v8- 前缀，与 v7 文件并列
OUT['gefei-msg'] = D + 'gefei-review-v8-msg-2026-11-30-PST.txt'
for p in OUT.values():
    assert not os.path.exists(p), p

S1 = pd.read_pickle('s1.pkl')
w, pages, CHAN, DROP, GEMINI_KEEP, gemini_demote = S1['w'], S1['pages'], S1['CHAN'], S1['DROP'], S1['GEMINI_KEEP'], S1['gemini_demote']
S = pd.read_pickle('s3.pkl')
P, SECT, EP, C2, BT, PEND, LOW, PRE, INFO, DEMOTED, entry_need = [S[k] for k in
    ['P', 'SECT', 'EP', 'C2', 'BT', 'PEND', 'LOW', 'PRE', 'INFO', 'DEMOTED', 'entry_need']]
NPK = pd.read_pickle(D + 'channel-split-v7-build-2026-11-30/newprod.pkl')
fmt = lambda v: '' if v is None or (isinstance(v, float) and np.isnan(v)) or v == '' else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
kdt = lambda v: 'KD未查' if v is None or (isinstance(v, float) and np.isnan(v)) else fmt(v)

# ---- coverage（在册产品；不收的四产品不进覆盖表，降为段落的仍保留记录）----
TYPEHOME = {'价格与套餐': '产品地图价格列', '免费档 / 免费额度 / 免费 API': 'HUB-免费额度', '免费试用': '首页（Free Trials 清单）',
            '学生 / 教育优惠': 'HUB-学生', '优惠码 / 折扣': '首页 H2 优惠码模块', '新用户 / 首月价': 'HUB-新用户（noindex，不进 sitemap）'}
cov = []
prodP = P[P['层级'].isin(['产品主页', '频道（= 核心产品主页）'])]
for _, r in prodP.iterrows():
    secs = SECT[SECT['页面ID'] == r['页面ID']]['段落'].tolist()
    api = r['上级'] == 'HUB-API平台' or 'API' in str(r['产品实体'])
    cov.append(dict(
        产品实体=r['产品实体'], 产品家族=r['产品家族'], 产品主页=r['页面ID'], 上级=r['上级'],
        独立URL='是' if r['独立URL'] else '否（降为段落，写入 ' + str(r['承载页']) + '）',
        承载页=r['承载页'], 表里有词的优惠类型='；'.join(secs) or '（无）',
        类型频道入口='；'.join(sorted(set(TYPEHOME[s] for s in secs) | ({'HUB-API平台'} if api else set()))) or '产品地图卡片',
        产品地图卡片='有', 页面优惠模板='价格 / 免费档 / 试用 / 学生 / API 额度 / 优惠码 六格全列，官方没有的写「无」；未核验不得发布',
        候选批次=r['候选批次'], 索引层=r['索引层'], 当前进sitemap=r['当前进sitemap'], 六字段核验=r['六字段核验'],
    ))
COV = pd.DataFrame(cov)
ents = set(w.loc[w['v8页面'].astype(str).str.startswith(('CH-', 'P-')), '产品实体']) | {n for n, *_ in NPK['NP'] if n not in DROP}
covered = set(COV['产品实体']) | {'OpenAI（其他）'}
assert ents <= covered, ents - covered
assert set(DROP).isdisjoint(set(COV['产品实体']))

# ---- word assignment ----
WA = w[['关键词', '产品实体', '产品家族', '意图大类', '优惠类型', '待定标记', 'us', '最新一月', 'KD用值', '疑似归组量',
        '意图备注', 'v7处理', 'v8处理', 'v7页面', 'v8页面', '承载页', '独立URL']].rename(
    columns={'us': '月均（美区）', 'v8页面': 'v8归属页', 'v7页面': 'v7归属页'})
assert WA.index.is_unique
pageset = set(P['页面ID'])
bad = WA[~WA['v8归属页'].isin(pageset) & ~WA['v8归属页'].astype(str).str.startswith(('剔除', '暂存'))]
assert len(bad) == 0, bad['v8归属页'].value_counts().head()

# ---- new / dropped products ----
NP, DRP = [], []
for name, rx, ex, cat, deals, flag in NPK['NP']:
    if name in DROP:
        DRP.append(dict(产品=name, 类别=cat, 优惠情况=deals, 原存疑=flag or '',
                        处理='不收（哥飞 v7：与官方价格与权益主题无关、六字段多数只能写「无」属薄页、内容政策与支付通道风险、本身优惠极少；用户 t202u 批准）',
                        词数=int((w['产品实体'] == name).sum()), 去向='词标为剔除，不进产品地图，不发布页面'))
        continue
    r = P[P['页面ID'] == 'P-' + name]
    if not len(r):
        NP.append(dict(产品=name, 类别=cat, 优惠情况=deals, 存疑=flag or '', 处理='未找到页面记录，待查'))
        continue
    r = r.iloc[0]
    NP.append(dict(产品=name, 类别=cat, 优惠情况=deals, 存疑=flag or '', 表里词数=int(r['词数']) if pd.notna(r['词数']) else 0,
                   优惠词数=int(r['优惠词数']) if pd.notna(r['优惠词数']) else 0, 去重月均合计=r['去重月均合计'],
                   主打词=r['主打词'] or '（表里没有带量的「品牌+价格/免费」词，待拓词）', 主打词月均=r['主打词月均'], 主打词KD=r['主打词KD'],
                   候选批次=r['候选批次'], 独立URL='是' if r['独立URL'] else '否', 索引层=r['索引层']))
for k, v in NPK['EXIST'].items():
    NP.append(dict(产品=k, 类别='已在产品地图' if k != 'jimeng' else '即梦 = Dreamina 国内版', 优惠情况='', 存疑='',
                   表里词数=None, 优惠词数=None, 去重月均合计=None, 主打词='', 候选批次='',
                   **{'处理': ('v6 并成卡片，v7 恢复为产品主页（优惠信息完整规则）' if k != 'jimeng' else f"并入 P-Dreamina（{len(NPK['J'])} 个词）")}))
NP.append(dict(产品='chub', 类别='角色聊天（含成人内容）', 处理='剔除（灰色/成人）'))
NP.append(dict(产品='janitor', 类别='角色聊天（含成人内容）', 处理='剔除（灰色/成人）'))
NPD = pd.DataFrame(NP)
DRP = pd.DataFrame(DRP)

# ---- kd48（仍未跑，不编造）----
k48 = json.load(open(D + 'kd48-20261130/words48.json'))['words']
K = w[w['关键词'].isin(k48)][['关键词', '产品实体', 'us', 'v8页面']].drop_duplicates('关键词')
K['是否当前主打词'] = K['关键词'].isin(set(P['主打词']))
K['所在页是否预筛候选'] = K['v8页面'].isin(set(PRE['页面ID']))
K['状态'] = '已批准，未查到：哥飞接口今日已达每日上限（今日已扣 10,000 / 上限 10,000），上次未扣费；例行任务将在 PST 16:10（接口北京时间 12/1 08:00 / PST 16:00 重置后）用同一脚本重跑。本次 v8 未发起新的付费查询。'
K['KD'] = np.nan
K['本次扣费'] = 0
K = K.rename(columns={'us': '月均（美区）', 'v8页面': '所在页'})

# ---- 预筛名单与积分估计（未跑）----
# 依据：本机其他项目多次调用 bulk_keyword_difficulty 的回执，单次（7–56 词）一律 charged=5；哥飞称一次可筛 200 个词。非正式文档定价。
COST_NOTE = '估计 5 积分 / 次（bulk_keyword_difficulty 预筛，非 keyword_difficulty 精评）。依据：本机其他项目历史回执单次一律扣 5 积分（观测 7–56 词/次）；哥飞称一次可筛 200 词。45 个主打词 + 9 个入口词共 54 词，一次可跑完。非正式文档，本次未跑、未扣费。精评仍是每词最多 2 积分。'
pre_rows = []
for _, r in PRE.sort_values('主打词月均', ascending=False).iterrows():
    pre_rows.append(dict(类型='页面主打词', 页面ID=r['页面ID'], 产品实体=r['产品实体'], 词=r['主打词'], 月均=r['主打词月均'],
                         现有KD='KD未查', 说明='待补KD页分流后主打词月均≥200，进入一次批量难度预筛', 估计积分=COST_NOTE))
for _, r in entry_need.iterrows():
    pre_rows.append(dict(类型='入口词（下载/取消专页候选）', 页面ID=r['页面ID'], 产品实体=r['产品实体'], 词=r['最大词'], 月均=r['最大词月均'],
                         现有KD='KD未查', 说明='登录簇已全部划掉，下载/取消专页候选仍需补 KD（取消门槛 KD≤55）', 估计积分=COST_NOTE))
PSC = pd.DataFrame(pre_rows)
TRI = pd.concat([
    PRE.assign(分流='批量难度预筛候选（主打词月均≥200；本次未跑付费查询）'),
    LOW.assign(分流='低量分流（主打词月均<200，不查KD；作产品主页段落或归入信息层）'),
], ignore_index=True)

# ---- index layer table ----
IX = P[['页面ID', '层级', '产品实体', '产品家族', '独立URL', '承载页', '第一层通过', '候选批次', '主打词', '主打词月均', '主打词KD',
        '六字段核验', '核验日期', '官方出处', '索引层', '计划索引策略', '计划进sitemap', '当前索引策略', '当前进sitemap']].copy()

# ---- mermaid ----
ch = P[P['层级'].str.startswith('频道')]
M = ['```mermaid', 'flowchart LR',
     '  HOME["首页 · ai free trial<br/>月均 880（最新一月 1,300）/ KD 15.3<br/>H2：优惠码模块"]']
for pid, nm in [('HUB-免费额度', '免费额度'), ('HUB-学生', '学生优惠'), ('HUB-API平台', 'API 平台优惠')]:
    r = P[P['页面ID'] == pid].iloc[0]
    M.append(f'  HOME --> {pid.replace("-", "_")}["类型频道：{nm}<br/>{r["主打词"]} {fmt(r["主打词月均"])} / KD {kdt(r["主打词KD"])}"]')
M += ['  HOME -.-> HUB_新用户["新用户（noindex，不进 sitemap）"]', '  HOME --> HUB_产品地图["产品地图<br/>在册产品一张优惠卡片"]']
for _, r in ch.iterrows():
    nid = 'C_' + re.sub(r'\W', '', r['产品家族'])
    k = P[(P['上级'] == r['页面ID']) & P['独立URL']]
    d = P[(P['上级'] == r['页面ID']) & ~P['独立URL']]
    extra = f'<br/>另有 {len(d)} 个子产品降为段落' if len(d) else ''
    M.append(f'  HOME --> {nid}["频道 {r["产品家族"]}<br/>{r["主打词"]} {fmt(r["主打词月均"])} / KD {kdt(r["主打词KD"])}<br/>独立子产品主页 {len(k)} 个{extra}"]')
pm = P[(P['上级'] == 'HUB-产品地图') & P['独立URL']]
ap = P[(P['上级'] == 'HUB-API平台') & P['独立URL']]
def st(df):
    return (f"已排批次 {df['候选批次'].str.startswith('第').sum()} · 待预筛 {(df['候选批次'].str.startswith('待批量')).sum()} · "
            f"低量分流 {df['候选批次'].str.startswith('低量').sum()} · 信息页 {df['候选批次'].str.startswith('信息').sum()}")
M.append(f'  HUB_产品地图 --> PM["独立产品主页 {len(pm)} 个<br/>{st(pm)}"]')
M.append(f'  HUB_API平台 --> AP["独立 API 平台产品主页 {len(ap)} 个<br/>{st(ap)}"]')
M.append('  C_GoogleGemini -.-> GEMSEC["Gemini 其余 9 个子产品<br/>降为频道内段落，不独立发布"]')
M.append('  PM -.-> E2["第 2 个 URL 候选（下载/取消/学生）<br/>登录簇已全部取消专页"]')
M.append('```')
MER = '\n'.join(M)
open(OUT['structure-mermaid.md'], 'w').write('# channel-split v8 结构图（简化）\n\n实线 = 计划独立 URL（核验前不上线、不进 sitemap）；虚线 = noindex、降为段落或第 2 URL 候选。\n\n' + MER + '\n')

# ---- csv ----
drop_tmp = [c for c in ['k', 'score'] if c in P.columns]
Pout = P.drop(columns=drop_tmp)
Pout.to_csv(OUT['pages.csv'], index=False, encoding='utf-8-sig')
SECT.to_csv(OUT['page-sections.csv'], index=False, encoding='utf-8-sig')
BT.to_csv(OUT['batches-candidate.csv'], index=False, encoding='utf-8-sig')
PEND.to_csv(OUT['pending-kd.csv'], index=False, encoding='utf-8-sig')
TRI.to_csv(OUT['pending-kd-triage.csv'], index=False, encoding='utf-8-sig')
PSC.to_csv(OUT['prescreen-candidates.csv'], index=False, encoding='utf-8-sig')
INFO.to_csv(OUT['info-pages.csv'], index=False, encoding='utf-8-sig')
EP.to_csv(OUT['entry-word-plan.csv'], index=False, encoding='utf-8-sig')
C2.to_csv(OUT['second-url-candidates.csv'], index=False, encoding='utf-8-sig')
COV.to_csv(OUT['coverage.csv'], index=False, encoding='utf-8-sig')
NPD.to_csv(OUT['new-products.csv'], index=False, encoding='utf-8-sig')
DRP.to_csv(OUT['dropped-products.csv'], index=False, encoding='utf-8-sig')
K.to_csv(OUT['kd48-status.csv'], index=False, encoding='utf-8-sig')
WA.to_csv(OUT['word-assignment.csv'], encoding='utf-8-sig', index_label='行号')
IX.to_csv(OUT['index-layers.csv'], index=False, encoding='utf-8-sig')

pd.to_pickle(dict(P=P, BT=BT, PEND=PEND, LOW=LOW, PRE=PRE, INFO=INFO, DEMOTED=P[P['独立URL'].eq(False)].copy(),
                  EP=EP, C2=C2, COV=COV, NPD=NPD, DRP=DRP, K=K, MER=MER, OUT=OUT, WA=WA, SECT=SECT, PSC=PSC,
                  TRI=TRI, IX=IX, COST_NOTE=COST_NOTE, DROP=DROP, entry_need=entry_need), 'r8.pkl')
print('ok', len(P), len(BT), len(PEND), len(LOW), len(INFO), len(COV), len(PSC), len(DRP))
