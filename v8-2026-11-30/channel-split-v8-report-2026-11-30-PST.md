# channel-split v8（2026-11-30 PST）

v8 按哥飞对 v7 的复核改，用户在 t202u 已确认「可以的，确定」。只新建 v8 文件，未覆盖任何旧版本。本次**没有发起任何付费查询**。

## 0. 硬规则（两套并存）

### 0.1 优惠信息完整（用户 t199u，保留）

> 这是 token / AI 优惠信息站。关键词可以覆盖不全，但**优惠信息必须完整**：每个在册产品都有页面记录；每一类优惠（价格、免费档、试用、学生、API 额度、优惠码）都有归处。

落实：
1. **在册产品 279 个**（v7 的 283 个减去不收的 4 个陪聊产品）全部有页面记录，含 9 个降为段落、不独立发布的 Gemini 子产品。脚本断言「每个在册实体都有记录、每个词只有一个归属页」，已通过。
2. **每个产品记录仍套六格模板**：价格 / 免费档 / 试用 / 学生 / API 额度 / 优惠码，官方没有的写「无」。表里没有优惠词的产品也一样填（现在有 35 个）。
3. **每类优惠仍有两条到达路径**：产品地图卡片 + 类型频道。不收的四产品不进产品地图。

### 0.2 三层索引策略（哥飞 v7，已写入脚本断言）

产品逻辑完整 ≠ 搜索层该收。未核验不得发布、不得进 sitemap（sitemap = 提交给谷歌的网址清单）。

| 层 | 条件 | 计划索引 | 计划进 sitemap | 当前（全部六字段未核验） |
|---|---|---|---|---|
| 打词页 | 过第一层判据，已排进批次 | 索引 | 是（核验通过并上线后） | noindex / 不上线，不进 sitemap。共 69 页 |
| 已核验信息页 | 六字段全部按官网核实，有核验日期和官方出处 | 索引 | 是 | **目前 0 页**（还没有一页完成核验） |
| 待核验页 | 六字段未核，或表里没有带量的优惠词 | noindex 或不上线 | 否 | 信息完整页 47、低量分流 114、待预筛 45，全部 noindex / 不上线 |
| 导航 noindex | 新用户页 | noindex | **否（永久不进 sitemap）** | 已断言 |
| 降为段落 | Gemini 家族被砍掉的子产品 | 不上线独立 URL | 否 | 9 条记录，内容写入承载页 |

脚本断言已通过：当前进 sitemap 的页数为 0；所有未核验页、全部 47 个信息完整页、新用户页、降为段落页都不进 sitemap；69 个打词页只在「核验通过并上线后」才计划进 sitemap。

**验证是真实瓶颈**：约 279 个产品记录 × 六字段，按以前估的每页 2–3 小时，仍是数百小时人工。没核验就不上线，不编「优惠情况」。

## 1. 结构概要

- 页面记录 285 条；**计划独立 URL 276 个**（v7 是 289 个 URL）：首页 1，类型频道 3 + 新用户 1（noindex，不进 sitemap），产品地图 1，频道 6，独立产品主页 264。另有 9 条产品记录降为段落，不占独立 URL。
- 状态分布（只计独立 URL / 记录去向）：
  - 已排进候选批次 69 页（打词页）。
  - 待批量预筛后定批次 45 页（原 163 页里主打词月均 ≥200 的，已去掉 Gemini 降级页）。
  - 低量分流 114 页（主打词月均 <200，不查 KD，作段落或信息层）。
  - 信息完整页 47 页（v7 的 51 页减去 4 个不收产品），当前全部 noindex / 不上线。
  - 新用户页 noindex 1 页，不进 sitemap。
  - 降为段落 9 页。
- v6 的栏目 URL 不再恢复。页内优惠段落仍见 page-sections.csv（786 条；降为段落的产品，段落改写到承载页）。
- 一个产品最多 2 个独立 URL。登录簇**全部取消专页**。第 2 URL 只保留下载 / 安装、取消 / 退款、学生。候选首选 9 个，见第 5 节。

## 2. 按哥飞 v7 复核做的修改（用户 t202u 批准）

