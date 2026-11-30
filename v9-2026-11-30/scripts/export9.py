# v9 导出：只写带日期的新文件，不覆盖 v8。
import pandas as pd, numpy as np, collections, shutil
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill, numbers
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path('/workspace/ai-official-benefits-kw-filter-2026-11-28-pst')
OUT = ROOT
PREF = 'channel-split-v9'
DATE = '2026-11-30-PST'
S = pd.read_pickle('s3.pkl')
P, SECT, EP, C2, BT = S['P'].copy(), S['SECT'], S['EP'], S['C2'], S['BT'].copy()
PEND, LOW, PRE, INFO, DEMOTED = S['PEND'].copy(), S['LOW'].copy(), S['PRE'].copy(), S['INFO'].copy(), S['DEMOTED'].copy()
W1 = pd.read_pickle('s1.pkl')
w = W1['w']

def F(path):
    return OUT / f'{PREF}-{path}-{DATE}{"" if path.endswith((".md",".csv",".xlsx",".txt")) else ""}'

# helper names
def out(stem, ext):
    return OUT / f'{PREF}-{stem}-{DATE}.{ext}'

fmt = lambda v: '' if v is None or (isinstance(v, float) and (pd.isna(v) or np.isnan(v))) else (f'{int(v):,}' if float(v)==int(float(v)) else f'{v:g}')

# ---------- 预筛表：明确预筛难度空白、不得回写 ----------
for df in (PRE, PEND, LOW):
    if len(df):
        df['预筛难度'] = ''
        df['预筛状态'] = '未跑'
        df['预筛结果用途'] = '只用来砍明显偏高（例如预筛>50）的词，不得填入 KD用值或 KD档 A/B/C；过线词仍须精评拿真 KD 再分档。积分按哥飞 v8：一次 3 积分、最多 200 词（本次未跑，待用户另行批准）。'

# ---------- 待验证重合度（计划项，不做付费查询）----------
OV = pd.DataFrame([
    dict(
        组别='Claude 三词前十网址重合度',
        词1='claude price', 词1月均=49500, 词1最新一月=49500, 词1KD=0, 词1所在页='CH-Claude',
        词2='claude coding pricing', 词2月均=33100, 词2最新一月=22200, 词2KD=5.1, 词2所在页='P-Claude Code',
        词3='claude api price', 词3月均=8100, 词3最新一月=5400, 词3KD=26.2, 词3所在页='P-Claude API',
        状态='待验证',
        已有免费数据='哥飞 v8 已核实三组搜索量相互独立（49,500 / 33,100 / 8,100），不是同一归组量拆成三页；量这一层可以放心做。前十网址重合度本轮未测。',
        若重合度高则='再评估 Claude 是否仍拆为频道 + Code + API 三页，或把重合的页并入段落',
        本轮动作='只做计划项，未跑付费 SERP / 重合度查询',
    ),
    dict(
        组别='Gemini 两词前十网址重合度',
        词1='google ai pricing', 词1月均=1000, 词1最新一月=1600, 词1KD=33.9, 词1所在页='CH-Google Gemini',
        词2='google ai studio free tier', 词2月均=5400, 词2最新一月=1600, 词2KD=39.1, 词2所在页='P-Gemini API / AI Studio',
        词3='', 词3月均=np.nan, 词3最新一月=np.nan, 词3KD=np.nan, 词3所在页='',
        状态='待验证',
        已有免费数据='无前十网址重合度数据。google ai studio free tier 判断分量按最新一月 1,600（月均 5,400 被爆量拉高）。',
        若重合度高则='把 AI Studio 并入 Gemini 频道页做段落，不硬拆两页',
        本轮动作='只做计划项，未跑付费 SERP / 重合度查询',
    ),
])

