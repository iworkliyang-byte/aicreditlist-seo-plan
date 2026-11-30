import pandas as pd, numpy as np, re, warnings; warnings.filterwarnings('ignore')
R=pd.read_pickle('r7.pkl'); P,BT,PEND,INFO,EP,C2,COV,NPD,K,MER,OUT,pend48,WA,SECT=[R[k] for k in ['P','BT','PEND','INFO','EP','C2','COV','NPD','K','MER','OUT','pend48','WA','SECT']]
fmt=lambda v: '' if v is None or (isinstance(v,float) and np.isnan(v)) or v=='' else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
kdt=lambda v: 'KD未查' if v is None or (isinstance(v,float) and np.isnan(v)) else fmt(v)
sh=lambda p: re.sub(r'^(CH|P|HUB)-','',p)
lv=P['层级'].value_counts()
ch=P[P['层级'].str.startswith('频道')]
newp=NPD[NPD['优惠情况'].notna()&(NPD['优惠情况']!='')]
def btab(df):
    L=['| 批次 | 页面 | 主打词 | 月均 | KD | 备注 |','|---|---|---|---|---|---|']
    for _,r in df.iterrows(): L.append(f"| {r['批次']} | {sh(r['页面ID'])} | {r['主打词'] or '—'} | {fmt(r['月均'])}{'（最新一月 '+fmt(r['最新一月'])+'）' if pd.notna(r['最新一月']) else ''} | {kdt(r['KD']) if r['主打词'] else '—'} | {r['依据']} |")
    return '\n'.join(L)
