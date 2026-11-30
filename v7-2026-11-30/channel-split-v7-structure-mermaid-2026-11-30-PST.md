# channel-split v7 结构图（简化）

实线 = 独立 URL；虚线 = noindex 或候选。

```mermaid
flowchart LR
  HOME["首页 · ai free trial<br/>月均 880（最新一月 1,300）/ KD 15.3<br/>H2：优惠码模块"]
  HOME --> HUB_免费额度["类型频道：免费额度<br/>free ai credits 110 / KD 24.8"]
  HOME --> HUB_学生["类型频道：学生优惠<br/>ai student discounts 320 / KD 32.4"]
  HOME --> HUB_API平台["类型频道：API 平台优惠<br/>cheapest llm api 260 / KD 35.8"]
  HOME -.-> HUB_新用户["新用户（noindex）"]
  HOME --> HUB_产品地图["产品地图<br/>每个产品一张优惠卡片"]
  HOME --> C_Canva["频道 Canva<br/>canva pro free trial 18,100 / KD 31<br/>子产品主页 0 个"]
  HOME --> C_ChatGPT["频道 ChatGPT<br/>chatgpt plans 18,100 / KD 47.4<br/>子产品主页 1 个"]
  HOME --> C_Claude["频道 Claude<br/>claude price 49,500 / KD 0<br/>子产品主页 2 个"]
  HOME --> C_GoogleGemini["频道 Google Gemini<br/>google ai pricing 1,000 / KD 33.9<br/>子产品主页 10 个"]
  HOME --> C_MicrosoftCopilot["频道 Microsoft Copilot<br/>microsoft 365 copilot price 6,600 / KD 11<br/>子产品主页 2 个"]
  HOME --> C_OpenAIAPI["频道 OpenAI API<br/>openai api price 12,100 / KD 0<br/>子产品主页 0 个"]
  HUB_产品地图 --> PM["产品主页 223 个<br/>已排批次 44 · 待补KD 135 · 信息页 44"]
  HUB_API平台 --> AP["API 平台产品主页 39 个<br/>已排批次 8 · 待补KD 24 · 信息页 7"]
  PM -.-> E2["第 2 个 URL 候选（入口词 / 学生）<br/>需先验证前十重合度"]
```
