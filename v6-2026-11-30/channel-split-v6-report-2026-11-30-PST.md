# channel-split v6：门槛 + 重选主打词 + 两套发布批次（2026-11-30 PST）

在 v5 基础上落实用户 t193u–t195u 的原则：「有优惠词尽量用，搜索量和相关性之间做权衡，相关性太高但是搜索量太低也没有优化的意义」。只新建 v6 文件，未覆盖任何旧版本。没有付费查询；KD 空白一律按「KD未查」处理，不当 0；实体保持分开；没有编造数据。

## 1. 门槛（主打词美区月搜下限）

| 层级 | 门槛 | 理由 |
|---|---|---|
| 首页 | 不设门槛，单独处理 | 首页必须有。沿用哥飞实测 ai free trial（880，最新一月 1,300，KD 15.3） |
| 产品频道 | ≥1,000 | 频道页要承接整个家族，而且已经要求「家族去重 ≥20,000 + 宽泛主打词 ≥1,000 且 KD 已知」；19 个频道全部达标 |
| 栏目（独立 URL） | ≥200 | 栏目和频道页抢同一批收录名额。排到第 1 名的点击率约 30%，200 的词每月约 60 次点击，再低就不如在频道页做模块；沿用 v4 独立栏目条件（去重 ≥2,000 且主打词 ≥500），38 个栏目 URL 全部过 200 |
| 产品主页 | ≥150 | 产品主页同时承接品牌/导航词，覆盖面比栏目窄，取建议区间下沿 150 |
| 类型频道（免费额度/优惠码/学生/API） | 按栏目门槛 200 判，用最近一月实测量 | 免费额度 320（最新一月）、学生 320、API 平台 260 保留；**优惠码 ai promo code 90（最新一月 170，KD未查）低于门槛，并入首页做「优惠码」模块** |

判定顺序：先看页内有没有过门槛的优惠/价格词，有就从中选；没有再看过门槛的品牌词；都没有就合并。

## 2. 合并的页面：20 个；独立 URL 从 v5 的 285 个（10 批 102 + 待补KD 173 + 需复核 7 + 导航 3）降到 263 个

- 被合并的 20 个页面：19 个低优先产品主页（优惠词和品牌词都 <150）变成上级页的「产品卡片」（产品地图 17 个，API 平台频道 2 个），外加 HUB-优惠码 → 首页模块。
- 栏目 URL 没有被合并（38 个都过 200）；65 个原本就是模块的栏目继续做模块。
- 另外删掉 2 个旧实体页（「Claude免费版与用量限额」「Claude消费订阅」），见第 4 节。
- 现有独立 URL 263 个：首页 1、产品频道 19、类型频道与导航 5（含 noindex 新用户页、产品地图）、栏目 38、产品主页 200。
- 被合并页面的词全部改挂上级 URL，每个词仍然只有一个归属（词表列「v6归属URL页」）。

| 被合并页面 | 最佳主打词（美区 / KD） | 并入 |
|---|---|---|
| 优惠码 | ai promo code（90 / KD未查） | 首页 |
| 10Web | 10web coupon（20 / KD未查） | HUB-产品地图 |
| AIML API | aiml api pricing（10 / KD未查） | HUB-API平台 |
| Fireworks AI | 无可用词（ / KD未查） | HUB-API平台 |
| Amp | amp code pricing（40 / KD未查） | HUB-产品地图 |
| Augment Code | augment code free trial（20 / KD未查） | HUB-产品地图 |
| Codeium | is codeium free（20 / KD未查） | HUB-产品地图 |
| Continue | kilo code vs continue dev（10 / KD未查） | HUB-产品地图 |
| Elementor AI | elementor ai free trial（20 / KD未查） | HUB-产品地图 |
| Flair AI | flair ai free（10 / KD未查） | HUB-产品地图 |
| Hostinger AI | hostinger ai website builder free trial（40 / KD未查） | HUB-产品地图 |
| Kilo Code | kilo code free models（70 / KD未查） | HUB-产品地图 |
| Monica | monica ai app（40 / KD未查） | HUB-产品地图 |
| Qoder | qoder price（20 / KD未查） | HUB-产品地图 |
| SenseTime | sensetime price（10 / KD未查） | HUB-产品地图 |
| Tensor.Art | tensor art login（110 / KD未查） | HUB-产品地图 |
| Wix AI | wix ai website builder free plan（50 / KD未查） | HUB-产品地图 |
| Zed | zed student（70 / KD未查） | HUB-产品地图 |
| 文心快码 Comate | baidu comate（30 / KD未查） | HUB-产品地图 |
| 通义灵码 Lingma | tongyi lingma（70 / KD未查） | HUB-产品地图 |

## 3. 页内重选主打词

公式：`加权分 = 美区月搜 ÷ (KD+10) × 相关性系数`，只在过门槛的词里选；优惠/价格词优先，没有才用品牌词。KD≤50 优先，然后是 KD>50，最后才是 KD未查。前两名加权分差 <10% 时取量大的。

相关性系数（相乘）：多品牌词 ×0.5；带具体型号或版本（sonnet、v4、flash 等，品牌名自带数字不算）×0.7；非美区地名或币种 ×0.6；非英语（gratis、precio、ia 等）×0.5；去掉品牌词和优惠词后还剩 2 个以上修饰词 ×0.8；残句（以 vs 结尾）×0.3；他站或游戏词 ×0.5；歧义裸品牌词 ×0.6；栏目内类型不符 ×0.8。系数 ≤0.5 的词不能做主打词。过渡词要求系数 ≥0.8。