| 哥飞意见 | v8 处理 |
|---|---|
| canva login 实测 62.9 / 91.8，不做专页；登录簇一律不专页 | 已把 canva login 的 KD 从 37.6 改为 **62.9**（品牌口径；常规口径 91.8 写入备注）。所有登录簇改为产品页 H2 段落 + 官方入口模块。12 个原专页候选里的登录类全部划掉 |
| 下载 / 安装可做专页；claude code install 27,100 / 45.6 确认 | 保留 Claude Code 安装专页。表内月均仍是 22,200，未覆盖；最新一月与哥飞实测月均记为 27,100 |
| 取消 / 退款优先，门槛 KD≤55 | 已改门槛（原 50）。how to cancel chatgpt subscription 22,200 / 64.1 仍做段落 |
| Canva 移出第 1 批，Grok 补位；Canva 放第 2–3 批，一周后复核主打词 | 第 1 批改为 Grok（grok price 5,400 / KD 0）。Canva 钉在第 2 批，标注一周后复核。canva pro subscription 不得作过渡主词（本表可选过渡词改为 canva pro price 14,800 / 23.2，仅列出，复核前不作承诺） |
| ChatGPT 改第 3 批 | 已从第 6 批提前到第 3 批（chatgpt plans 月均 18,100，最新一月 33,100，+71%；KD 47.4 不能进第 1 批） |
| github copilot price 趋势 −48%，保留第 1 批，一周后复核 | 已标注。最新一月 5,400（月均仍 8,100） |
| 51 个信息完整页起步全部 noindex，六字段核验通过才放开；写进脚本断言 | 现为 47 页（减掉 4 个不收产品），当前全部 noindex / 不上线 / 不进 sitemap。打词页同样要先核验再发布 |
| 新用户页不进 sitemap | 已断言，计划与当前都不进 |
| 不收 PolyBuzz、Chai、Talkie、Replika | 已从产品地图和页面方案中移除，词标为剔除。见 dropped-products.csv |
| Gemini 家族砍到 3 页，上限不动 | 保留 CH-Google Gemini（google ai pricing 1,000 / 33.9，最新一月 1,600）和 P-Gemini API / AI Studio（google ai studio free tier 5,400 / 39.1）。**v7 已把 Gemini API 与 AI Studio 并成 1 页，故命名保留项实际是 2 个独立 URL。** 其余 9 个降为频道内段落（含 Veo 720 / KD 0、Google Antigravity 1,300 / 35.9、Google Flow free 5,400 待补KD）。是否再留第 3 页，请哥飞确认 |
| 163 页先按月均 <200 不查 KD，其余一次批量预筛，不要逐词精评 | 去掉 Gemini 降级页后，剩 159 页：114 页低量分流不查 KD，45 页列入一次预筛名单。**本次未跑预筛，也未跑 KD48。** 积分估计见第 7 节 |

v7 已采纳、本轮保持不变的：双层判据、裸品牌词不做主打、统一月均口径、一个产品最多 2 个 URL、只建 6 个频道、每批最多 10 页、同一家族每批最多 1 页、频道下的子页不早于频道、批次表只是候选序列、首页 ai free trial 是定位词不是流量词。

## 3. 频道（6 个）

| 频道（= 核心产品主页） | 主打词 | 月均 | KD | 独立子产品主页 | 候选批次 |
|---|---|---|---|---|---|
| Canva | canva pro free trial | 18,100（最新一月 1,600） | 31 | 0 | 第2批 |
| ChatGPT | chatgpt plans | 18,100（最新一月 33,100） | 47.4 | 1 | 第3批 |
| Claude | claude price | 49,500 | 0 | 2 | 第1批 |
| Google Gemini | google ai pricing | 1,000（最新一月 1,600） | 33.9 | 1（另 9 个降为段落） | 第7批 |
| Microsoft Copilot | microsoft 365 copilot price | 6,600 | 11 | 2 | 第2批 |
| OpenAI API | openai api price | 12,100 | 0 | 0 | 第1批 |

说明：
- Canva 主打词仍暂用 canva pro free trial（月均 18,100，最新一月 1,600），一周后复核；若确认真掉，改成定位词，免费试用和学生放页内，不强争 head。
- Gemini 主打词继续用 google ai pricing。哥飞本轮实测确认 gemini pricing（8,100 / KD 70.7，前八名五席 Google 自有域名）打不动，这处不改。
- ChatGPT 在第 3 批，不进第 1 批。

## 4. 候选批次（不是发布承诺）

第 1 批仍是 7 页，按批准后的名单：撤 Canva、补 Grok；GitHub Copilot 留在第 1 批并标注一周后复核。从第 2 批起：类型频道和产品地图仍提前；Canva 钉在第 2 批，ChatGPT 钉在第 3 批；其余按 KD 档 A→B→C 和「月均÷(KD+10)」排。同一家族每批最多 1 页；子产品不早于频道；每批最多 10 页。

