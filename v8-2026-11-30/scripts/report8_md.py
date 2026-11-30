# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, re, warnings
warnings.filterwarnings('ignore')
R = pd.read_pickle('r8.pkl')
P, BT, PEND, LOW, PRE, INFO, DEMOTED, EP, C2, COV, NPD, DRP, K, MER, OUT, WA, SECT, PSC, TRI, IX, COST_NOTE, DROP, entry_need = [
    R[k] for k in ['P','BT','PEND','LOW','PRE','INFO','DEMOTED','EP','C2','COV','NPD','DRP','K','MER','OUT','WA','SECT','PSC','TRI','IX','COST_NOTE','DROP','entry_need']
]
fmt = lambda v: '' if v is None or (isinstance(v, float) and np.isnan(v)) or v == '' else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
kdt = lambda v: 'KD未查' if v is None or (isinstance(v, float) and np.isnan(v)) else fmt(v)
sh = lambda p: re.sub(r'^(CH|P|HUB)-', '', p)
lv = P['层级'].value_counts()
ch = P[P['层级'].str.startswith('频道')]
indep = int(P['独立URL'].eq(True).sum())
nrec = len(P)
nkw = int(P['索引层'].str.startswith('打词页').sum())
ninfo = len(INFO)
nlow = len(LOW)
npre = len(PRE)
ndemo = int(P['独立URL'].eq(False).sum())
nprod = int(P['层级'].isin(['产品主页', '频道（= 核心产品主页）']).sum())
nprod_indep = int((P['层级'].isin(['产品主页', '频道（= 核心产品主页）']) & P['独立URL']).sum())
no_deal_words = int((COV['表里有词的优惠类型'] == '（无）').sum())
ep_page = EP[EP['建议形式'].str.startswith('专页')]
ep_login_h2 = EP[(EP['簇'] == '登录') & EP['建议形式'].str.startswith('H2')]
first = C2[C2['取舍'].str.startswith('首选')] if len(C2) else C2

def btab(df):
    L = ['| 批次 | 页面 | 主打词 | 月均 | KD | 备注 |', '|---|---|---|---|---|---|']
    for _, r in df.iterrows():
        vol = fmt(r['月均'])
        if pd.notna(r['最新一月']):
            vol += '（最新一月 ' + fmt(r['最新一月']) + '）'
        note = r['依据'] or ''
        if r.get('一周后复核'):
            note = (note + '；' if note else '') + str(r['一周后复核'])
        L.append(f"| {r['批次']} | {sh(r['页面ID'])} | {r['主打词'] or '—'} | {vol} | {kdt(r['KD']) if r['主打词'] else '—'} | {note} |")
    return '\n'.join(L)

# 频道表
ch_lines = ['| 频道（= 核心产品主页） | 主打词 | 月均 | KD | 独立子产品主页 | 候选批次 |', '|---|---|---|---|---|---|']
for _, r in ch.iterrows():
    kids = int(((P['上级'] == r['页面ID']) & P['独立URL']).sum())
    dem = int(((P['上级'] == r['页面ID']) & ~P['独立URL']).sum())
    ktxt = str(kids) + (f'（另 {dem} 个降为段落）' if dem else '')
    latest = f"（最新一月 {fmt(r['主打词最新一月'])}）" if pd.notna(r['主打词最新一月']) else ''
    ch_lines.append(f"| {r['产品家族']} | {r['主打词']} | {fmt(r['主打词月均'])}{latest} | {kdt(r['主打词KD'])} | {ktxt} | {r['候选批次']} |")

demo_lines = ['| 原产品页 | 原主打词 | 月均 | KD | 承载页 |', '|---|---|---|---|---|']
for _, r in P[P['独立URL'].eq(False)].sort_values('主打词月均', ascending=False).iterrows():
    demo_lines.append(f"| {sh(r['页面ID'])} | {r['主打词'] or '—'} | {fmt(r['主打词月均'])} | {kdt(r['主打词KD'])} | {r['承载页']} |")

pre_top = PRE.sort_values('主打词月均', ascending=False)
pre_lines = [f"- {sh(r['页面ID'])}：{r['主打词']}（{fmt(r['主打词月均'])} / KD未查）" for _, r in pre_top.iterrows()]
ent_lines = [f"- {r['产品实体']} · {r['簇']}：{r['最大词']}（{fmt(r['最大词月均'])} / KD未查）" for _, r in entry_need.iterrows()]
ep_ded_lines = []
for _, r in ep_page.sort_values('簇去重月均', ascending=False).iterrows():
    ep_ded_lines.append(f"- {r['产品实体']} · {r['簇']}：簇合计 {fmt(r['簇去重月均'])}，最大词 {r['最大词']}（{fmt(r['最大词月均'])} / {kdt(r['最大词KD'])}）→ {r['建议形式']}")