v5 的 KD 档和过渡词逻辑保留：KD>50 的主打词先换成页内 KD≤50 的过渡词；30–50 档的页如果有 KD≤30、月搜 ≥500 的优惠词，就先用它上线。新增要求：过渡词本身也要过所在层级的门槛。

**主打词变化共 145 处**（独立 URL 126 处，模块 19 处）：
- 115 个产品主页从「量很小的优惠词」换成品牌词，因为页内没有 ≥150 的优惠词。这正对应「相关性高但量太低没意义」。例如：
| 页面 | v5 主打词（美区 / KD） | v6 主打词（美区 / KD） |
|---|---|---|
| D-ID | studio d-id free（10 / KD未查） | d-id（201,000 / 66.4） |
| Civitai | is civitai free（90 / KD未查） | civitai（110,000 / KD未查） |
| Pika | pika ai pricing（30 / 0） | pika（110,000 / 51.8） |
| PixAI | is pixai free（70 / KD未查） | pixai（110,000 / KD未查） |
| WorkBuddy | workbuddy pricing（10 / KD未查） | workbuddy（49,500 / 43.6） |
| Runway | runway gen-3 free（140 / KD未查） | runway ai（40,500 / 84.6） |
| NightCafe | nightcafe ai free（20 / KD未查） | nightcafe（33,100 / KD未查） |
| SeaArt | is seaart ai free（110 / KD未查） | seaart ai（33,100 / KD未查） |
| Replicate | replicate api token（70 / KD未查） | replicate（33,100 / 71.4） |
| Fireflies | fireflies ai free（50 / KD未查） | fireflies ai（27,100 / 67.1） |
| Trae | trae ide pricing（10 / 0） | trae（27,100 / 62.1） |
| Udio | is udio free（90 / KD未查） | udio（27,100 / 38.3） |
- 11 个页面换成量更大的优惠词：
| 页面 | v5 主打词（美区 / KD） | v6 主打词（美区 / KD） |
|---|---|---|
| Azure AI Foundry | azure ai foundry claude pricing（10 / 50.2） | azure ai foundry price（720 / KD未查） |
| Cerebras | cerebras coding plan（50 / 14.3） | cerebras pricing（260 / 51.3） |
| Vertex AI | gemini vertex ai pricing（30 / 8.1） | vertex ai price（390 / KD未查） |
| Captions | captions ai pricing（140 / 57.1） | captions free（390 / KD未查） |
| Hailuo | hailuo ai price（90 / 0） | hailuo ai free（390 / KD未查） |
| Ideogram | ideogram price（110 / 39.9） | ideogram ai free（260 / KD未查） |
| Krea | krea price（90 / 19.9） | krea ai free（210 / KD未查） |
| Leonardo | leonardo.ai cost（50 / 28.5） | leonardo.ai pricing（320 / 50.8） |
| Luma | luma ai subscription price（10 / 20.4） | luma ai dream machine free（210 / KD未查） |
| OpusClip | opusclip pricing（320 / KD未查） | opus clip free（320 / KD未查） |
| VEED | veed io free ai video generator（210 / KD未查） | veed price（170 / KD未查） |
- 模块栏目的主打词也重选了 17 处（不单独发 URL，只影响页内小标题），例如 ChatGPT·学生 chat gpt review for students（10）→ chatgpt student discount（6,600 / KD 66.7）、OpenAI API·免费档 openai api free tier（110）→ openai api credits（1,000）。完整清单见 head-changes.csv。

## 4. 修正 7 个错配主打词，并重扫同名

| 页面 | v5 主打词 | v6 处理 | v6 主打词（美区 / KD） |
|---|---|---|---|
| Aider | free printable first aider signs（110，急救员） | 剔除 first aider、hang free aider | aider ai（1,000 / KD未查） |
| Modal | multi-modal ai（3,600，多模态） | 剔除 multi-modal、modal ai drone | modal ai（2,900 / KD未查） |
| Novita AI | novita solutions（8,100） | 剔除 207 个餐厅、公司、空气净化器词，只留 novita ai/api/gpu/llm 等 | novita ai（1,000 / KD未查） |
| 文心快码 Comate | comate meaning（70，词义） | 剔除 meaning、in english、spanish、scrabble | 剩下最好的 baidu comate 只有 30，低于 150，**并入产品地图做卡片** |
| Eden AI | eden ai world cancel subscription（50，Eden AI World 陪聊 App） | 剔除 world、chat、app、login、乐队名等 45 个词 | eden ai（1,300 / KD未查） |
| Claude免费版与用量限额 | opus clip free（320） | 页面删除。7 个词其实都是 OpusClip，改挂 PP-OpusClip（不算 Claude） | — |
| Claude消费订阅 | sonnet price（480） | 页面删除。2 个词 sonnet price / sonnet 4.6 price 改为实体 Claude API，并入 Claude 频道的 Claude API 栏目 | — |