# ---------- 批次主打词合计（口径 1：每页一个主打词的表内月均，不是页内全部词）----------
def batch_totals(bt):
    rows = []
    for b, g in bt.groupby('批次', sort=False):
        has = g['月均'].notna()
        has_l = g['最新一月'].notna()
        miss = g.loc[~has_l, '页面ID'].tolist()
        rows.append({
            '批次': b,
            '页数': len(g),
            '有主打词月均的页数': int(has.sum()),
            '主打词月均合计': float(g.loc[has, '月均'].sum()),
            '已有最新一月的页数': int(has_l.sum()),
            '已有最新一月合计（不全，勿当整批最新合计）': float(g.loc[has_l, '最新一月'].sum()) if has_l.any() else np.nan,
            '缺最新一月的页': '、'.join(miss),
        })
    tot = pd.DataFrame(rows)
    total = {
        '批次': f"{tot['批次'].nunique()} 批合计",
        '页数': int(tot['页数'].sum()),
        '有主打词月均的页数': int(tot['有主打词月均的页数'].sum()),
        '主打词月均合计': float(tot['主打词月均合计'].sum()),
        '已有最新一月的页数': int(tot['已有最新一月的页数'].sum()),
        '已有最新一月合计（不全，勿当整批最新合计）': np.nan,
        '缺最新一月的页': f"{int((BT['最新一月'].isna()).sum())} 页缺最新一月，故不汇总最新一月合计",
    }
    tot = pd.concat([tot, pd.DataFrame([total])], ignore_index=True)
    return tot

TOT = batch_totals(BT)

# detail: one row per batched page
DET = BT[['批次','序号','页面ID','层级','产品家族','主打词','月均','判断用月均','最新一月','KD','KD档','依据','一周后复核']].copy()
DET['口径说明'] = '主打词月均=表内美区月均（排名目标口径）；判断用月均仅在哥飞明确要求改用最新一月判断时与月均不同，用于批次排序，不替代合计口径'

# ---------- 与 v8 对比 ----------
v8p = pd.read_csv(ROOT / 'channel-split-v8-pages-2026-11-30-PST.csv')
v8b = pd.read_csv(ROOT / 'channel-split-v8-batches-candidate-2026-11-30-PST.csv')
v8t = pd.read_csv(ROOT / 'channel-split-v8-batch-volumes-totals-2026-11-30-PST.csv')

def pages_of(bt, b):
    return list(bt[bt['批次']==b]['页面ID'])

chg_rows = []
# Canva
c8 = v8p[v8p['页面ID']=='CH-Canva'].iloc[0]
c9 = P[P['页面ID']=='CH-Canva'].iloc[0]
chg_rows.append(['CH-Canva 主打词', f"{c8['主打词']} / {fmt(c8['主打词月均'])} / KD {fmt(c8['主打词KD'])} / {c8['KD档']} / {c8.get('候选批次','')}",
                 f"{c9['主打词']} / {fmt(c9['主打词月均'])} / KD {fmt(c9['主打词KD'])} / {c9['KD档']} / {c9['候选批次']}",
                 '批准改动 1：主打词换成 canva pro price，A 档，第 2 批可定稿'])
# batches order
for b in sorted(set(list(v8b['批次'])+list(BT['批次'])), key=lambda x: (len(x), x)):
    a, c = pages_of(v8b, b), pages_of(BT, b)
    if a != c:
        chg_rows.append([f'{b} 页面顺序', ' → '.join(a), ' → '.join(c), '因 Canva 改 A 档后按分数重排（第 1 批钉住不动）' if b!='第1批' else '不应变化'])

# Gemini
chg_rows.append(['Gemini 独立 URL 数', '2（频道 + API/AI Studio）；第 3 页未补，待问哥飞',
                 '2（写死上限=目标）；google flow free 写入 KD 92.6 并否掉独立 URL',
                 '批准改动 2'])
f8 = v8p[v8p['页面ID']=='P-Google Flow'].iloc[0]
f9 = P[P['页面ID']=='P-Google Flow'].iloc[0]
chg_rows.append(['P-Google Flow KD', f"主打 {f8['主打词']} / KD {fmt(f8['主打词KD'])} / {f8['KD档']} / 独立URL={f8['独立URL']}",
                 f"主打 {f9['主打词']} / KD {fmt(f9['主打词KD'])} / {f9['KD档']} / 独立URL={f9['独立URL']}",
                 '哥飞 v8 实测 92.6，仍为段落'])
s8 = v8p[v8p['页面ID']=='P-Gemini API / AI Studio'].iloc[0]
s9 = P[P['页面ID']=='P-Gemini API / AI Studio'].iloc[0]
chg_rows.append(['P-Gemini API / AI Studio 判断分量',
                 f"月均 {fmt(s8['主打词月均'])}（排序也用月均）；最新一月 {fmt(s8.get('主打词最新一月', np.nan))}",
                 f"月均仍 {fmt(s9['主打词月均'])}（合计口径不覆盖）；判断用月均 {fmt(s9['判断用月均'])}；最新一月 {fmt(s9['主打词最新一月'])}；批次 {s9['候选批次']}",
                 '哥飞：别用 5,400 判断，按最新一月 1,600'])