md = f'''# channel-split v8（2026-11-30 PST）

v8 按哥飞对 v7 的复核改，用户在 t202u 已确认「可以的，确定」。只新建 v8 文件，未覆盖任何旧版本。本次**没有发起任何付费查询**。

## 0. 硬规则（两套并存）

### 0.1 优惠信息完整（用户 t199u，保留）

> 这是 token / AI 优惠信息站。关键词可以覆盖不全，但**优惠信息必须完整**：每个在册产品都有页面记录；每一类优惠（价格、免费档、试用、学生、API 额度、优惠码）都有归处。

落实：
1. **在册产品 {nprod} 个**（v7 的 283 个减去不收的 4 个陪聊产品）全部有页面记录，含 9 个降为段落、不独立发布的 Gemini 子产品。脚本断言「每个在册实体都有记录、每个词只有一个归属页」，已通过。
2. **每个产品记录仍套六格模板**：价格 / 免费档 / 试用 / 学生 / API 额度 / 优惠码，官方没有的写「无」。表里没有优惠词的产品也一样填（现在有 {no_deal_words} 个）。
3. **每类优惠仍有两条到达路径**：产品地图卡片 + 类型频道。不收的四产品不进产品地图。

### 0.2 三层索引策略（哥飞 v7，已写入脚本断言）

产品逻辑完整 ≠ 搜索层该收。未核验不得发布、不得进 sitemap（sitemap = 提交给谷歌的网址清单）。

| 层 | 条件 | 计划索引 | 计划进 sitemap | 当前（全部六字段未核验） |
|---|---|---|---|---|
| 打词页 | 过第一层判据，已排进批次 | 索引 | 是（核验通过并上线后） | noindex / 不上线，不进 sitemap。共 {nkw} 页 |
| 已核验信息页 | 六字段全部按官网核实，有核验日期和官方出处 | 索引 | 是 | **目前 0 页**（还没有一页完成核验） |
| 待核验页 | 六字段未核，或表里没有带量的优惠词 | noindex 或不上线 | 否 | 信息完整页 {ninfo}、低量分流 {nlow}、待预筛 {npre}，全部 noindex / 不上线 |
| 导航 noindex | 新用户页 | noindex | **否（永久不进 sitemap）** | 已断言 |
| 降为段落 | Gemini 家族被砍掉的子产品 | 不上线独立 URL | 否 | {ndemo} 条记录，内容写入承载页 |

脚本断言已通过：当前进 sitemap 的页数为 0；所有未核验页、全部 {ninfo} 个信息完整页、新用户页、降为段落页都不进 sitemap；{nkw} 个打词页只在「核验通过并上线后」才计划进 sitemap。

**验证是真实瓶颈**：约 279 个产品记录 × 六字段，按以前估的每页 2–3 小时，仍是数百小时人工。没核验就不上线，不编「优惠情况」。

## 1. 结构概要

- 页面记录 {nrec} 条；**计划独立 URL {indep} 个**（v7 是 289 个 URL）：首页 1，类型频道 3 + 新用户 1（noindex，不进 sitemap），产品地图 1，频道 6，独立产品主页 {int(lv.get('产品主页', 0) - ndemo)}。另有 {ndemo} 条产品记录降为段落，不占独立 URL。
- 状态分布（只计独立 URL / 记录去向）：
  - 已排进候选批次 {len(BT)} 页（打词页）。
  - 待批量预筛后定批次 {npre} 页（原 163 页里主打词月均 ≥200 的，已去掉 Gemini 降级页）。
  - 低量分流 {nlow} 页（主打词月均 <200，不查 KD，作段落或信息层）。
  - 信息完整页 {ninfo} 页（v7 的 51 页减去 4 个不收产品），当前全部 noindex / 不上线。
  - 新用户页 noindex 1 页，不进 sitemap。
  - 降为段落 {ndemo} 页。
- v6 的栏目 URL 不再恢复。页内优惠段落仍见 page-sections.csv（{len(SECT)} 条；降为段落的产品，段落改写到承载页）。
- 一个产品最多 2 个独立 URL。登录簇**全部取消专页**。第 2 URL 只保留下载 / 安装、取消 / 退款、学生。候选首选 {len(first)} 个，见第 5 节。

## 2. 按哥飞 v7 复核做的修改（用户 t202u 批准）

| 哥飞意见 | v8 处理 |
|---|---|
| canva login 实测 62.9 / 91.8，不做专页；登录簇一律不专页 | 已把 canva login 的 KD 从 37.6 改为 **62.9**（品牌口径；常规口径 91.8 写入备注）。所有登录簇改为产品页 H2 段落 + 官方入口模块。12 个原专页候选里的登录类全部划掉 |
| 下载 / 安装可做专页；claude code install 27,100 / 45.6 确认 | 保留 Claude Code 安装专页。表内月均仍是 22,200，未覆盖；最新一月与哥飞实测月均记为 27,100 |
| 取消 / 退款优先，门槛 KD≤55 | 已改门槛（原 50）。how to cancel chatgpt subscription 22,200 / 64.1 仍做段落 |
| Canva 移出第 1 批，Grok 补位；Canva 放第 2–3 批，一周后复核主打词 | 第 1 批改为 Grok（grok price 5,400 / KD 0）。Canva 钉在第 2 批，标注一周后复核。canva pro subscription 不得作过渡主词（本表可选过渡词改为 canva pro price 14,800 / 23.2，仅列出，复核前不作承诺） |
| ChatGPT 改第 3 批 | 已从第 6 批提前到第 3 批（chatgpt plans 月均 18,100，最新一月 33,100，+71%；KD 47.4 不能进第 1 批） |
| github copilot price 趋势 −48%，保留第 1 批，一周后复核 | 已标注。最新一月 5,400（月均仍 8,100） |
| 51 个信息完整页起步全部 noindex，六字段核验通过才放开；写进脚本断言 | 现为 {ninfo} 页（减掉 4 个不收产品），当前全部 noindex / 不上线 / 不进 sitemap。打词页同样要先核验再发布 |
| 新用户页不进 sitemap | 已断言，计划与当前都不进 |
| 不收 PolyBuzz、Chai、Talkie、Replika | 已从产品地图和页面方案中移除，词标为剔除。见 dropped-products.csv |
| Gemini 家族砍到 3 页，上限不动 | 保留 CH-Google Gemini（google ai pricing 1,000 / 33.9，最新一月 1,600）和 P-Gemini API / AI Studio（google ai studio free tier 5,400 / 39.1）。**v7 已把 Gemini API 与 AI Studio 并成 1 页，故命名保留项实际是 2 个独立 URL。** 其余 9 个降为频道内段落（含 Veo 720 / KD 0、Google Antigravity 1,300 / 35.9、Google Flow free 5,400 待补KD）。是否再留第 3 页，请哥飞确认 |
| 163 页先按月均 <200 不查 KD，其余一次批量预筛，不要逐词精评 | 去掉 Gemini 降级页后，剩 159 页：{nlow} 页低量分流不查 KD，{npre} 页列入一次预筛名单。**本次未跑预筛，也未跑 KD48。** 积分估计见第 7 节 |

v7 已采纳、本轮保持不变的：双层判据、裸品牌词不做主打、统一月均口径、一个产品最多 2 个 URL、只建 6 个频道、每批最多 10 页、同一家族每批最多 1 页、频道下的子页不早于频道、批次表只是候选序列、首页 ai free trial 是定位词不是流量词。

## 3. 频道（6 个）

{chr(10).join(ch_lines)}

说明：
- Canva 主打词仍暂用 canva pro free trial（月均 18,100，最新一月 1,600），一周后复核；若确认真掉，改成定位词，免费试用和学生放页内，不强争 head。
- Gemini 主打词继续用 google ai pricing。哥飞本轮实测确认 gemini pricing（8,100 / KD 70.7，前八名五席 Google 自有域名）打不动，这处不改。
- ChatGPT 在第 3 批，不进第 1 批。

## 4. 候选批次（不是发布承诺）

第 1 批仍是 7 页，按批准后的名单：撤 Canva、补 Grok；GitHub Copilot 留在第 1 批并标注一周后复核。从第 2 批起：类型频道和产品地图仍提前；Canva 钉在第 2 批，ChatGPT 钉在第 3 批；其余按 KD 档 A→B→C 和「月均÷(KD+10)」排。同一家族每批最多 1 页；子产品不早于频道；每批最多 10 页。

第 1 批：

{btab(BT[BT['批次']=='第1批'])}

第 2–3 批：

{btab(BT[BT['批次'].isin(['第2批','第3批'])])}

第 4 批及以后共 {int((~BT['批次'].isin(['第1批','第2批','第3批'])).sum())} 页，见 batches-candidate.csv。其中 Gemini 频道在第 7 批，Gemini API / AI Studio 在第 8 批（晚于频道）。

**待预筛 {npre} 页，低量分流 {nlow} 页，信息完整页 {ninfo} 页（当前全部不上线）。**

## 5. 入口词（登录 / 下载 / 取消 / 退款）

规则按簇拆开，不再用同一道门槛：

| 簇 | 规则 |
|---|---|
| 登录 | **一律不做专页**，只做产品页 H2 段落 + 官方入口模块。理由：导航意图、官方独占，变现价值接近零。canva login 1,500,000 / 62.9（品牌）/ 91.8（常规），天花板第 7，已不达标 |
| 下载 / 安装 | 簇合计 ≥5,000 且簇内最低 KD≤50 可做专页（计入 2 个 URL）；KD 未查先列候选；超线或 500–5,000 做 H2；<500 做官方入口模块。claude code install 已确认 |
| 取消 / 退款 | 同样量线，门槛放宽到 **KD≤55**（想省钱的人转化最高）。how to cancel chatgpt subscription 22,200 / 64.1 做段落，不做专页 |

apk、mod、破解类下载词仍全部剔除。

当前专页候选 {len(ep_page)} 个（登录 0 个；KD 已知达标 1 个：Claude Code 安装；其余 {len(entry_need)} 个下载/取消待补 KD，已列入预筛附单，本次未查）：

{chr(10).join(ep_ded_lines)}

第 2 URL 首选 {len(first)} 个（Canva 学生、ChatGPT / CapCut / Claude Code / Codex / Grok / Gemini 下载、Grammarly 取消、Perplexity 学生）。上线前仍要先看与主页前十网址的重合度（SERP 重合度 = 两个词谷歌前 10 个结果重叠多少，重叠多就合并成一页）。

## 6. 不收的产品，以及 Gemini 降为段落的页

不收（已移出方案，用户已批准）：

| 产品 | 理由 |
|---|---|
| PolyBuzz、Chai、Talkie、Replika | 与「官方价格与权益」主题无关；六字段多数只能写「无」，做出来是薄页；内容政策与 AdSense / 支付通道风险；本身优惠极少 |

这 4 个产品在 v7 都是信息完整页，现已不进覆盖表。词已标剔除（{int((WA['v8归属页'].astype(str).str.startswith('剔除：v8 陪聊')).sum())} 个词）。

Gemini 家族降为段落的 9 页（记录保留，内容写入 CH-Google Gemini，不独立发布）：

{chr(10).join(demo_lines)}

其中 Google Flow free（5,400，KD未查）、Veo price（720 / KD 0）、Google Antigravity pricing（1,300 / 35.9）量或难度看起来不差，但按「砍到 3 页、其余全部降为段落」执行。若哥飞认为应补第 3 个独立 URL，这三个是最接近的候选。

新增产品其余处理同 v7：Chub / Janitor 仍剔除；Jimeng 并入 Dreamina；26 个新产品主页仍在（30−4）。「优惠情况」未逐项核验，上线前必须按官网核实，未核验不发布。Reface（换脸）、JustDone、Question AI、Turnitin / Harvey / Glean、Perchance、Beacons 的存疑标记仍保留。

## 7. KD48 与 163 页分流（均未跑付费查询）

**48 个已批准的优先词：** 状态与 v7 相同，0 个返回，扣费 0。接口每日上限在北京时间 12/1 08:00 清零，即 **PST 11/30 16:00**。例行任务计划在 **PST 16:10** 用原脚本重跑，预计最多 96 积分（每词上限 2 积分）。跑完后再更新主打词和批次。这 48 个词目前全部是 **KD未查**，没有当 0。其中 {int(K['是否当前主打词'].sum())} 个仍是当前主打词，{int(K['所在页是否预筛候选'].sum())} 个落在本次预筛页上。

**原 163 页待补 KD 的分流**（口径：该页**主打词月均**，不是页内全部词的去重合计；已去掉 4 个 Gemini 降级且原属待补 KD 的页）：

| 分流 | 页数 | 处理 |
|---|---|---|
| 主打词月均 <200 | {nlow} | 不查 KD，作产品主页段落或归入信息层。记录保留，当前 noindex / 不上线 |
| 主打词月均 ≥200 | {npre} | 一次批量难度预筛的候选名单（见 prescreen-candidates.csv） |

预筛名单：{npre} 个页面主打词，外加 {len(entry_need)} 个下载/取消专页候选，共 {npre + len(entry_need)} 个词。哥飞预计预筛后再精评、排批次的大约 20–30 页，40–60 是他当时对整段分流的估计。

**积分估计（不是官方定价，本次未跑）：** {COST_NOTE}

不要逐词精评这 {npre} 页。等每日上限重置、用户确认预筛后，再跑一次批量预筛，不要在重置前跑。

主打词月均 ≥200 的 {npre} 页：

{chr(10).join(pre_lines)}

入口词附单：

{chr(10).join(ent_lines)}

## 8. 待解决与请哥飞再看的问题

1. KD48 待 PST 16:10 例行重跑；预筛名单已列出，**尚未批准、尚未执行**。
2. Gemini 独立 URL 实际是 2 页（订阅 + 已合并的 API/AI Studio），与「保留 3 页」的字面差 1 页。要不要从 Veo / Antigravity / Google Flow 里补 1 页？
3. Canva、GitHub Copilot 主打词一周后复核。
4. 第 2 URL 仍要先人工看前十重合度。
5. 六字段核验是上线瓶颈；第 1 批 7 页也要先核验再发布。
6. **建站技术栈请哥飞给建议**（详见提交给哥飞的草稿）：2026-11-10 曾为了非技术站长能在后台改优惠，倾向托管 WordPress；但哥飞教程一贯推荐 GitHub + Vercel + Cloudflare，并且他在短剧导航站明确说过选型。用户还记得「当时哥飞说用另外的方案」。备选还包括现成的哥飞建站引擎。
7. 新产品多数仍缺「品牌+价格/免费」词，拓词属付费操作，需另行批准。
8. 月均口径不变：表内美区月搜按月均；只有哥飞实测过的词有最新一月。claude code install 的表内月均 22,200 与实测 27,100 并存，未用实测覆盖表内月均。

## 9. 结构图

{MER}

## 10. 文件
''' + '\n'.join(f"- `{v}`" for k, v in OUT.items() if k != 'gefei-msg') + f"\n- `{OUT['gefei-msg']}`\n"