**重扫结果**：在品牌/导航词（≥200）里检查不带 AI 语境的词，并对每个主打词看前十。同名词一共剔除 362 个（Novita AI 207, Eden AI 45, Cartesia 32, Kimi 11, Cursor 10, Cline 8, Sora 7, Fish Audio 6, 文心快码 Comate 5, RunPod 4, Dify 4, Codex 3, Midjourney 3, Mistral 3, Aider 2, Modal 2, Nebius AI Studio 2, VEED 2, Gemini / Google AI 订阅 1, Kling 1, Udio 1, Pi 1, Veo 1, WellSaid 1），清单见 homonym-removed.csv。另外改了 5 个主打词：
- FLUX：flux ai 前十第 1 是 flux.ai，那是 PCB 设计 AI，和 BFL 的 FLUX 同名。改用 black forest labs（5,400 / KD未查）。
- Vidu：v5 用的 vidu a i（KD 25）是同量分组里的错拼。改用正写 vidu ai（18,100 / KD 48.6），不靠错拼词把 KD 压低。
- Mistral：mistral ia 是西班牙语或法语拼法，改用 mistral ai（同组 22,200 / KD 65.0）。
- Requesty：裸词 requesty 90,500，而 requesty ai 只有 170，量级不符，疑似 request 的拼写变体。改用 requesty ai。
- Factory Droid：factory ai 太泛，改用 factory droid（1,900）。

**仍需看一眼的主打词**：pika、replicate、cline、coze、udio 这几个裸品牌词，前十第 1 是官网，但同一页里也有词典或百科（同名）结果。作为产品主页的品牌词可以用，正式上线前建议人工看一遍前十。

## 5. 发布批次（每批 10 个 URL，首页第 1，栏目不早于所属频道，API 平台产品页不早于 API 平台频道）

已取消 v5 的「A 档小页排在 B 档之后」规则，因为小页已经合并。共有 97 个页面带 KD，可以排批次。

### 方案 (a) 严格按 KD 排
| 批次 | 页数 | KD档 | 主打词美区合计 | 最高KD |
|---|---|---|---|---|
| 第1批 | 10 | A | 145,580 | 26.2 |
| 第2批 | 10 | A | 38,710 | 29.7 |
| 第3批 | 10 | A | 68,380 | 30 |
| 第4批 | 10 | A/B | 51,840 | 43 |
| 第5批 | 10 | A/B | 110,900 | 47.4 |
| 第6批 | 10 | A/B | 32,130 | 45.9 |
| 第7批 | 10 | A/B | 18,850 | 40.8 |
| 第8批 | 10 | B | 144,740 | 49.2 |
| 第9批 | 10 | B/C | 493,270 | 89.3 |
| 第10批 | 7 | C | 40,470 | 83 |

