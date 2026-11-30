# channel-split v9 相对 v8 的简要变更（2026-11-30 PST）

依据：用户 t210u 批准哥飞对 v8 的三处改动。本轮**未跑**任何付费 KD / 搜索量 / SERP 查询。只写入哥飞 v8 复核已经给出的实测数字。

## 批准的三处改动

1. **Canva 频道主打词**由 `canva pro free trial`（18,100 / KD 31，B 档，曾钉在第 2 批并写一周后复核）改为 `canva pro price`（14,800 / 最新一月 6,600 / KD 23.2，A 档）。`canva pro free trial` 降为页内 H2，继续收长尾。按分数重排后 Canva 仍在第 2 批（第 1 批 7 页钉住不动），第 2 批可定稿，不再等一周复核。
2. **Gemini 家族只保留 2 个独立 URL**：频道页（`google ai pricing`）+ API/AI Studio 页（`google ai studio free tier`）。`google flow free` 写入哥飞实测 KD 92.6（极难）并否掉独立页，其余子产品仍为频道内段落。不补第 3 页。
3. **预筛难度不得填入 KD / KD档 A/B/C**。脚本加了断言：KD档只由主打词的哥飞/表内 KD 计算；预筛难度列本轮为空（预筛仍未跑）。积分按哥飞更正为一次 3 积分、最多 200 词（此前误估为 5）。预筛只用来砍明显偏高的词，过线词仍须精评拿真 KD 再分档。

## 计划项（待验证，未跑付费查询）

- Claude 三个主打词（claude price / claude coding pricing / claude api price）的前十网址重合度：**待验证**。哥飞已核实三组搜索量相互独立，量这一层可以做；网址重合度仍未测。
- google ai pricing vs google ai studio free tier 的前十网址重合度：**待验证**。若重合度高，把 AI Studio 并入 Gemini 频道页做段落。
- `google ai studio free tier` 表内月均仍为 5,400（不覆盖），判断用月均改为 1,600（哥飞：爆量拉高了月均，现 −74%）。批次排序用判断用月均，批次主打词合计仍用表内月均。

## 批次主打词月均合计（口径 1）

| 批次 | 页数 | 有主打词月均的页数 | 主打词月均合计 |
|---|---:|---:|---:|
| 第1批 | 7 | 7 | 78,990 |
| 第2批 | 10 | 9 | 83,180 |
| 第3批 | 10 | 10 | 31,530 |
| 第4批 | 10 | 10 | 11,720 |
| 第5批 | 10 | 10 | 250 |
| 第6批 | 10 | 10 | 17,070 |
| 第7批 | 8 | 8 | 2,260 |
| 第8批 | 2 | 2 | 8,300 |
| 第9批 | 1 | 1 | 90 |
| 第10批 | 1 | 1 | 50 |
| 10 批合计 | 69 | 68 | 233,440 |

相对 v8 合计 236,740，v9 合计 233,440，差额 -3,300（主要是 Canva 主打词 18,100→14,800）。

## 第 1–3 批页面

### 第1批

| 序号 | 页面ID | 主打词 | 月均 | 判断用月均 | 最新一月 | KD | KD档 |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | HOME | ai free trial | 880 | 880 | 1,300 | 15.3 | A |
| 2 | HUB-免费额度 | free ai credits | 110 | 110 | 320 | 24.8 | A |
| 3 | CH-Claude | claude price | 49,500 | 49,500 | 49,500 | 0 | A |
| 4 | CH-OpenAI API | openai api price | 12,100 | 12,100 |  | 0 | A |
| 5 | P-Perplexity | perplexity pricing | 2,900 | 2,900 |  | 10.8 | A |
| 6 | P-GitHub Copilot | github copilot price | 8,100 | 8,100 | 5,400 | 24.3 | A |
| 7 | P-Grok | grok price | 5,400 | 5,400 | 8,100 | 0 | A |

### 第2批