open(OUT['report.md'], 'w').write(md)

# ---- 给哥飞的草稿 ----
msg = f'''哥飞好，v8 已按您对 v7 的复核改完（站长已确认），麻烦再看一下：
https://github.com/iworkliyang-byte/aicreditlist-seo-plan/tree/main/v8-2026-11-30
（先看 channel-split-v8-report-2026-11-30-PST.md，明细在 csv 和 xlsx。仓库文件夹待上传。）

按您意见改的：
1. canva login 已改为您实测的 62.9（品牌）/ 91.8（常规），标为不达标；登录簇全部取消专页，只做产品页 H2 + 官方入口模块。下载/安装专页保留，claude code install 按您确认的 27,100 / 45.6 列入。取消/退款门槛改为 KD≤55；how to cancel chatgpt subscription 22,200 / 64.1 仍做段落。
2. 第 1 批撤 Canva、补 Grok（grok price 5,400 / KD 0），仍是 7 页。Canva 钉在第 2 批，主打词一周后复核（最新一月 1,600，趋势 −52%）；canva pro subscription 不再作过渡主词。ChatGPT 从第 6 批改到第 3 批。github copilot price 留在第 1 批，已标注一周后复核（趋势 −48%，最新一月 5,400）。
3. 三层索引已写成脚本断言：打词页核验通过后索引并进 sitemap；已核验信息页同样；待核验页 noindex / 不上线，不进 sitemap。信息完整页现为 {ninfo} 个（原 51 减去 4 个不收产品），起步全部 noindex。新用户页计划与当前都不进 sitemap。当前进 sitemap 的页数是 0（六字段尚未核验）。产品记录仍保留，未核验的不发布。
4. PolyBuzz、Chai、Talkie、Replika 已不收，移出产品地图。
5. Gemini 家族：保留订阅页（google ai pricing 1,000 / 33.9）和 P-Gemini API / AI Studio（v7 已合并为 1 页，google ai studio free tier 5,400 / 39.1）。其余 9 个降为频道内段落（含 veo price 720 / KD 0、google antigravity pricing 1,300 / 35.9、google flow free 5,400 待补KD）。您原话是「保留 3 页」，但 API 与 AI Studio 在 v7 已是同一页，所以现在独立 URL 是 2 页。是否需要再留第 3 页，请您定。
6. 原 163 页已按主打词月均分流：<{nlow} 字面是 {nlow} 页 <200，不查 KD；{npre} 页 ≥200，加上 {len(entry_need)} 个下载/取消专页候选，共 {npre + len(entry_need)} 个词列为一次批量预筛名单。本次没有跑付费查询。预筛积分是根据本机其他项目里 bulk_keyword_difficulty 的回执推算的：单次一律 5 积分（观测 7–56 词/次），您说过一次可筛 200 词，54 个词一次能跑完，故估计 5 积分；这不是官方定价。48 个已批准的精评词仍待今晚重置后重跑（每词上限 2 积分，上限 96）。

请您再看：以上是否妥当；Gemini 要不要补第 3 个独立 URL；预筛名单和积分估计是否可用。

另外想请教建站方案。2026-11-10 曾经倾向托管 WordPress，主要是因为站长非技术出身，需要能在后台改优惠信息和核验日期。但站长记得您当时说用另外的方案；您的教程里也一贯推荐 GitHub + Vercel + Cloudflare 做静态站。

您在短剧导航站给过明确选型（对话「第 11 轮」正式回复，原文已核对），大意是：
- 框架：Next.js App Router + 静态生成（备选 Astro）。几百上千页是同一模板 × 不同数据，静态生成最省；框架本身不是 SEO 变量，输出完整 HTML 才是。
- 内容：仓库内结构化 JSON/MDX，一实体一文件（备选再上 Supabase）。字段固定、AI 可批量写、Git 可回滚；数据模型选错才会全部重做。
- 部署：GitHub + Vercel 自动部署；域名 DNS 放 Cloudflare，和部署解耦。
- 评论以后再加：先 Cusdis，再视需求上 Supabase；不要用 Giscus。社区如要做，必须独立子域（如 Discourse），主站不索引这些 UGC 页。
- 您原话：「WordPress 唯一真实的优势是自带评论和可视化编辑；恰好这两条对你都不重要。」「别为了『以后加评论』选 WordPress——这是代价最高的一个理由。」

本站和短剧导航有相似处，也有不同处，想请您判断同一套是否适用：
- 相似：一批模板页 × 多条产品数据（约 279 条产品记录，六字段；另有三层索引、第 1 批先上 7 页）；优惠要经常改，还要记下核验日期和官方出处；未核验的不能进 sitemap。
- 不同：站长本人非技术，最关心的是「以后自己能改优惠和核验日期」，不一定能直接改仓库里的 JSON。这也是当初考虑 WordPress 的唯一原因。

我们还有一个现成的「哥飞建站引擎」（后台在 https://gefeisites.iworkliyang.workers.dev，Cloudflare Workers）。

请您建议：aicreditlist 是否仍应按短剧导航那套（Next.js 静态生成 + 仓库内结构化数据 + GitHub + Vercel + Cloudflare DNS）来做？如果站长需要轻量的可视化编辑，您更建议哪一种路径——Git 系 CMS、Supabase 后台，还是用现成的哥飞建站引擎？有没有应该明确不要用 WordPress 的理由，或相反、在这种「非技术站长要经常改价格」的场景下 WordPress 仍可接受的条件？

谢谢！
'''
# 修一下分流那句可能的笔误
msg = msg.replace(f'<{nlow} 字面是 {nlow} 页 <200', f'{nlow} 页月均 <200')
open(OUT['gefei-msg'], 'w').write(msg)

with pd.ExcelWriter(OUT['workbook.xlsx']) as xw:
    pd.DataFrame({'说明': md.split('\n')}).to_excel(xw, sheet_name='说明', index=False)
    for nm, df in [
        ('候选批次', BT), ('页面总表', P.drop(columns=[c for c in ['k', 'score'] if c in P.columns])),
        ('三层索引', IX), ('页内优惠段落', SECT), ('覆盖表', COV),
        ('待预筛', PEND), ('待补KD分流', TRI), ('预筛候选词', PSC),
        ('低量分流', LOW), ('信息完整页', INFO), ('降为段落', P[P['独立URL'].eq(False)]),
        ('入口词方案', EP), ('第2URL候选', C2), ('新产品', NPD), ('不收产品', DRP),
        ('KD48状态', K), ('词归属', WA),
    ]:
        df.to_excel(xw, sheet_name=nm, index=(nm == '词归属'))
print('ok md', len(md), 'msg', len(msg), 'xlsx', OUT['workbook.xlsx'])