| 序号 | 批次 | KD档 | 页面 | 上线主打词（美区 / KD） | 备注 |
|---|---|---|---|---|---|
| 1 | 第1批 | A | HOME | ai free trial（880 / 15.3） |  |
| 2 | 第1批 | A | Claude | claude price（49,500 / 0） |  |
| 3 | 第1批 | A | OpenAI API | openai api price（12,100 / 0） |  |
| 4 | 第1批 | A | GitHub Copilot | github copilot price（8,100 / 24.3） |  |
| 5 | 第1批 | A | Perplexity | perplexity pricing（2,900 / 10.8） |  |
| 6 | 第1批 | A | Claude Code | claude coding pricing（33,100 / 5.1） |  |
| 7 | 第1批 | A | Claude 订阅·免费档/免费额度/免费API | claude usage（27,100 / 25.6） |  |
| 8 | 第1批 | A | Claude API | claude api price（8,100 / 26.2） |  |
| 9 | 第1批 | A | GitHub Copilot·价格/套餐 | github copilot pro price（1,900 / 22） |  |
| 10 | 第1批 | A | OpenAI（其他） | openai subscriptions（1,900 / 25.1） |  |
| 11 | 第2批 | A | OpenAI API·价格/套餐 | openai api price calculator（720 / 15.1） |  |
| 12 | 第2批 | A | Perplexity·价格/套餐 | perplexity pro cost（880 / 22.3） | 过渡词；正式主打 perplexity pro subscription（2,400 / KD 37） |
| 13 | 第2批 | A | 免费额度 | free ai credits（110 / 24.8） |  |
| 14 | 第2批 | A | Microsoft Copilot | microsoft 365 copilot price（6,600 / 11） |  |
| 15 | 第2批 | A | Cursor | cursor price（9,900 / 29.7） |  |
| 16 | 第2批 | A | Kling | kling ai price（1,300 / 19.5） |  |
| 17 | 第2批 | A | Perplexity·学生/教育 | perplexity pro for students（1,000 / 29.6） |  |
| 18 | 第2批 | A | Microsoft 365 Copilot·价格/套餐 | microsoft 365 copilot for business（14,800 / 11.3） |  |
| 19 | 第2批 | A | Cursor·价格/套餐 | cursor models pricing（2,400 / 3.1） |  |
| 20 | 第2批 | A | Copilot Studio | microsoft copilot studio price（1,000 / 0） |  |
| 21 | 第3批 | A | Microsoft Copilot 个人版·价格/套餐 | microsoft copilot pro pricing（1,600 / 25.6） | 过渡词；正式主打 microsoft copilot pro subscription（6,600 / KD 42.3） |
| 22 | 第3批 | A | Kimi | kimi price（1,000 / 3.9） |  |
| 23 | 第3批 | A | Kiro | kiro price（1,300 / 27.3） |  |
| 24 | 第3批 | A | 豆包 Doubao | doubao（27,100 / 30） | 品牌词主打（页内优惠词都<150） |
| 25 | 第3批 | A | Lovart | lovart ai（14,800 / 12.9） | 品牌词主打（页内优惠词都<150） |
| 26 | 第3批 | A | Grok | grok price（5,400 / 0） |  |
| 27 | 第3批 | A | CapCut | is capcut free（14,800 / 29.4） |  |
| 28 | 第3批 | A | Grok·价格/套餐 | how much is grok（1,600 / 21.7） | 过渡词；正式主打 grok bot pricing（5,400 / KD 40.3） |
| 29 | 第3批 | A | Replit | replit cost（390 / 0） |  |
| 30 | 第3批 | A | MiniMax | minimax price（390 / 0.3） |  |
| 31 | 第4批 | A | Qwen | qwen price（480 / 4.4） |  |
| 32 | 第4批 | A | Sora | sora 2 pricing（590 / 23.2） | 过渡词；正式主打 sora pricing（880 / KD 38.4） |
| 33 | 第4批 | A | Windsurf | windsurf price（590 / 24.4） |  |
| 34 | 第4批 | A | GLM / Z.ai | z.ai pricing（590 / 24.6） | 过渡词；正式主打 z.ai coding plan（1,300 / KD 37.3） |
| 35 | 第4批 | A | OpenCode | opencode pricing（590 / 25.9） |  |
| 36 | 第4批 | A | Lovable | lovable student discount（390 / 22.1） |  |
| 37 | 第4批 | A | v0 | v0 pricing（210 / 12） |  |
| 38 | 第4批 | B | Canva | canva coupons code（22,200 / 43） |  |
| 39 | 第4批 | A | Canva·学生/教育 | canva education（8,100 / 26.4） | 过渡词；正式主打 canva student（110,000 / KD 34.3） |
| 40 | 第4批 | A | Canva·价格/套餐 | canva pro subscription（18,100 / 22.7） |  |
| 41 | 第5批 | B | ChatGPT | chatgpt plans（18,100 / 47.4） |  |
| 42 | 第5批 | A | ChatGPT·价格/套餐 | how much is chatgpt（12,100 / 24.5） |  |
| 43 | 第5批 | B | Canva·免费试用 | canva pro free trial（18,100 / 31） |  |
| 44 | 第5批 | B | Claude 订阅·价格/套餐 | claude pro subscription（22,200 / 43.8） |  |
| 45 | 第5批 | B | ChatGPT·免费试用 | chatgpt free trial（18,100 / 40.6） |  |
| 46 | 第5批 | B | Canva·免费档/免费额度/免费API | is canva free（14,800 / 43.2） |  |
| 47 | 第5批 | B | Midjourney | midjourney prices（2,400 / 45.6） |  |
| 48 | 第5批 | B | Google Gemini | google ai subscription（1,900 / 41.5） |  |
| 49 | 第5批 | A | Gemini / Google AI 订阅·价格/套餐 | gemini advanced subscription（1,900 / 0） | 过渡词；正式主打 google ai plus subscription（90,500 / KD 38.9） |
| 50 | 第5批 | A | Gemini API / AI Studio | gemini api costs（1,300 / 3.3） | 过渡词；正式主打 google ai studio free plan（8,100 / KD 45.2） |
| 51 | 第6批 | A | Veo | veo price（720 / 0） |  |
| 52 | 第6批 | B | GitHub Copilot·学生/教育 | github copilot for students（590 / 38.8） |  |
| 53 | 第6批 | B | 学生 | ai student discounts（320 / 32.4） |  |
| 54 | 第6批 | B | Microsoft 365 Copilot·免费档/免费额度/免费API | microsoft 365 copilot free version（18,100 / 34.6） |  |
| 55 | 第6批 | B | Kling·免费档/免费额度/免费API | kling ai free（2,900 / 37.6） |  |
| 56 | 第6批 | B | Cursor·免费档/免费额度/免费API | is cursor free（2,900 / 45.9） |  |
| 57 | 第6批 | B | Gemini / Google AI 订阅·学生/教育 | google ai pro for student（2,400 / 45.4） |  |
| 58 | 第6批 | B | Gemini / Google AI 订阅·免费试用 | google ai pro free trial（1,600 / 36.7） |  |
| 59 | 第6批 | B | Google Antigravity | google antigravity pricing（1,300 / 35.9） |  |
| 60 | 第6批 | B | Midjourney·价格/套餐 | midjourney basic plan（1,300 / 44.6） |  |
| 61 | 第7批 | B | API平台 | cheapest llm api（260 / 35.8） |  |
| 62 | 第7批 | A | AWS Bedrock | aws bedrock price（2,400 / 26.1） |  |
| 63 | 第7批 | A | OpenRouter | openrouter price（1,600 / 21.9） | 过渡词；正式主打 openrouter free models（2,900 / KD 36.7） |
| 64 | 第7批 | A | Azure OpenAI | azure openai service pricing（590 / 18.3） |  |
| 65 | 第7批 | B | HeyGen | heygen price（2,400 / 38） |  |
| 66 | 第7批 | B | DeepSeek | deepseek price（2,400 / 40.2） |  |
| 67 | 第7批 | B | DeepSeek·价格/套餐 | deepseek api price（3,600 / 31.5） |  |
| 68 | 第7批 | B | Higgsfield | higgsfield ai price（2,400 / 40.8） |  |
| 69 | 第7批 | B | ElevenLabs | elevenlabs price（1,900 / 36.3） |  |
| 70 | 第7批 | B | Notion AI | notion ai price（1,300 / 33.8） |  |
| 71 | 第8批 | B | WorkBuddy | workbuddy（49,500 / 43.6） | 品牌词主打（页内优惠词都<150） |
| 72 | 第8批 | B | Udio | udio（27,100 / 38.3） | 品牌词主打（页内优惠词都<150） |
| 73 | 第8批 | B | Pixelcut | pixelcut（18,100 / 32.4） | 品牌词主打（页内优惠词都<150） |
| 74 | 第8批 | B | Vidu | vidu ai（18,100 / 48.6） | 品牌词主打（页内优惠词都<150） |
| 75 | 第8批 | B | Dify | dify（14,800 / 38） | 品牌词主打（页内优惠词都<150） |
| 76 | 第8批 | B | Grok·免费档/免费额度/免费API | is grok free（8,100 / 41） |  |
| 77 | 第8批 | B | Grok·免费试用 | grok free trial（4,400 / 49.2） |  |
| 78 | 第8批 | B | Kimi Code | kimi code plans（3,600 / 42.6） |  |
| 79 | 第8批 | B | Devin | devin pricing（720 / 49） |  |
| 80 | 第8批 | B | Groq | groq free tier（320 / 40.4） |  |
| 81 | 第9批 | B | Amazon Q Developer | amazon q developer pricing（170 / 35.9） |  |
| 82 | 第9批 | C | Microsoft Copilot 个人版·免费档/免费额度/免费API | microsoft copilot free version（9,900 / 89.3） |  |
| 83 | 第9批 | C | D-ID | d-id（201,000 / 66.4） | 品牌词主打（页内优惠词都<150） |
| 84 | 第9批 | C | Pika | pika（110,000 / 51.8） | 品牌词主打（页内优惠词都<150） |
| 85 | 第9批 | C | Runway | runway ai（40,500 / 84.6） | 品牌词主打（页内优惠词都<150） |
| 86 | 第9批 | C | Replicate | replicate（33,100 / 71.4） | 品牌词主打（页内优惠词都<150） |
| 87 | 第9批 | C | Trae | trae（27,100 / 62.1） | 品牌词主打（页内优惠词都<150） |
| 88 | 第9批 | C | Fireflies | fireflies ai（27,100 / 67.1） | 品牌词主打（页内优惠词都<150） |
| 89 | 第9批 | C | Cline | cline（22,200 / 53.5） | 品牌词主打（页内优惠词都<150） |
| 90 | 第9批 | C | Mistral | mistral ai（22,200 / 65） | 品牌词主打（页内优惠词都<150） |
| 91 | 第10批 | C | Jasper | jasper ai（14,800 / 55.4） | 品牌词主打（页内优惠词都<150） |
| 92 | 第10批 | C | Coze | coze（12,100 / 57.3） | 品牌词主打（页内优惠词都<150） |
| 93 | 第10批 | C | Character.AI | character ai free（12,100 / 83） |  |
| 94 | 第10批 | C | Fotor | fotor background remover（720 / 58.2） | 品牌词主打（页内优惠词都<150） |
| 95 | 第10批 | C | Leonardo | leonardo.ai pricing（320 / 50.8） |  |
| 96 | 第10批 | C | Cerebras | cerebras pricing（260 / 51.3） |  |
| 97 | 第10批 | C | Hugging Face | hugging face pricing（170 / 60.4） |  |