chg_rows.append(['预筛难度与 KD 档', '文档约定未跑预筛；积分曾误估为 5',
                 '代码断言：预筛难度不得写入 KD用值 / 主打词KD / KD档；本轮预筛仍未跑。积分按哥飞改为一次 3 积分、最多 200 词',
                 '批准改动 3'])
chg_rows.append(['待验证重合度', '无独立计划项',
                 'Claude 三词、google ai pricing vs google ai studio free tier：状态=待验证，未跑付费查询',
                 '哥飞两项重合度笔记，只做计划项'])
vol8 = float(v8t[v8t['批次'].astype(str).str.contains('合计')]['主打词月均合计'].iloc[0])
vol9 = float(TOT[TOT['批次'].astype(str).str.contains('合计')]['主打词月均合计'].iloc[0])
chg_rows.append(['已排批次主打词月均合计（口径 1）', f'{vol8:,.0f}（{int(v8t[v8t["批次"].astype(str).str.contains("合计")]["页数"].iloc[0])} 页）',
                 f'{vol9:,.0f}（{int(TOT[TOT["批次"].astype(str).str.contains("合计")]["页数"].iloc[0])} 页）',
                 'Canva 主打词月均由 18,100 改为 14,800，合计减少 3,300；页数若有变另注'])

CHG = pd.DataFrame(chg_rows, columns=['项目', 'v8', 'v9', '说明'])

# ---------- 写 CSV ----------
P.to_csv(out('pages', 'csv'), index=False, encoding='utf-8-sig')
BT.to_csv(out('batches-candidate', 'csv'), index=False, encoding='utf-8-sig')
TOT.to_csv(out('batch-volumes-totals', 'csv'), index=False, encoding='utf-8-sig')
DET.to_csv(out('batch-volumes-detail', 'csv'), index=False, encoding='utf-8-sig')
OV.to_csv(out('serp-overlap-pending', 'csv'), index=False, encoding='utf-8-sig')
if len(SECT):
    SECT.to_csv(out('page-sections', 'csv'), index=False, encoding='utf-8-sig')
if len(PRE):
    PRE.to_csv(out('prescreen-candidates', 'csv'), index=False, encoding='utf-8-sig')
# index layers
ix_cols = [c for c in ['页面ID','层级','产品家族','主打词','主打词月均','主打词KD','KD档','独立URL','承载页','候选批次','索引层','计划索引策略','计划进sitemap','当前索引策略','当前进sitemap','六字段核验','预筛难度','预筛状态','v9变动'] if c in P.columns]
P[ix_cols].to_csv(out('index-layers', 'csv'), index=False, encoding='utf-8-sig')

# word assignment v9
wa = w.copy()
# keep useful cols if present
wa.to_csv(out('word-assignment', 'csv'), index=False, encoding='utf-8-sig')

print('csv written')

# ---------- mermaid ----------
def mermaid_counts():
    # independent product pages under 产品地图 (not hubs, not channels)
    indep = P[P['独立URL'].eq(True)]
    # 产品主页
    prod = indep[indep['层级'].astype(str).str.contains('产品')]
    # split API platform vs others roughly as v8 did
    # v8: 独立产品主页 219 from 产品地图; API 平台产品 39
    api_fam_pages = prod[prod['上级'].astype(str).eq('HUB-API平台') | prod['页面ID'].astype(str).str.contains('API') ]
    # better: use 层级 or 上级
    under_api = prod[prod['上级'].eq('HUB-API平台')] if '上级' in prod.columns else prod.iloc[0:0]
    under_map = prod[~prod['页面ID'].isin(under_api['页面ID'])]
    # actually v8 mermaid: 独立产品主页 219 including maybe non-channel products
    # Use same definition: 层级 == 产品主页 or startswith 产品
    def bucket(df):
        b = dict(总=len(df), 已排=int(df['候选批次'].astype(str).str.startswith('第').sum()),
                 待预筛=int(df['候选批次'].astype(str).str.contains('预筛').sum()),
                 低量=int(df['候选批次'].astype(str).str.contains('低量').sum()),
                 信息=int(df['候选批次'].astype(str).str.contains('信息完整').sum()))
        return b
    # 产品主页 not under channels as sub? Look at v8 page 层级 values
    return prod, under_api, under_map, bucket