第 1 批：

| 批次 | 页面 | 主打词 | 月均 | KD | 备注 |
|---|---|---|---|---|---|
| 第1批 | HOME | ai free trial | 880（最新一月 1,300） | 15.3 | 前轮实测：前十有 DR 1、DR 5 的弱站 |
| 第1批 | 免费额度 | free ai credits | 110（最新一月 320） | 24.8 | 给站点一个权益侧的定位信号 |
| 第1批 | Claude | claude price | 49,500 | 0 | 前轮实测：前十 9 席全第三方，最弱 DR 9 / 14 个月 |
| 第1批 | OpenAI API | openai api price | 12,100 | 0 | 前轮实测：第 1 名全站仅 512 流量 |
| 第1批 | Perplexity | perplexity pricing | 2,900 | 10.8 | 盘面最干净 |
| 第1批 | GitHub Copilot | github copilot price | 8,100（最新一月 5,400） | 24.3 | 官方占 3 席，可争位约 7 个；哥飞 v7：趋势 −48%（8,100→5,400，峰值 14,800），保留第 1 批，一周后复核；一周后复核主打词（趋势 −48%） |
| 第1批 | Grok | grok price | 5,400 | 0 | 哥飞 v7：补位 Canva；grok price 5,400 / KD 0 |

第 2–3 批：

| 批次 | 页面 | 主打词 | 月均 | KD | 备注 |
|---|---|---|---|---|---|
| 第2批 | Canva | canva pro free trial | 18,100（最新一月 1,600） | 31 | 哥飞 v7：移出第 1 批，降到第 2–3 批（本表钉在第 2 批）；主打词 canva pro free trial 最新一月 1,600、趋势 −52%，一周后复核；canva pro subscription 不能当过渡主词；一周后复核主打词（最新一月 1,600，趋势 −52%；若确认真掉，改成定位词 + 页内承载免费试用与学生，不强争 head） |
| 第2批 | 学生 | ai student discounts | 320 | 32.4 | 类型频道：优惠信息完整的入口，提前 |
| 第2批 | API平台 | cheapest llm api | 260 | 35.8 | 类型频道：优惠信息完整的入口，提前 |
| 第2批 | 产品地图 | — |  | — | 导航页：优惠信息完整的入口 |
| 第2批 | Claude Code | claude coding pricing | 33,100 | 5.1 |  |
| 第2批 | CapCut | is capcut free | 14,800 | 29.4 |  |
| 第2批 | Microsoft Copilot | microsoft 365 copilot price | 6,600 | 11 |  |
| 第2批 | Cursor | cursor price | 9,900 | 29.7 |  |
| 第2批 | Kimi | kimi price | 1,000 | 3.9 |  |
| 第2批 | AWS Bedrock | aws bedrock price | 2,400 | 26.1 |  |
| 第3批 | ChatGPT | chatgpt plans | 18,100（最新一月 33,100） | 47.4 | 哥飞 v7：从第 6 批提前到第 3 批（chatgpt plans 18,100→33,100，+71%；KD 47.4 不能进第 1 批） |
| 第3批 | Claude API | claude api price | 8,100 | 26.2 |  |
| 第3批 | Copilot Studio | microsoft copilot studio price | 1,000 | 0 |  |
| 第3批 | Midjourney | midjourney costs | 590 | 2.9 |  |
| 第3批 | Replit | replit cost | 390 | 0 |  |
| 第3批 | MiniMax | minimax price | 390 | 0.3 |  |
| 第3批 | Kiro | kiro price | 1,300 | 27.3 |  |
| 第3批 | Qwen | qwen price | 480 | 4.4 |  |
| 第3批 | Azure OpenAI | azure openai service pricing | 590 | 18.3 |  |
| 第3批 | Windsurf | windsurf price | 590 | 24.4 |  |

第 4 批及以后共 42 页，见 batches-candidate.csv。其中 Gemini 频道在第 7 批，Gemini API / AI Studio 在第 8 批（晚于频道）。

**待预筛 45 页，低量分流 114 页，信息完整页 47 页（当前全部不上线）。**

## 5. 入口词（登录 / 下载 / 取消 / 退款）

规则按簇拆开，不再用同一道门槛：