### 方案 (b) Canva、ChatGPT 例外提前到第 1 批（按建议）
Canva 频道 canva coupons code（22,200 / KD 43.0）和 ChatGPT 频道 chatgpt plans（18,100 / KD 47.4）都在 B 档。严格排序下它们分别在第 4 批和第 5 批；方案 (b) 把两页放到第 1 批第 2、3 位，原第 1 批的最后两页顺延，其余顺序不变。Canva 和 ChatGPT 的栏目仍按 KD 排。

| 批次 | 页数 | KD档 | 主打词美区合计 | 最高KD |
|---|---|---|---|---|
| 第1批 | 10 | A/B | 186,080 | 47.4 |
| 第2批 | 10 | A | 56,310 | 29.7 |
| 第3批 | 10 | A | 66,300 | 30 |
| 第4批 | 10 | A | 25,420 | 29.4 |
| 第5批 | 10 | A/B | 81,300 | 45.6 |
| 第6批 | 10 | A/B | 32,130 | 45.9 |
| 第7批 | 10 | A/B | 18,850 | 40.8 |
| 第8批 | 10 | B | 144,740 | 49.2 |
| 第9批 | 10 | B/C | 493,270 | 89.3 |
| 第10批 | 7 | C | 40,470 | 83 |

| 序号 | 批次 | KD档 | 页面 | 上线主打词（美区 / KD） | 备注 |
|---|---|---|---|---|---|
| 1 | 第1批 | A | HOME | ai free trial（880 / 15.3） |  |
| 2 | 第1批 | B | Canva | canva coupons code（22,200 / 43） | 例外提前 |
| 3 | 第1批 | B | ChatGPT | chatgpt plans（18,100 / 47.4） | 例外提前 |
| 4 | 第1批 | A | Claude | claude price（49,500 / 0） |  |
| 5 | 第1批 | A | OpenAI API | openai api price（12,100 / 0） |  |
| 6 | 第1批 | A | GitHub Copilot | github copilot price（8,100 / 24.3） |  |
| 7 | 第1批 | A | Perplexity | perplexity pricing（2,900 / 10.8） |  |
| 8 | 第1批 | A | Claude Code | claude coding pricing（33,100 / 5.1） |  |
| 9 | 第1批 | A | Claude 订阅·免费档/免费额度/免费API | claude usage（27,100 / 25.6） |  |
| 10 | 第1批 | A | ChatGPT·价格/套餐 | how much is chatgpt（12,100 / 24.5） |  |
| 11 | 第2批 | A | Claude API | claude api price（8,100 / 26.2） |  |
| 12 | 第2批 | A | Canva·学生/教育 | canva education（8,100 / 26.4） | 过渡词；正式主打 canva student（110,000 / KD 34.3） |
| 13 | 第2批 | A | GitHub Copilot·价格/套餐 | github copilot pro price（1,900 / 22） |  |
| 14 | 第2批 | A | OpenAI（其他） | openai subscriptions（1,900 / 25.1） |  |
| 15 | 第2批 | A | OpenAI API·价格/套餐 | openai api price calculator（720 / 15.1） |  |
| 16 | 第2批 | A | Perplexity·价格/套餐 | perplexity pro cost（880 / 22.3） | 过渡词；正式主打 perplexity pro subscription（2,400 / KD 37） |
| 17 | 第2批 | A | 免费额度 | free ai credits（110 / 24.8） |  |
| 18 | 第2批 | A | Canva·价格/套餐 | canva pro subscription（18,100 / 22.7） |  |
| 19 | 第2批 | A | Microsoft Copilot | microsoft 365 copilot price（6,600 / 11） |  |
| 20 | 第2批 | A | Cursor | cursor price（9,900 / 29.7） |  |
| 21 | 第3批 | A | Kling | kling ai price（1,300 / 19.5） |  |
| 22 | 第3批 | A | Perplexity·学生/教育 | perplexity pro for students（1,000 / 29.6） |  |
| 23 | 第3批 | A | Microsoft 365 Copilot·价格/套餐 | microsoft 365 copilot for business（14,800 / 11.3） |  |
| 24 | 第3批 | A | Cursor·价格/套餐 | cursor models pricing（2,400 / 3.1） |  |
| 25 | 第3批 | A | Copilot Studio | microsoft copilot studio price（1,000 / 0） |  |
| 26 | 第3批 | A | Microsoft Copilot 个人版·价格/套餐 | microsoft copilot pro pricing（1,600 / 25.6） | 过渡词；正式主打 microsoft copilot pro subscription（6,600 / KD 42.3） |
| 27 | 第3批 | A | Kimi | kimi price（1,000 / 3.9） |  |
| 28 | 第3批 | A | Kiro | kiro price（1,300 / 27.3） |  |
| 29 | 第3批 | A | 豆包 Doubao | doubao（27,100 / 30） | 品牌词主打（页内优惠词都<150） |
| 30 | 第3批 | A | Lovart | lovart ai（14,800 / 12.9） | 品牌词主打（页内优惠词都<150） |
| 31 | 第4批 | A | Grok | grok price（5,400 / 0） |  |
| 32 | 第4批 | A | CapCut | is capcut free（14,800 / 29.4） |  |
| 33 | 第4批 | A | Grok·价格/套餐 | how much is grok（1,600 / 21.7） | 过渡词；正式主打 grok bot pricing（5,400 / KD 40.3） |
| 34 | 第4批 | A | Replit | replit cost（390 / 0） |  |
| 35 | 第4批 | A | MiniMax | minimax price（390 / 0.3） |  |
| 36 | 第4批 | A | Qwen | qwen price（480 / 4.4） |  |
| 37 | 第4批 | A | Sora | sora 2 pricing（590 / 23.2） | 过渡词；正式主打 sora pricing（880 / KD 38.4） |
| 38 | 第4批 | A | Windsurf | windsurf price（590 / 24.4） |  |
| 39 | 第4批 | A | GLM / Z.ai | z.ai pricing（590 / 24.6） | 过渡词；正式主打 z.ai coding plan（1,300 / KD 37.3） |
| 40 | 第4批 | A | OpenCode | opencode pricing（590 / 25.9） |  |
| 41 | 第5批 | A | Lovable | lovable student discount（390 / 22.1） |  |
| 42 | 第5批 | A | v0 | v0 pricing（210 / 12） |  |
| 43 | 第5批 | B | Canva·免费试用 | canva pro free trial（18,100 / 31） |  |
| 44 | 第5批 | B | Claude 订阅·价格/套餐 | claude pro subscription（22,200 / 43.8） |  |
| 45 | 第5批 | B | ChatGPT·免费试用 | chatgpt free trial（18,100 / 40.6） |  |
| 46 | 第5批 | B | Canva·免费档/免费额度/免费API | is canva free（14,800 / 43.2） |  |
| 47 | 第5批 | B | Midjourney | midjourney prices（2,400 / 45.6） |  |
| 48 | 第5批 | B | Google Gemini | google ai subscription（1,900 / 41.5） |  |
| 49 | 第5批 | A | Gemini / Google AI 订阅·价格/套餐 | gemini advanced subscription（1,900 / 0） | 过渡词；正式主打 google ai plus subscription（90,500 / KD 38.9） |
| 50 | 第5批 | A | Gemini API / AI Studio | gemini api costs（1,300 / 3.3） | 过渡词；正式主打 google ai studio free plan（8,100 / KD 45.2） |
| 51 | 第6批 | A | Veo | veo price（720 / 0） |  |
| 52 | 第6批 | B | GitHub Copilot·学生/教育 | github copilot for students（590 / 38.8） |  |
| 53 | 第6批 | B | 学生 | ai student discounts（320 / 32.4） |  |
| 54 | 第6批 | B | Microsoft 365 Copilot·免费档/免费额度/免费API | microsoft 365 copilot free version（18,100 / 34.6） |  |
| 55 | 第6批 | B | Kling·免费档/免费额度/免费API | kling ai free（2,900 / 37.6） |  |
| 56 | 第6批 | B | Cursor·免费档/免费额度/免费API | is cursor free（2,900 / 45.9） |  |
| 57 | 第6批 | B | Gemini / Google AI 订阅·学生/教育 | google ai pro for student（2,400 / 45.4） |  |
| 58 | 第6批 | B | Gemini / Google AI 订阅·免费试用 | google ai pro free trial（1,600 / 36.7） |  |
| 59 | 第6批 | B | Google Antigravity | google antigravity pricing（1,300 / 35.9） |  |
| 60 | 第6批 | B | Midjourney·价格/套餐 | midjourney basic plan（1,300 / 44.6） |  |
| 61 | 第7批 | B | API平台 | cheapest llm api（260 / 35.8） |  |
| 62 | 第7批 | A | AWS Bedrock | aws bedrock price（2,400 / 26.1） |  |
| 63 | 第7批 | A | OpenRouter | openrouter price（1,600 / 21.9） | 过渡词；正式主打 openrouter free models（2,900 / KD 36.7） |
| 64 | 第7批 | A | Azure OpenAI | azure openai service pricing（590 / 18.3） |  |
| 65 | 第7批 | B | HeyGen | heygen price（2,400 / 38） |  |
| 66 | 第7批 | B | DeepSeek | deepseek price（2,400 / 40.2） |  |
| 67 | 第7批 | B | DeepSeek·价格/套餐 | deepseek api price（3,600 / 31.5） |  |
| 68 | 第7批 | B | Higgsfield | higgsfield ai price（2,400 / 40.8） |  |
| 69 | 第7批 | B | ElevenLabs | elevenlabs price（1,900 / 36.3） |  |
| 70 | 第7批 | B | Notion AI | notion ai price（1,300 / 33.8） |  |
| 71 | 第8批 | B | WorkBuddy | workbuddy（49,500 / 43.6） | 品牌词主打（页内优惠词都<150） |
| 72 | 第8批 | B | Udio | udio（27,100 / 38.3） | 品牌词主打（页内优惠词都<150） |
| 73 | 第8批 | B | Pixelcut | pixelcut（18,100 / 32.4） | 品牌词主打（页内优惠词都<150） |
| 74 | 第8批 | B | Vidu | vidu ai（18,100 / 48.6） | 品牌词主打（页内优惠词都<150） |
| 75 | 第8批 | B | Dify | dify（14,800 / 38） | 品牌词主打（页内优惠词都<150） |
| 76 | 第8批 | B | Grok·免费档/免费额度/免费API | is grok free（8,100 / 41） |  |
| 77 | 第8批 | B | Grok·免费试用 | grok free trial（4,400 / 49.2） |  |
| 78 | 第8批 | B | Kimi Code | kimi code plans（3,600 / 42.6） |  |
| 79 | 第8批 | B | Devin | devin pricing（720 / 49） |  |
| 80 | 第8批 | B | Groq | groq free tier（320 / 40.4） |  |
| 81 | 第9批 | B | Amazon Q Developer | amazon q developer pricing（170 / 35.9） |  |
| 82 | 第9批 | C | Microsoft Copilot 个人版·免费档/免费额度/免费API | microsoft copilot free version（9,900 / 89.3） |  |
| 83 | 第9批 | C | D-ID | d-id（201,000 / 66.4） | 品牌词主打（页内优惠词都<150） |
| 84 | 第9批 | C | Pika | pika（110,000 / 51.8） | 品牌词主打（页内优惠词都<150） |
| 85 | 第9批 | C | Runway | runway ai（40,500 / 84.6） | 品牌词主打（页内优惠词都<150） |
| 86 | 第9批 | C | Replicate | replicate（33,100 / 71.4） | 品牌词主打（页内优惠词都<150） |
| 87 | 第9批 | C | Trae | trae（27,100 / 62.1） | 品牌词主打（页内优惠词都<150） |
| 88 | 第9批 | C | Fireflies | fireflies ai（27,100 / 67.1） | 品牌词主打（页内优惠词都<150） |
| 89 | 第9批 | C | Cline | cline（22,200 / 53.5） | 品牌词主打（页内优惠词都<150） |
| 90 | 第9批 | C | Mistral | mistral ai（22,200 / 65） | 品牌词主打（页内优惠词都<150） |
| 91 | 第10批 | C | Jasper | jasper ai（14,800 / 55.4） | 品牌词主打（页内优惠词都<150） |
| 92 | 第10批 | C | Coze | coze（12,100 / 57.3） | 品牌词主打（页内优惠词都<150） |
| 93 | 第10批 | C | Character.AI | character ai free（12,100 / 83） |  |
| 94 | 第10批 | C | Fotor | fotor background remover（720 / 58.2） | 品牌词主打（页内优惠词都<150） |
| 95 | 第10批 | C | Leonardo | leonardo.ai pricing（320 / 50.8） |  |
| 96 | 第10批 | C | Cerebras | cerebras pricing（260 / 51.3） |  |
| 97 | 第10批 | C | Hugging Face | hugging face pricing（170 / 60.4） |  |