prod, under_api, under_map, bucket = mermaid_counts()
# Refine groups to match v8's 219 / 39
# Check 层级 unique and 上级
层级 = P[P['独立URL'].eq(True)]['层级'].value_counts()
# We'll compute:
# 挂在产品地图下的独立产品主页；挂在 API 平台下的
pm = P[(P['独立URL'].eq(True)) & (P['层级'].astype(str).str.contains('产品主页'))]
# if 上级 is a channel, they still appear under 产品地图 in mermaid as "独立产品主页"
# v8: PM = 独立产品主页 219（已排 44 · 待预筛 39 · 低量 96 · 信息 40）
# AP = 独立 API 平台产品主页 39（已排 8 · 待预筛 6 · 低量 18 · 信息 7）
# 219+39=258, plus 6 channels + 4 hubs in batch + home... 独立URL 276 = 6 ch + 6 hubs (home+5) + 258? 6+6+258=270, plus 6 more?
# 6 channels + HOME + 5 hubs = 12, 276-12=264, not 258. Some products have 层级 产品主页 under channels counted in the 219?
# I'll compute two groups: 上级=='HUB-API平台' vs other 产品主页（不含频道、类型频道、首页）

api_p = P[(P['独立URL'].eq(True)) & (P['上级'].eq('HUB-API平台'))]
other_p = P[(P['独立URL'].eq(True)) & (P['上级'].eq('HUB-产品地图'))]
# channel independent children:
# For mermaid text, count 子产品主页 per channel

def bkt(df):
    return (len(df),
            int(df['候选批次'].astype(str).str.startswith('第').sum()),
            int(df['候选批次'].astype(str).str.contains('预筛').sum()),
            int(df['候选批次'].astype(str).str.contains('低量').sum()),
            int(df['候选批次'].astype(str).str.contains('信息完整').sum()))

n_pm, a_pm, p_pm, l_pm, i_pm = bkt(other_p)
n_ap, a_ap, p_ap, l_ap, i_ap = bkt(api_p)

# channel subpage counts
def ch_children(chid):
    kids = P[(P['上级'].eq(chid)) & (P['独立URL'].eq(True))]
    dem = P[(P['上级'].eq(chid)) & (P['独立URL'].eq(False))]
    return len(kids), len(dem)

c_canva = P[P['页面ID']=='CH-Canva'].iloc[0]
c_gpt = P[P['页面ID']=='CH-ChatGPT'].iloc[0]
c_claude = P[P['页面ID']=='CH-Claude'].iloc[0]
c_gem = P[P['页面ID']=='CH-Google Gemini'].iloc[0]
c_ms = P[P['页面ID']=='CH-Microsoft Copilot'].iloc[0]
c_oai = P[P['页面ID']=='CH-OpenAI API'].iloc[0]

def ch_label(prefix, name, r, extra=''):
    k_ok, n_dem = ch_children(r['页面ID'])
    # children that are 产品
    line = f'{prefix}["频道 {name}<br/>{r["主打词"]} {fmt(r["主打词月均"])} / KD {fmt(r["主打词KD"])}<br/>独立子产品主页 {k_ok} 个'
    if n_dem:
        line += f'<br/>另有 {n_dem} 个子产品降为段落'
    if extra:
        line += extra
    return line + '"]'