| 序号 | 页面ID | 主打词 | 月均 | 判断用月均 | 最新一月 | KD | KD档 |
|---:|---|---|---:|---:|---:|---:|---|
| 8 | HUB-学生 | ai student discounts | 320 | 320 |  | 32.4 | B |
| 9 | HUB-API平台 | cheapest llm api | 260 | 260 |  | 35.8 | B |
| 10 | HUB-产品地图 |  |  |  |  |  | — |
| 11 | P-Claude Code | claude coding pricing | 33,100 | 33,100 | 22,200 | 5.1 | A |
| 12 | CH-Canva | canva pro price | 14,800 | 14,800 | 6,600 | 23.2 | A |
| 13 | P-CapCut | is capcut free | 14,800 | 14,800 |  | 29.4 | A |
| 14 | CH-Microsoft Copilot | microsoft 365 copilot price | 6,600 | 6,600 |  | 11 | A |
| 15 | P-Cursor | cursor price | 9,900 | 9,900 |  | 29.7 | A |
| 16 | P-Kimi | kimi price | 1,000 | 1,000 |  | 3.9 | A |
| 17 | P-AWS Bedrock | aws bedrock price | 2,400 | 2,400 |  | 26.1 | A |

### 第3批

| 序号 | 页面ID | 主打词 | 月均 | 判断用月均 | 最新一月 | KD | KD档 |
|---:|---|---|---:|---:|---:|---:|---|
| 18 | CH-ChatGPT | chatgpt plans | 18,100 | 18,100 | 33,100 | 47.4 | B |
| 19 | P-Claude API | claude api price | 8,100 | 8,100 | 5,400 | 26.2 | A |
| 20 | P-Copilot Studio | microsoft copilot studio price | 1,000 | 1,000 |  | 0 | A |
| 21 | P-Midjourney | midjourney costs | 590 | 590 |  | 2.9 | A |
| 22 | P-Replit | replit cost | 390 | 390 |  | 0 | A |
| 23 | P-MiniMax | minimax price | 390 | 390 |  | 0.3 | A |
| 24 | P-Kiro | kiro price | 1,300 | 1,300 |  | 27.3 | A |
| 25 | P-Qwen | qwen price | 480 | 480 |  | 4.4 | A |
| 26 | P-Azure OpenAI | azure openai service pricing | 590 | 590 |  | 18.3 | A |
| 27 | P-Windsurf | windsurf price | 590 | 590 |  | 24.4 | A |

## 对比明细

| 项目 | v8 | v9 | 说明 |
|---|---|---|---|
| CH-Canva 主打词 | canva pro free trial / 18,100 / KD 31 / B / 第2批 | canva pro price / 14,800 / KD 23.2 / A / 第2批 | 批准改动 1：主打词换成 canva pro price，A 档，第 2 批可定稿 |
| 第2批 页面顺序 | CH-Canva → HUB-学生 → HUB-API平台 → HUB-产品地图 → P-Claude Code → P-CapCut → CH-Microsoft Copilot → P-Cursor → P-Kimi → P-AWS Bedrock | HUB-学生 → HUB-API平台 → HUB-产品地图 → P-Claude Code → CH-Canva → P-CapCut → CH-Microsoft Copilot → P-Cursor → P-Kimi → P-AWS Bedrock | 因 Canva 改 A 档后按分数重排（第 1 批钉住不动） |
| 第8批 页面顺序 | P-Gemini API / AI Studio → P-OpenRouter | P-OpenRouter → P-Gemini API / AI Studio | 因 Canva 改 A 档后按分数重排（第 1 批钉住不动） |
| Gemini 独立 URL 数 | 2（频道 + API/AI Studio）；第 3 页未补，待问哥飞 | 2（写死上限=目标）；google flow free 写入 KD 92.6 并否掉独立 URL | 批准改动 2 |
| P-Google Flow KD | 主打 google flow free / KD  / D / 独立URL=False | 主打 google flow free / KD 92.6 / C / 独立URL=False | 哥飞 v8 实测 92.6，仍为段落 |
| P-Gemini API / AI Studio 判断分量 | 月均 5,400（排序也用月均）；最新一月  | 月均仍 5,400（合计口径不覆盖）；判断用月均 1,600；最新一月 1,600；批次 第8批 | 哥飞：别用 5,400 判断，按最新一月 1,600 |
| 预筛难度与 KD 档 | 文档约定未跑预筛；积分曾误估为 5 | 代码断言：预筛难度不得写入 KD用值 / 主打词KD / KD档；本轮预筛仍未跑。积分按哥飞改为一次 3 积分、最多 200 词 | 批准改动 3 |
| 待验证重合度 | 无独立计划项 | Claude 三词、google ai pricing vs google ai studio free tier：状态=待验证，未跑付费查询 | 哥飞两项重合度笔记，只做计划项 |
| 已排批次主打词月均合计（口径 1） | 236,740（69 页） | 233,440（69 页） | Canva 主打词月均由 18,100 改为 14,800，合计减少 3,300；页数若有变另注 |

v8 原文件均未改写。