## 6. 待补KD后定批次：164 页

- 这 164 页的主打词都过了门槛（门槛按量判，不依赖 KD），补 KD 后按档位插入批次。其中 106 页用品牌词主打，58 页用优惠词主打。
- 合并掉的 20 页里，有 20 页最佳词同样是 KD未查。这些页即使补了 KD 也不会恢复成独立 URL，因为量不够。
- 月搜最高的待补页：PixAI pixai（110,000）；Civitai civitai（110,000）；SeaArt seaart ai（33,100）；NightCafe nightcafe（33,100）；Abacus ChatLLM abacus ai（22,200）；Emergent emergent ai（22,200）；Consensus consensus ai（18,100）；Playground playground ai（14,800）；通义万相 Wan wan 2.2（14,800）；Riverside riverside fm（14,800）；Superhuman superhuman ai（12,100）；Wordtune wordtune（12,100）；Beautiful.ai beautiful.ai（12,100）；LTX Studio ltx studio（12,100）；Merlin merlin ai（12,100）。完整清单见 pending-kd.csv。

## 7. 结构图（简化）

```mermaid
flowchart LR
  HOME["首页 · ai free trial<br/>880 / KD 15.3<br/>+ 优惠码模块（原 HUB-优惠码并入）"]
  HOME --> HUB_免费额度["类型频道：免费额度<br/>free ai credits 110 / KD 24.8"]
  HOME --> HUB_学生["类型频道：学生优惠<br/>ai student discounts 320 / KD 32.4"]
  HOME --> HUB_API平台["类型频道：API 平台优惠<br/>cheapest llm api 260 / KD 35.8"]
  HOME -.-> HUB_新用户["新用户（noindex 导航）"]
  HOME --> HUB_产品地图["产品地图（导航，不打词）"]
  HOME --> CH["19 个产品频道"]
  CH --> C_Claude["Claude<br/>claude price 49,500 / KD 0<br/>栏目 URL 4 · 模块 3"]
  CH --> C_Canva["Canva<br/>canva coupons code 22,200 / KD 43<br/>栏目 URL 5 · 模块 0"]
  CH --> C_ChatGPT["ChatGPT<br/>chatgpt plans 18,100 / KD 47.4<br/>栏目 URL 2 · 模块 3"]
  CH --> C_OpenAIAPI["OpenAI API<br/>openai api price 12,100 / KD 0<br/>栏目 URL 2 · 模块 1"]
  CH --> C_Cursor["Cursor<br/>cursor price 9,900 / KD 29.7<br/>栏目 URL 2 · 模块 3"]
  CH --> C_GitHubCopilot["GitHub Copilot<br/>github copilot price 8,100 / KD 24.3<br/>栏目 URL 2 · 模块 3"]
  CH --> C_MicrosoftCopilot["Microsoft Copilot<br/>microsoft 365 copilot price 6,600 / KD 11<br/>栏目 URL 5 · 模块 3"]
  CH --> C_Grok["Grok<br/>grok price 5,400 / KD 0<br/>栏目 URL 3 · 模块 3"]
  CH --> C_Perplexity["Perplexity<br/>perplexity pricing 2,900 / KD 10.8<br/>栏目 URL 2 · 模块 4"]
  CH --> C_Higgsfield["Higgsfield<br/>higgsfield ai price 2,400 / KD 40.8<br/>栏目 URL 0 · 模块 4"]
  CH --> C_DeepSeek["DeepSeek<br/>deepseek price 2,400 / KD 40.2<br/>栏目 URL 1 · 模块 1"]
  CH --> C_HeyGen["HeyGen<br/>heygen price 2,400 / KD 38<br/>栏目 URL 0 · 模块 6"]
  CH --> C_Midjourney["Midjourney<br/>midjourney prices 2,400 / KD 45.6<br/>栏目 URL 2 · 模块 3"]
  CH --> C_GoogleGemini["Google Gemini<br/>google ai subscription 1,900 / KD 41.5<br/>栏目 URL 7 · 模块 9"]
  CH --> C_ElevenLabs["ElevenLabs<br/>elevenlabs price 1,900 / KD 36.3<br/>栏目 URL 0 · 模块 5"]
  CH --> C_Kiro["Kiro<br/>kiro price 1,300 / KD 27.3<br/>栏目 URL 0 · 模块 2"]
  CH --> C_Kling["Kling<br/>kling ai price 1,300 / KD 19.5<br/>栏目 URL 1 · 模块 3"]
  CH --> C_NotionAI["Notion AI<br/>notion ai price 1,300 / KD 33.8<br/>栏目 URL 0 · 模块 4"]
  CH --> C_Kimi["Kimi<br/>kimi price 1,000 / KD 3.9<br/>栏目 URL 0 · 模块 5"]
  HUB_产品地图 --> PM["产品主页 163 个<br/>KD 已知 32 · 待补KD 131"]
  HUB_产品地图 -.-> PMC["产品卡片（低于 150 并入）17 个"]
  HUB_API平台 --> AP["API 平台产品页 37 个<br/>KD 已知 7 · 待补KD 30"]
  HUB_API平台 -.-> APC["产品卡片（低于 150 并入）2 个"]
```