md = []
md.append('# channel-split v9 结构图（简化）')
md.append('')
md.append('实线 = 计划独立 URL（核验前不上线、不进 sitemap）；虚线 = noindex、降为段落或第 2 URL 候选。')
md.append('')
md.append('相对 v8：Canva 主打词改为 canva pro price（14,800 / KD 23.2，A 档）；Gemini 家族写死为 2 个独立 URL，google flow free 已记 KD 92.6 并否掉独立页。')
md.append('')
md.append('```mermaid')
md.append('flowchart LR')
md.append('  HOME["首页 · ai free trial<br/>月均 880（最新一月 1,300）/ KD 15.3<br/>H2：优惠码模块"]')
md.append('  HOME --> HUB_免费额度["类型频道：免费额度<br/>free ai credits 110 / KD 24.8"]')
md.append('  HOME --> HUB_学生["类型频道：学生优惠<br/>ai student discounts 320 / KD 32.4"]')
md.append('  HOME --> HUB_API平台["类型频道：API 平台优惠<br/>cheapest llm api 260 / KD 35.8"]')
md.append('  HOME -.-> HUB_新用户["新用户（noindex，不进 sitemap）"]')
md.append('  HOME --> HUB_产品地图["产品地图<br/>在册产品一张优惠卡片"]')
md.append('  HOME --> ' + ch_label('C_Canva', 'Canva', c_canva))
md.append('  HOME --> ' + ch_label('C_ChatGPT', 'ChatGPT', c_gpt))
md.append('  HOME --> ' + ch_label('C_Claude', 'Claude', c_claude))
md.append('  HOME --> ' + ch_label('C_GoogleGemini', 'Google Gemini', c_gem))
md.append('  HOME --> ' + ch_label('C_MicrosoftCopilot', 'Microsoft Copilot', c_ms))
md.append('  HOME --> ' + ch_label('C_OpenAIAPI', 'OpenAI API', c_oai))
md.append(f'  HUB_产品地图 --> PM["独立产品主页 {n_pm} 个<br/>已排批次 {a_pm} · 待预筛 {p_pm} · 低量分流 {l_pm} · 信息页 {i_pm}"]')
md.append(f'  HUB_API平台 --> AP["独立 API 平台产品主页 {n_ap} 个<br/>已排批次 {a_ap} · 待预筛 {p_ap} · 低量分流 {l_ap} · 信息页 {i_ap}"]')
md.append('  C_GoogleGemini -.-> GEMSEC["Gemini 其余 9 个子产品<br/>降为频道内段落，不独立发布<br/>google flow free 已测 KD 92.6，否掉独立页"]')
md.append('  PM -.-> E2["第 2 个 URL 候选（下载/取消/学生）<br/>登录簇已全部取消专页"]')
md.append('```')
md.append('')
md.append('## 口径')
md.append('')
md.append('- 结构图上的月均是该页**主打词**的表内美区月均（口径 1），不是页内全部已归属词的去重合计。')
md.append('- 当前全部六字段未核验，计划独立 URL 均尚未上线、当前 sitemap = 0。')
(out('structure-mermaid', 'md')).write_text('\n'.join(md), encoding='utf-8')
print('mermaid', n_pm, n_ap, 'quotes', ''.join(md).count('"'))

# ---------- changelog md ----------
cl = []
cl.append('# channel-split v9 相对 v8 的简要变更（2026-11-30 PST）')
cl.append('')
cl.append('依据：用户 t210u 批准哥飞对 v8 的三处改动。本轮**未跑**任何付费 KD / 搜索量 / SERP 查询。只写入哥飞 v8 复核已经给出的实测数字。')
cl.append('')
cl.append('## 批准的三处改动')
cl.append('')
cl.append('1. **Canva 频道主打词**由 `canva pro free trial`（18,100 / KD 31，B 档，曾钉在第 2 批并写一周后复核）改为 `canva pro price`（14,800 / 最新一月 6,600 / KD 23.2，A 档）。`canva pro free trial` 降为页内 H2，继续收长尾。按分数重排后 Canva 仍在第 2 批（第 1 批 7 页钉住不动），第 2 批可定稿，不再等一周复核。')
cl.append('2. **Gemini 家族只保留 2 个独立 URL**：频道页（`google ai pricing`）+ API/AI Studio 页（`google ai studio free tier`）。`google flow free` 写入哥飞实测 KD 92.6（极难）并否掉独立页，其余子产品仍为频道内段落。不补第 3 页。')
cl.append('3. **预筛难度不得填入 KD / KD档 A/B/C**。脚本加了断言：KD档只由主打词的哥飞/表内 KD 计算；预筛难度列本轮为空（预筛仍未跑）。积分按哥飞更正为一次 3 积分、最多 200 词（此前误估为 5）。预筛只用来砍明显偏高的词，过线词仍须精评拿真 KD 再分档。')
cl.append('')
cl.append('## 计划项（待验证，未跑付费查询）')
cl.append('')
cl.append('- Claude 三个主打词（claude price / claude coding pricing / claude api price）的前十网址重合度：**待验证**。哥飞已核实三组搜索量相互独立，量这一层可以做；网址重合度仍未测。')
cl.append('- google ai pricing vs google ai studio free tier 的前十网址重合度：**待验证**。若重合度高，把 AI Studio 并入 Gemini 频道页做段落。')
cl.append('- `google ai studio free tier` 表内月均仍为 5,400（不覆盖），判断用月均改为 1,600（哥飞：爆量拉高了月均，现 −74%）。批次排序用判断用月均，批次主打词合计仍用表内月均。')
cl.append('')
cl.append('## 批次主打词月均合计（口径 1）')
cl.append('')
# table
cl.append('| 批次 | 页数 | 有主打词月均的页数 | 主打词月均合计 |')
cl.append('|---|---:|---:|---:|')
for _, r in TOT.iterrows():
    cl.append(f"| {r['批次']} | {int(r['页数'])} | {int(r['有主打词月均的页数'])} | {r['主打词月均合计']:,.0f} |")