| 簇 | 规则 |
|---|---|
| 登录 | **一律不做专页**，只做产品页 H2 段落 + 官方入口模块。理由：导航意图、官方独占，变现价值接近零。canva login 1,500,000 / 62.9（品牌）/ 91.8（常规），天花板第 7，已不达标 |
| 下载 / 安装 | 簇合计 ≥5,000 且簇内最低 KD≤50 可做专页（计入 2 个 URL）；KD 未查先列候选；超线或 500–5,000 做 H2；<500 做官方入口模块。claude code install 已确认 |
| 取消 / 退款 | 同样量线，门槛放宽到 **KD≤55**（想省钱的人转化最高）。how to cancel chatgpt subscription 22,200 / 64.1 做段落，不做专页 |

apk、mod、破解类下载词仍全部剔除。

当前专页候选 10 个（登录 0 个；KD 已知达标 1 个：Claude Code 安装；其余 9 个下载/取消待补 KD，已列入预筛附单，本次未查）：

- Claude Code · 下载/安装：簇合计 78,460，最大词 claude code install（22,200 / 45.6）→ 专页候选（哥飞 v7 确认：实测 27,100 / KD 45.6，专页成立；表内月均 22,200 未覆盖）
- CapCut · 下载/安装：簇合计 23,000，最大词 download capcut（2,900 / KD未查）→ 专页候选（KD未查，需补KD）
- Canva · 取消/退款：簇合计 14,330，最大词 cancel canva subscription（9,900 / KD未查）→ 专页候选（KD未查，需补KD；取消/退款优先，门槛 KD≤55）
- ChatGPT · 下载/安装：簇合计 11,230，最大词 chat gpt app download（6,600 / KD未查）→ 专页候选（KD未查，需补KD）
- Grammarly · 取消/退款：簇合计 9,300，最大词 cancel subscription grammarly（4,400 / KD未查）→ 专页候选（KD未查，需补KD；取消/退款优先，门槛 KD≤55）
- Grammarly · 下载/安装：簇合计 8,110，最大词 grammarly download（6,600 / KD未查）→ 专页候选（KD未查，需补KD）
- CapCut · 取消/退款：簇合计 7,600，最大词 how to cancel capcut subscription（4,400 / KD未查）→ 专页候选（KD未查，需补KD；取消/退款优先，门槛 KD≤55）
- Grok · 下载/安装：簇合计 6,780，最大词 grok bot download（3,600 / KD未查）→ 专页候选（KD未查，需补KD）
- Codex · 下载/安装：簇合计 6,500，最大词 codex cli install（4,400 / KD未查）→ 专页候选（KD未查，需补KD）
- Gemini / Google AI 订阅 · 下载/安装：簇合计 6,160，最大词 gemini app download（4,400 / KD未查）→ 专页候选（KD未查，需补KD）

第 2 URL 首选 9 个（Canva 学生、ChatGPT / CapCut / Claude Code / Codex / Grok / Gemini 下载、Grammarly 取消、Perplexity 学生）。上线前仍要先看与主页前十网址的重合度（SERP 重合度 = 两个词谷歌前 10 个结果重叠多少，重叠多就合并成一页）。

## 6. 不收的产品，以及 Gemini 降为段落的页

不收（已移出方案，用户已批准）：

| 产品 | 理由 |
|---|---|
| PolyBuzz、Chai、Talkie、Replika | 与「官方价格与权益」主题无关；六字段多数只能写「无」，做出来是薄页；内容政策与 AdSense / 支付通道风险；本身优惠极少 |

这 4 个产品在 v7 都是信息完整页，现已不进覆盖表。词已标剔除（23 个词）。

Gemini 家族降为段落的 9 页（记录保留，内容写入 CH-Google Gemini，不独立发布）：

| 原产品页 | 原主打词 | 月均 | KD | 承载页 |
|---|---|---|---|---|
| Google Flow | google flow free | 5,400 | KD未查 | CH-Google Gemini |
| Google Antigravity | google antigravity pricing | 1,300 | 35.9 | CH-Google Gemini |
| Veo | veo price | 720 | 0 | CH-Google Gemini |
| Gemini CLI | gemini cli free tier | 140 | 34.7 | CH-Google Gemini |
| Google Whisk | whisk google ai free | 90 | KD未查 | CH-Google Gemini |
| Firebase Studio | firebase studio pricing | 70 | KD未查 | CH-Google Gemini |
| Gemini Code Assist | gemini code assist standard pricing | 50 | 48.3 | CH-Google Gemini |
| Google Jules | google jules pricing | 20 | KD未查 | CH-Google Gemini |
| NotebookLM | google ai ultra notebooklm limits | 10 | 46 | CH-Google Gemini |

