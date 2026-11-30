# channel-split v6 结构图（简化）

实线 = 独立 URL；虚线 = 导航或并入卡片。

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