ep_page=EP[EP['建议形式'].str.startswith('专页候选')]; ep_wait=EP[EP['建议形式'].str.startswith('待补')]; ep_h2=EP[EP['建议形式'].str.startswith('H2')]
first=C2[C2['取舍'].str.startswith('首选')]
md=f"""# channel-split v7（2026-11-30 PST）

v7 吸收了哥飞对 v6 的复核意见，并执行用户 t199u / t200u 的决定。只新建 v7 文件，未覆盖任何旧版本。

## 0. 硬规则：优惠信息完整（用户 t199u）

> 这是 token / AI 优惠信息站。关键词可以覆盖不全，但**优惠信息必须完整**：每个产品都有产品主页；每一类优惠（价格、免费档、试用、学生、API 额度、优惠码）都有归处。

落实方式：
1. **每个产品一个产品主页**：{len(COV)} 个产品实体全部有主页，含本次新增的 30 个产品，以及 v6 并成卡片后恢复的 19 个。脚本会断言「每个实体都有页面、每个词只有一个归属页」，断言已通过。
2. **每个产品主页套固定的优惠模板**：价格 / 免费档 / 试用 / 学生 / API 额度 / 优惠码，六格全列。内容按官方信息填，官方没有的写「无」。这条不依赖关键词：表里没有词的产品也一样填（有 {(COV['表里有词的优惠类型']=='（无）').sum()} 个产品表里没有优惠词）。
3. **每类优惠有两条到达路径**：产品地图，每个产品一张优惠卡片；以及类型频道。

| 优惠类型 | 产品页段落 | 类型频道入口 |
|---|---|---|
| 价格与套餐 | 有 | 产品地图价格列 |
| 免费档 / 免费额度 / 免费 API | 有 | HUB-免费额度 |
| 免费试用 | 有 | 首页（Free Trials 清单） |
| 学生 / 教育 | 有 | HUB-学生 |
| API 额度 | 有 | HUB-API平台 + HUB-免费额度 |
| 优惠码 / 折扣 | 有 | 首页 H2 优惠码模块 |
| 新用户 / 首月 | 有 | HUB-新用户（noindex） |

4. **与哥飞「双层判据」的关系**：用户的完整规则优先于页面存在判据。所以没过第一层的页面**照样存在**，标成「信息完整页」：上线、承载优惠信息，但不进打词序列。共 {len(INFO)} 页。完整覆盖表见 coverage.csv。

## 1. 结构概要

- 独立 URL 共 {len(P)} 个：首页 1，类型频道 {lv.get('类型频道',0)}（免费额度 / 学生 / API 平台）+ 新用户 1（noindex），产品地图 1，**频道 6**（同时是核心产品主页），产品主页 {lv.get('产品主页',0)}。
- 状态分布：
  - 已排进候选批次 {len(BT)} 页。
  - **待补KD后定批次 {len(PEND)} 页（占 {len(PEND)/len(P):.0%}，如实标注）**。
  - 信息完整页 {len(INFO)} 页。
  - 新用户页 noindex 1 页。
- v6 的 38 个栏目 URL 全部取消，改成产品主页里的 H2 段落，一共 {len(SECT)} 个优惠段落（page-sections.csv）。
- 一个产品最多 2 个 URL：产品主页，加最多 1 个第 2 URL 候选（入口词专页或学生页）。第 2 URL 必须先验证与主页前十网址的重合度，重合度高就只做段落。候选共 {len(first)} 个，见第 5 节和 second-url-candidates.csv。

## 2. 按哥飞复核做的修改

| 哥飞意见 | v7 处理 |
|---|---|
| 门槛改双层判据 | 第一层：页内至少 1 个 KD≤40 的「品牌+意图」词，或 ≥3 个同族词合计月均 ≥100。第二层（发布顺序）看 KD 档和量。单一量线取消 |
| 权益页不并入上级 | v6 并成卡片的 19 页全部恢复为产品主页；栏目改成产品主页里的段落，不再并到聚合页 |
| 裸品牌词不做主打 | 主打词只从「品牌+价格/免费/优惠码」词里选，量再小也选（例如 pika ai pricing 30、trae ide pricing 10）。裸品牌词只进 Title 的品牌名部分、正文、面包屑和锚文本 |
| 口径统一 | 统一用**月均**。最新一月只作标注，目前只有哥飞实测过的词有，例如 chatgpt plans 月均 18,100、最新一月 33,100；free ai credits 按月均 110 记录 |
| chatgpt free o | 剔除（截断残词） |
| claude usage | 标为意图错配，不再做主打词；Claude 免费额度改成 CH-Claude 页里的段落 |
| 归组量存疑 | google ai plus subscription 90,500、canva student 110,000 标为疑似归组量，不进正式主打词；另加规则：同产品第 1 大优惠词 ≥20,000 且是第 2 名 10 倍以上，也标存疑 |
| chatgpt price plan | 弃用（异常月份拉高月均）；ChatGPT 主打 chatgpt plans（KD 47.4，候选第 6 批，不进前两批）；chatgpt pricing 的 KD 已更新为 63.1 |
| 一个产品最多 2 个 URL | 见第 1 节 |
| 前 12 个月只建 5–6 个频道 | 只建 6 个：Claude、ChatGPT、OpenAI API、Canva、Google Gemini、Microsoft Copilot。Cursor、Grok、Perplexity、GitHub Copilot 等 13 个 v6 频道改为产品主页，之后再升级 |
| 第 1 批 7 页、同一家族每批最多 1 页 | 照哥飞的表排第 1 批；后续批次也执行家族上限，频道下的子产品主页不早于频道页 |
| 批次表是候选序列 | 下表只是候选序列，不是发布承诺。10 页是每批上限，不是目标 |
| 首页定位词 | ai free trial 是定位词不是流量词（月均 880，一天不到 30 次）；优惠码用 H2，不抢 H1 |

另外两处：FLUX 页的 flux ai 系列词标为同名（flux.ai 是 PCB 设计工具）；主打词候选去掉 alternative、review、vs、reddit 类词。

## 3. 频道（6 个）

| 频道（= 核心产品主页） | 主打词 | 月均 | KD | 子产品主页数 | 候选批次 |
|---|---|---|---|---|---|
""" + '\n'.join(f"| {r['产品家族']} | {r['主打词']} | {fmt(r['主打词月均'])}{'（最新一月 '+fmt(r['主打词最新一月'])+'）' if pd.notna(r['主打词最新一月']) else ''} | {kdt(r['主打词KD'])} | {(P['上级']==r['页面ID']).sum()} | {r['候选批次']} |" for _,r in ch.iterrows()) + f"""

说明：
- Canva 的主打词按哥飞意见用 canva pro free trial。canva pro subscription（18,100 / KD 22.7）可以作过渡词或同义词。
- Gemini 的主打词改成 google ai pricing（1,000 / KD 33.9），因为 KD≤40 优先。v6 用的 google ai subscription 是 1,900 / KD 41.5。

## 4. 候选批次（不是发布承诺）

第 1 批 7 页，完全按哥飞的表。从第 2 批起：先放类型频道和产品地图（优惠信息完整的入口），之后按 KD 档 A→B→C 和「月均÷(KD+10)」排。同一家族每批最多 1 页；频道下的子产品主页不早于频道页；每批最多 10 页。尾部批次页数少，是因为 Google Gemini 家族有 10 个子产品，每批只能放 1 个。

{btab(BT[BT['批次']=='第1批'])}

第 2–4 批：

{btab(BT[BT['批次'].isin(['第2批','第3批','第4批'])])}

第 5 批之后共 {(~BT['批次'].isin(['第1批','第2批','第3批','第4批'])).sum()} 页，见 batches-candidate.csv。

**待补KD后定批次：{len(PEND)} 页**，主打词的 KD 未查。其中 {len(pend48)} 页含有本次已批准补查的 48 个词，补查完成后可以插进批次。**信息完整页：{len(INFO)} 页**，没过第一层，或表里没有带量的优惠词，照样上线承载优惠信息。

## 5. 高量入口词（登录 / 下载 / 取消 / 退款）方案（回答 t200u 第 4 问）

判定按产品、按簇（登录、下载/安装、取消/退款），用去重月均合计：

| 条件 | 页面形式 |
|---|---|
| 簇合计 ≥5,000，且（下载 / 取消簇内最低 KD ≤50；登录簇最大词 KD ≤40） | **专页**：「X 下载与安装指南 + 当前优惠」/「X 登录与账号指南 + 当前优惠」/「如何取消 X 订阅 / 退款 + 更便宜的方案与当前优惠」。计入「一个产品最多 2 个 URL」 |
| 簇合计 ≥5,000，但 KD 未查 | 量够专页，补 KD 后再定 |
| 簇合计 ≥5,000，但 KD 超线（登录 >40 / 其他 >50，前十基本是官网） | 主页 H2 段落 |
| 500–5,000 | 主页 H2 段落（单独锚点 + FAQ 结构化数据） |
| <500 | 官方入口模块 / FAQ |

apk、mod、破解类下载词全部剔除。

当前结果：专页候选 {len(ep_page)} 个（KD 已知达标的只有 2 个：**Canva 登录**，canva login 1,500,000 / KD 37.6；**Claude Code 下载/安装**，claude code install 22,200 / KD 45.6、claude coding download 18,100 / KD 38.6；其余 {len(ep_page)-2} 个需补 KD）；待补 KD 后判 {len(ep_wait)} 个；H2 段落 {len(ep_h2)} 个；其余进官方入口模块。

量够但 KD 超线、只做段落的例子：chatgpt login 1,500,000 / KD 64.1；claude log in 110,000 / 88.7；download cursor 33,100 / 54.5；how to cancel chatgpt subscription 22,200 / 62.4。

专页候选（KD 已知达标或待补）：
""" + '\n'.join(f"- {r['产品实体']} · {r['簇']}：簇合计 {fmt(r['簇去重月均'])}，最大词 {r['最大词']}（{fmt(r['最大词月均'])} / {kdt(r['最大词KD'])}）→ {r['建议形式']}" for _,r in pd.concat([ep_page,ep_wait]).iterrows()) + f"""

## 6. 新增产品（t200u 第 2 问）

37 个候选的处理：
- 剔除 Chub、Janitor（成人 / 灰色）。
- Jimeng 并入 Dreamina（新增 86 个词）。
- 10Web、Flair AI、Elementor AI、Hostinger AI 原本就有，v6 并成了卡片，v7 恢复为产品主页。
- **新建产品主页 30 个**。

只收有付费方案、免费档或优惠的产品。表里新产品的「品牌+价格/免费」词很少：多数新产品主打词待拓词，先作信息完整页；只有 Perchance、Turnitin、Harvey、Plaud、Retell AI、Mureka、Fyxer、NoteGPT 等少数产品有优惠词，进待补KD组。

存疑的产品：
- Turnitin、Harvey、Glean：没有个人方案或公开价。
- Perchance：完全免费，只算免费档。
- Beacons：AI 属性弱。
- PolyBuzz、Chai、Talkie、Replika：陪聊 / 陪伴类，上线前需核内容政策。
- Reface：换脸类，需核合规。
- JustDone：退款投诉多。
- Question AI：名字泛，词义易混。

「优惠情况」一列是按公开信息写的，**未逐项核验**，上线前要按官网核实。清单见 new-products.csv。

## 7. 48 个优先级 1 强词的付费 KD（t200u 第 1 问）

- 按以前批准过的流程跑：用户电脑上 .codex-work 里的哥飞 KD 工具，脚本只在新目录 `.codex-work/materials/grokbot/products165-kd48-20261130/` 写入；先查本地 KD 缓存（48 个都没有缓存），只查这 48 个词，每词上限 2 积分，批准上限 96 积分。
- **结果：0 个返回，扣费 0 积分。** 第一个词就被拒，接口原话：「今天的调用已到每日上限：今日已扣 10000 / 上限 10000 积分 …… 积分余额还有 2978 …… 每日上限在北京时间早上 8 点（UTC 0 点）清零（本次未扣费）」。今天的 10,000 积分是这台电脑上其他任务用掉的。
- 重置时间是北京时间 12/1 08:00，即 **PST 11/30 16:00**。到时用同一脚本重跑即可（`python run_kd48.py`），预计最多 96 积分，余额够。跑完后更新 v7 的主打词和批次。目前这 48 个词的 KD 全部是**未查**，没有当 0 处理。
- 48 个词与状态见 kd48-status.csv。其中 {int(K['是否当前主打词'].sum())} 个是 v7 当前的主打词，{len(pend48)} 个待补KD页含有这些词。

## 8. 待解决问题

1. 48 个词的 KD：待 PST 16:00 重置后重跑。
2. 待补KD 的 {len(PEND)} 页，以及入口词专页候选的 KD，都超出这次批准的范围，需要另行批准。
3. 新产品大多没有「品牌+价格/免费」词，需要拓词。属于付费操作，需要另行批准。
4. 第 2 URL 候选要先人工看前十重合度。
5. canva login 1,500,000 / KD 37.6 做专页是否可行，要看前十（疑似官网 + Instructure 教育登录）。
6. 双层判据 vs 优惠信息完整规则：v7 把用户规则放在上面，没过第一层的页作「信息完整页」照常上线。需要哥飞确认这样处理是否合适。
7. 尾部批次受家族上限影响页数很少（Gemini 家族 10 个子页，每批只能放 1 个）。可能需要放宽 Gemini 子页的家族上限，或者把部分子页并成段落。
8. 新产品的「优惠情况」未核验；陪聊、换脸类的合规问题待定。
9. 月均口径：表里的「美区月搜」来源有 v1 词表、拓词快照、导出值几种，都按月均处理；只有哥飞实测过的词有最新一月。

## 9. 结构图

{MER}

## 10. 文件
""" + '\n'.join(f"- `{v}`" for v in OUT.values())
open(OUT['report.md'],'w').write(md)
with pd.ExcelWriter(OUT['workbook.xlsx']) as xw:
    pd.DataFrame({'说明':md.split('\n')}).to_excel(xw,sheet_name='说明',index=False)
    for nm,df in [('候选批次',BT),('页面总表',P.drop(columns=[c for c in ['k','score'] if c in P.columns])),('页内优惠段落',SECT),('覆盖表',COV),('待补KD',PEND),('信息完整页',INFO),('入口词方案',EP),('第2URL候选',C2),('新产品',NPD),('KD48状态',K),('词归属',WA)]:
        df.to_excel(xw,sheet_name=nm,index=(nm=='词归属'))
print('ok',len(md))