其中 Google Flow free（5,400，KD未查）、Veo price（720 / KD 0）、Google Antigravity pricing（1,300 / 35.9）量或难度看起来不差，但按「砍到 3 页、其余全部降为段落」执行。若哥飞认为应补第 3 个独立 URL，这三个是最接近的候选。

新增产品其余处理同 v7：Chub / Janitor 仍剔除；Jimeng 并入 Dreamina；26 个新产品主页仍在（30−4）。「优惠情况」未逐项核验，上线前必须按官网核实，未核验不发布。Reface（换脸）、JustDone、Question AI、Turnitin / Harvey / Glean、Perchance、Beacons 的存疑标记仍保留。

## 7. KD48 与 163 页分流（均未跑付费查询）

**48 个已批准的优先词：** 状态与 v7 相同，0 个返回，扣费 0。接口每日上限在北京时间 12/1 08:00 清零，即 **PST 11/30 16:00**。例行任务计划在 **PST 16:10** 用原脚本重跑，预计最多 96 积分（每词上限 2 积分）。跑完后再更新主打词和批次。这 48 个词目前全部是 **KD未查**，没有当 0。其中 16 个仍是当前主打词，27 个落在本次预筛页上。

**原 163 页待补 KD 的分流**（口径：该页**主打词月均**，不是页内全部词的去重合计；已去掉 4 个 Gemini 降级且原属待补 KD 的页）：

| 分流 | 页数 | 处理 |
|---|---|---|
| 主打词月均 <200 | 114 | 不查 KD，作产品主页段落或归入信息层。记录保留，当前 noindex / 不上线 |
| 主打词月均 ≥200 | 45 | 一次批量难度预筛的候选名单（见 prescreen-candidates.csv） |

预筛名单：45 个页面主打词，外加 9 个下载/取消专页候选，共 54 个词。哥飞预计预筛后再精评、排批次的大约 20–30 页，40–60 是他当时对整段分流的估计。

**积分估计（不是官方定价，本次未跑）：** 估计 5 积分 / 次（bulk_keyword_difficulty 预筛，非 keyword_difficulty 精评）。依据：本机其他项目历史回执单次一律扣 5 积分（观测 7–56 词/次）；哥飞称一次可筛 200 词。45 个主打词 + 9 个入口词共 54 词，一次可跑完。非正式文档，本次未跑、未扣费。精评仍是每词最多 2 积分。

不要逐词精评这 45 页。等每日上限重置、用户确认预筛后，再跑一次批量预筛，不要在重置前跑。

主打词月均 ≥200 的 45 页：

- Character.AI：character.ai free（12,100 / KD未查）
- Grammarly：grammarly free test（9,900 / KD未查）
- Speechify：speechify cost（5,400 / KD未查）
- Adobe Firefly：adobe firefly free tier（3,600 / KD未查）
- n8n：n8n prices（3,600 / KD未查）
- Perchance：perchance ai pro（3,600 / KD未查）
- Base44：base44 pricing（2,900 / KD未查）
- Suno：suno pro plan（2,400 / KD未查）
- Poe：poe free（1,900 / KD未查）
- Wispr Flow：wispr flow pricing（1,900 / KD未查）
- Picsart：is picsart free（1,300 / KD未查）
- Descript：descript price（1,000 / KD未查）
- Meta AI：is meta ai free（1,000 / KD未查）
- Genspark：genspark ai pricing（880 / KD未查）
- Turnitin：turnitin ai checker for students（880 / KD未查）
- Manus：manus price（880 / KD未查）
- Hugging Face：hugging face token（880 / KD未查）
- InVideo：invideo ai free（880 / KD未查）
- Otter：otter price（880 / KD未查）
- Meshy：is meshy ai free（720 / KD未查）
- Azure AI Foundry：azure ai foundry price（720 / KD未查）
- Wolfram：wolfram alpha free（590 / KD未查）
- Topaz Labs：topaz labs free trial（590 / KD未查）
- CodeRabbit：coderabbit price（590 / KD未查）
- RunPod：runpod pricing（590 / KD未查）
- Jina AI：jina api pricing（480 / KD未查）
- Fish Audio：fish audio free（480 / KD未查）
- Viggle：viggle ai free（480 / KD未查）
- Harvey：harvey ai pricing（480 / KD未查）
- Synthesia：synthesia pricing（390 / KD未查）
- QuillBot：quillbot free（390 / KD未查）
- Photoroom：is photoroom free（390 / KD未查）
- Captions：captions free（390 / KD未查）
- Blackbox AI：blackbox ai free（390 / KD未查）
- Granola：is granola ai free（390 / KD未查）
- PixVerse：pixverse ai free（390 / KD未查）
- Greptile：greptile pricing（320 / KD未查）
- OpusClip：opus clip free（320 / KD未查）
- Microsoft Designer：is microsoft designer free（260 / KD未查）
- Baseten：baseten pricing（210 / KD未查）
- ChatPDF：chatpdf free（210 / KD未查）
- Gamma：gamma ai free（210 / KD未查）
- Kapwing：kapwing pro plan（210 / KD未查）
- Read AI：read ai pricing（210 / KD未查）
- Together AI：together ai pricing（210 / KD未查）

