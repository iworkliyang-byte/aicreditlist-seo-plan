# channel-split v9 结构图（简化）

实线 = 计划独立 URL（核验前不上线、不进 sitemap）；虚线 = noindex、降为段落或第 2 URL 候选。

相对 v8：Canva 主打词改为 canva pro price（14,800 / KD 23.2，A 档）；Gemini 家族写死为 2 个独立 URL，google flow free 已记 KD 92.6 并否掉独立页。

```mermaid
flowchart LR
  HOME["首页 · ai free trial<br/>月均 880（最新一月 1,300）/ KD 15.3<br/>H2：优惠码模块"]
  HOME --> HUB_免费额度["类型频道：免费额度<br/>free ai credits 110 / KD 24.8"]
  HOME --> HUB_学生["类型频道：学生优惠<br/>ai student discounts 320 / KD 32.4"]
  HOME --> HUB_API平台["类型频道：API 平台优惠<br/>cheapest llm api 260 / KD 35.8"]
  HOME -.-> HUB_新用户["新用户（noindex，不进 sitemap）"]
  HOME --> HUB_产品地图["产品地图<br/>在册产品一张优惠卡片"]
  HOME --> C_Canva["频道 Canva<br/>canva pro price 14,800 / KD 23.2<br/>独立子产品主页 0 个"]
  HOME --> C_ChatGPT["频道 ChatGPT<br/>chatgpt plans 18,100 / KD 47.4<br/>独立子产品主页 1 个"]
  HOME --> C_Claude["频道 Claude<br/>claude price 49,500 / KD 0<br/>独立子产品主页 2 个"]
  HOME --> C_GoogleGemini["频道 Google Gemini<br/>google ai pricing 1,000 / KD 33.9<br/>独立子产品主页 1 个<br/>另有 9 个子产品降为段落"]
  HOME --> C_MicrosoftCopilot["频道 Microsoft Copilot<br/>microsoft 365 copilot price 6,600 / KD 11<br/>独立子产品主页 2 个"]
  HOME --> C_OpenAIAPI["频道 OpenAI API<br/>openai api price 12,100 / KD 0<br/>独立子产品主页 0 个"]
  HUB_产品地图 --> PM["独立产品主页 219 个<br/>已排批次 44 · 待预筛 39 · 低量分流 96 · 信息页 40"]
  HUB_API平台 --> AP["独立 API 平台产品主页 39 个<br/>已排批次 8 · 待预筛 6 · 低量分流 18 · 信息页 7"]
  C_GoogleGemini -.-> GEMSEC["Gemini 其余 9 个子产品<br/>降为频道内段落，不独立发布<br/>google flow free 已测 KD 92.6，否掉独立页"]
  PM -.-> E2["第 2 个 URL 候选（下载/取消/学生）<br/>登录簇已全部取消专页"]
```

## 口径

- 结构图上的月均是该页**主打词**的表内美区月均（口径 1），不是页内全部已归属词的去重合计。
- 当前全部六字段未核验，计划独立 URL 均尚未上线、当前 sitemap = 0。