## 8. 文件
- report：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-report-2026-11-30-PST.md`
- workbook：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-workbook-2026-11-30-PST.xlsx`
- pages：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-pages-2026-11-30-PST.csv`
- batches-strict-kd：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-batches-strict-kd-2026-11-30-PST.csv`
- batches-canva-chatgpt-first：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-batches-canva-chatgpt-first-2026-11-30-PST.csv`
- merged-pages：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-merged-pages-2026-11-30-PST.csv`
- pending-kd：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-pending-kd-2026-11-30-PST.csv`
- head-changes：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-head-changes-2026-11-30-PST.csv`
- word-assignment：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-word-assignment-2026-11-30-PST.csv`
- homonym-removed：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-homonym-removed-2026-11-30-PST.csv`
- structure-mermaid：`/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v6-structure-mermaid-2026-11-30-PST.md`

注意：
- 门槛和相关性系数是本版设定的规则，没有实测依据。数值可调，调了以后重跑 build6.py → stage2.py → report6.py 即可。
- 品牌词主打的产品主页，按「有优惠词尽量用」的原则，页面里仍要把价格和免费档放在首屏模块。
- 同名剔除是按关键词规则做的，没有新查前十，所以 Eden AI 剩下的 eden ai 本身也可能混有 Eden AI World 的流量。