入口词附单：

- CapCut · 下载/安装：download capcut（2,900 / KD未查）
- Canva · 取消/退款：cancel canva subscription（9,900 / KD未查）
- ChatGPT · 下载/安装：chat gpt app download（6,600 / KD未查）
- Grammarly · 取消/退款：cancel subscription grammarly（4,400 / KD未查）
- Grammarly · 下载/安装：grammarly download（6,600 / KD未查）
- CapCut · 取消/退款：how to cancel capcut subscription（4,400 / KD未查）
- Grok · 下载/安装：grok bot download（3,600 / KD未查）
- Codex · 下载/安装：codex cli install（4,400 / KD未查）
- Gemini / Google AI 订阅 · 下载/安装：gemini app download（4,400 / KD未查）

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

```mermaid
flowchart LR
  HOME["首页 · ai free trial<br/>月均 880（最新一月 1,300）/ KD 15.3<br/>H2：优惠码模块"]
  HOME --> HUB_免费额度["类型频道：免费额度<br/>free ai credits 110 / KD 24.8"]
  HOME --> HUB_学生["类型频道：学生优惠<br/>ai student discounts 320 / KD 32.4"]
  HOME --> HUB_API平台["类型频道：API 平台优惠<br/>cheapest llm api 260 / KD 35.8"]
  HOME -.-> HUB_新用户["新用户（noindex，不进 sitemap）"]
  HOME --> HUB_产品地图["产品地图<br/>在册产品一张优惠卡片"]
  HOME --> C_Canva["频道 Canva<br/>canva pro free trial 18,100 / KD 31<br/>独立子产品主页 0 个"]
  HOME --> C_ChatGPT["频道 ChatGPT<br/>chatgpt plans 18,100 / KD 47.4<br/>独立子产品主页 1 个"]
  HOME --> C_Claude["频道 Claude<br/>claude price 49,500 / KD 0<br/>独立子产品主页 2 个"]
  HOME --> C_GoogleGemini["频道 Google Gemini<br/>google ai pricing 1,000 / KD 33.9<br/>独立子产品主页 1 个<br/>另有 9 个子产品降为段落"]
  HOME --> C_MicrosoftCopilot["频道 Microsoft Copilot<br/>microsoft 365 copilot price 6,600 / KD 11<br/>独立子产品主页 2 个"]
  HOME --> C_OpenAIAPI["频道 OpenAI API<br/>openai api price 12,100 / KD 0<br/>独立子产品主页 0 个"]
  HUB_产品地图 --> PM["独立产品主页 219 个<br/>已排批次 44 · 待预筛 39 · 低量分流 96 · 信息页 40"]
  HUB_API平台 --> AP["独立 API 平台产品主页 39 个<br/>已排批次 8 · 待预筛 6 · 低量分流 18 · 信息页 7"]
  C_GoogleGemini -.-> GEMSEC["Gemini 其余 9 个子产品<br/>降为频道内段落，不独立发布"]
  PM -.-> E2["第 2 个 URL 候选（下载/取消/学生）<br/>登录簇已全部取消专页"]
```

## 10. 文件
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-report-2026-11-30-PST.md`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-workbook-2026-11-30-PST.xlsx`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-pages-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-page-sections-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-batches-candidate-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-pending-kd-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-pending-kd-triage-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-prescreen-candidates-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-info-pages-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-entry-word-plan-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-second-url-candidates-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-coverage-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-new-products-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-dropped-products-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-kd48-status-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-word-assignment-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-index-layers-2026-11-30-PST.csv`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v8-structure-mermaid-2026-11-30-PST.md`
- `/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/gefei-review-v8-msg-2026-11-30-PST.txt`