cl.append('')
cl.append(f'相对 v8 合计 {vol8:,.0f}，v9 合计 {vol9:,.0f}，差额 {vol9-vol8:,.0f}（主要是 Canva 主打词 18,100→14,800）。')
cl.append('')
cl.append('## 第 1–3 批页面')
cl.append('')
for b in ['第1批','第2批','第3批']:
    g = BT[BT['批次']==b]
    cl.append(f'### {b}')
    cl.append('')
    cl.append('| 序号 | 页面ID | 主打词 | 月均 | 判断用月均 | 最新一月 | KD | KD档 |')
    cl.append('|---:|---|---|---:|---:|---:|---:|---|')
    for _, r in g.iterrows():
        cl.append(f"| {int(r['序号'])} | {r['页面ID']} | {r['主打词']} | {fmt(r['月均'])} | {fmt(r.get('判断用月均', r['月均']))} | {fmt(r['最新一月'])} | {fmt(r['KD'])} | {r['KD档']} |")
    cl.append('')
cl.append('## 对比明细')
cl.append('')
cl.append('| 项目 | v8 | v9 | 说明 |')
cl.append('|---|---|---|---|')
for _, r in CHG.iterrows():
    def esc(x):
        return str(x).replace('|','\\|').replace('\n',' ')
    cl.append(f"| {esc(r['项目'])} | {esc(r['v8'])} | {esc(r['v9'])} | {esc(r['说明'])} |")
cl.append('')
cl.append('v8 原文件均未改写。')
(out('changelog', 'md')).write_text('\n'.join(cl), encoding='utf-8')
print('changelog written')

# ---------- workbook ----------
wb = Workbook()
# 说明
ws = wb.active
ws.title = '说明'
lines = [
    'channel-split v9 工作簿（2026-11-30 PST）',
    '相对 v8 的三处批准改动：Canva 主打词改为 canva pro price；Gemini 家族 2 个独立 URL；预筛难度不得填入 KD / KD档。',
    '批次合计口径：每页一个主打词的表内美区月均（口径 1），不是页内全部已归属词去重合计。',
    '判断用月均：仅 google ai studio free tier 按哥飞要求改为 1,600，用于批次排序；合计仍用表内月均 5,400。',
    '本轮未跑任何付费 KD / 搜索量 / SERP 查询。预筛未跑，预筛难度列为空。',
    '当前全部页面六字段未核验，当前 sitemap = 0。',
    '请勿覆盖 v8 文件。',
]
for i, line in enumerate(lines, 1):
    ws.cell(i, 1, line)
    ws.cell(i, 1).alignment = Alignment(wrap_text=True)
ws.column_dimensions['A'].width = 120

def add_df(title, df):
    ws = wb.create_sheet(title)
    if df is None or len(df)==0:
        ws.cell(1,1,'(空)')
        return
    # stringify nan
    x = df.copy()
    for r in dataframe_to_rows(x, index=False, header=True):
        ws.append(r)
    ws.freeze_panes = 'A2'
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        maxlen = 0
        for cell in col:
            if cell.value is not None:
                maxlen = max(maxlen, min(len(str(cell.value)), 40))
        ws.column_dimensions[letter].width = max(12, maxlen+2)

add_df('变更相对v8', CHG)
add_df('页面', P)
add_df('批次候选', BT)
add_df('批次主打词合计', TOT)
add_df('批次主打词明细', DET)
add_df('待验证重合度', OV)
add_df('预筛候选（未跑）', PRE)
add_df('降为段落', DEMOTED[['页面ID','产品实体','产品家族','主打词','主打词月均','主打词KD','KD档','承载页','v9变动']].copy() if len(DEMOTED) else DEMOTED)

wb.save(out('workbook', 'xlsx'))
print('workbook', out('workbook', 'xlsx'))
print('pages', len(P), 'batch pages', len(BT), 'head total', vol9)
print('batch2', list(BT[BT['批次']=='第2批']['页面ID']))
print('studio batch', BT[BT['页面ID']=='P-Gemini API / AI Studio'][['批次','月均','判断用月均']].to_string(index=False))
