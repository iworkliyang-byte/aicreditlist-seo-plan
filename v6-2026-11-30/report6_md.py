import pandas as pd, numpy as np, re, warnings; warnings.filterwarnings('ignore')
R=pd.read_pickle('report6.pkl'); S=pd.read_pickle('stage2.pkl'); T,HC,PENDo,MER,OUT=R['T'],R['HC'],R['PENDo'],R['MER'],R['OUT']
SA,SB,MERGED,HO,L,w=S['SA'],S['SB'],S['MERGED'],S['HOMO_OUT'],S['L'],S['w']
def fmt(v): return '' if v is None or (isinstance(v,float) and np.isnan(v)) or v=='' else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
def kdt(v): return 'KD未查' if v is None or v=='' or pd.isna(v) else fmt(v)
def short(pid):
    s=re.sub(r'^(CH|COL|PP|HUB)-','',pid); s=re.sub(r'（[^）]*）$','',s); return s
def btable(df):
    out=['| 序号 | 批次 | KD档 | 页面 | 上线主打词（美区 / KD） | 备注 |','|---|---|---|---|---|---|']
    for _,r in df.iterrows():
        note=''
        if r['v6主打词']!=r['上线主打词']: note=f"过渡词；正式主打 {r['v6主打词']}（{fmt(r['v6主打词美区'])} / KD {kdt(r['v6主打词KD'])}）"
        if '例外' in str(r['说明']): note=(note+'；' if note else '')+'例外提前'
        if r['主打词类型']=='品牌词': note=(note+'；' if note else '')+'品牌词主打（页内优惠词都<150）'
        out.append(f"| {r['发布序号']} | {r['批次']} | {r['KD档'][0]} | {short(r['页面ID'])} | {r['上线主打词']}（{fmt(r['上线主打词美区'])} / {kdt(r['上线主打词KD'])}） | {note} |")
    return '\n'.join(out)
def bsum(df):
    g=df.groupby('批次',sort=False).agg(n=('页面','size'),档=('KD档',lambda s:'/'.join(sorted(set(x[0] for x in s)))),us=('上线主打词美区','sum'),kd=('上线主打词KD','max'))
    return '\n'.join(['| 批次 | 页数 | KD档 | 主打词美区合计 | 最高KD |','|---|---|---|---|---|']+[f"| {i} | {r.n} | {r.档} | {fmt(r.us)} | {fmt(r.kd)} |" for i,r in g.iterrows()])
urlT=T[~T['v6层级'].str.startswith(('栏目（频道页内模块','产品卡片','首页模块'))]
lv=urlT['v6层级'].map(lambda s:'首页' if s=='首页' else ('类型频道/导航' if s.startswith('频道（优惠类型') or s.startswith('频道（产品地图') else ('产品频道' if s.startswith('频道') else ('栏目' if s=='栏目' else '产品主页'))))
cnt=lv.value_counts()
HCu=HC[~HC['v6层级'].str.startswith(('栏目（频道页内模块','产品卡片','首页模块'))]
dealch=HCu[HCu['主打词类型']=='优惠词']; brch=HCu[HCu['主打词类型']=='品牌词']
modch=HC[HC['v6层级'].str.startswith('栏目（频道页内模块')]
fix=T[T['页面ID'].isin(['PP-Aider','PP-Modal','PP-Novita AI','PP-文心快码 Comate','PP-Eden AI','PP-FLUX','PP-Requesty','PP-Factory Droid','PP-Mistral','PP-Vidu'])]
def hc_lines(df,n=None):
    df=df if n is None else df.head(n)
    return '\n'.join(['| 页面 | v5 主打词（美区 / KD） | v6 主打词（美区 / KD） |','|---|---|---|']+[f"| {short(r['页面ID'])} | {r['v5主打词'] or '—'}（{fmt(r['v5主打词美区'])} / {kdt(r['v5主打词KD'])}） | {r['v6主打词'] or '—'}（{fmt(r['v6主打词美区'])} / {kdt(r['v6主打词KD'])}） |" for _,r in df.iterrows()])
pend_merged=MERGED[MERGED['v6主打词KD'].isna()]
md=f"""# channel-split v6：门槛 + 重选主打词 + 两套发布批次（2026-11-30 PST）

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

## 2. 合并的页面：{len(MERGED)} 个；独立 URL 从 v5 的 285 个（10 批 102 + 待补KD 173 + 需复核 7 + 导航 3）降到 {len(urlT)} 个

- 被合并的 {len(MERGED)} 个页面：19 个低优先产品主页（优惠词和品牌词都 <150）变成上级页的「产品卡片」（产品地图 {(MERGED['上级URL页']=='HUB-产品地图').sum()} 个，API 平台频道 {(MERGED['上级URL页']=='HUB-API平台').sum()} 个），外加 HUB-优惠码 → 首页模块。
- 栏目 URL 没有被合并（38 个都过 200）；65 个原本就是模块的栏目继续做模块。
- 另外删掉 2 个旧实体页（「Claude免费版与用量限额」「Claude消费订阅」），见第 4 节。
- 现有独立 URL {len(urlT)} 个：首页 1、产品频道 {cnt.get('产品频道',0)}、类型频道与导航 {cnt.get('类型频道/导航',0)}（含 noindex 新用户页、产品地图）、栏目 {cnt.get('栏目',0)}、产品主页 {cnt.get('产品主页',0)}。
- 被合并页面的词全部改挂上级 URL，每个词仍然只有一个归属（词表列「v6归属URL页」）。

| 被合并页面 | 最佳主打词（美区 / KD） | 并入 |
|---|---|---|
""" + '\n'.join(f"| {short(r['页面ID'])} | {r['v6主打词'] or '无可用词'}（{fmt(r['v6主打词美区'])} / {kdt(r['v6主打词KD'])}） | {r['上级URL页']} |" for _,r in MERGED.iterrows()) + f"""

## 3. 页内重选主打词

公式：`加权分 = 美区月搜 ÷ (KD+10) × 相关性系数`，只在过门槛的词里选；优惠/价格词优先，没有才用品牌词。KD≤50 优先，然后是 KD>50，最后才是 KD未查。前两名加权分差 <10% 时取量大的。

相关性系数（相乘）：多品牌词 ×0.5；带具体型号或版本（sonnet、v4、flash 等，品牌名自带数字不算）×0.7；非美区地名或币种 ×0.6；非英语（gratis、precio、ia 等）×0.5；去掉品牌词和优惠词后还剩 2 个以上修饰词 ×0.8；残句（以 vs 结尾）×0.3；他站或游戏词 ×0.5；歧义裸品牌词 ×0.6；栏目内类型不符 ×0.8。系数 ≤0.5 的词不能做主打词。过渡词要求系数 ≥0.8。

v5 的 KD 档和过渡词逻辑保留：KD>50 的主打词先换成页内 KD≤50 的过渡词；30–50 档的页如果有 KD≤30、月搜 ≥500 的优惠词，就先用它上线。新增要求：过渡词本身也要过所在层级的门槛。

**主打词变化共 {len(HC)} 处**（独立 URL {len(HCu)} 处，模块 {len(HC)-len(HCu)} 处）：
- {len(brch)} 个产品主页从「量很小的优惠词」换成品牌词，因为页内没有 ≥150 的优惠词。这正对应「相关性高但量太低没意义」。例如：
{hc_lines(brch.sort_values('v6主打词美区',ascending=False),12)}
- {len(dealch)} 个页面换成量更大的优惠词：
{hc_lines(dealch)}
- 模块栏目的主打词也重选了 {len(modch)} 处（不单独发 URL，只影响页内小标题），例如 ChatGPT·学生 chat gpt review for students（10）→ chatgpt student discount（6,600 / KD 66.7）、OpenAI API·免费档 openai api free tier（110）→ openai api credits（1,000）。完整清单见 head-changes.csv。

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

**重扫结果**：在品牌/导航词（≥200）里检查不带 AI 语境的词，并对每个主打词看前十。同名词一共剔除 {len(HO)} 个（{', '.join(f'{k} {v}' for k,v in HO.groupby('产品实体').size().sort_values(ascending=False).items())}），清单见 homonym-removed.csv。另外改了 5 个主打词：
- FLUX：flux ai 前十第 1 是 flux.ai，那是 PCB 设计 AI，和 BFL 的 FLUX 同名。改用 black forest labs（5,400 / KD未查）。
- Vidu：v5 用的 vidu a i（KD 25）是同量分组里的错拼。改用正写 vidu ai（18,100 / KD 48.6），不靠错拼词把 KD 压低。
- Mistral：mistral ia 是西班牙语或法语拼法，改用 mistral ai（同组 22,200 / KD 65.0）。
- Requesty：裸词 requesty 90,500，而 requesty ai 只有 170，量级不符，疑似 request 的拼写变体。改用 requesty ai。
- Factory Droid：factory ai 太泛，改用 factory droid（1,900）。

**仍需看一眼的主打词**：pika、replicate、cline、coze、udio 这几个裸品牌词，前十第 1 是官网，但同一页里也有词典或百科（同名）结果。作为产品主页的品牌词可以用，正式上线前建议人工看一遍前十。

## 5. 发布批次（每批 10 个 URL，首页第 1，栏目不早于所属频道，API 平台产品页不早于 API 平台频道）

已取消 v5 的「A 档小页排在 B 档之后」规则，因为小页已经合并。共有 {len(SA)} 个页面带 KD，可以排批次。

### 方案 (a) 严格按 KD 排
{bsum(SA)}

{btable(SA)}

### 方案 (b) Canva、ChatGPT 例外提前到第 1 批（按建议）
Canva 频道 canva coupons code（22,200 / KD 43.0）和 ChatGPT 频道 chatgpt plans（18,100 / KD 47.4）都在 B 档。严格排序下它们分别在第 4 批和第 5 批；方案 (b) 把两页放到第 1 批第 2、3 位，原第 1 批的最后两页顺延，其余顺序不变。Canva 和 ChatGPT 的栏目仍按 KD 排。

{bsum(SB)}

{btable(SB)}

## 6. 待补KD后定批次：{len(PENDo)} 页

- 这 {len(PENDo)} 页的主打词都过了门槛（门槛按量判，不依赖 KD），补 KD 后按档位插入批次。其中 {(PENDo['主打词类型']=='品牌词').sum()} 页用品牌词主打，{(PENDo['主打词类型']=='优惠词').sum()} 页用优惠词主打。
- 合并掉的 {len(MERGED)} 页里，有 {len(pend_merged)} 页最佳词同样是 KD未查。这些页即使补了 KD 也不会恢复成独立 URL，因为量不够。
- 月搜最高的待补页：{'；'.join(f"{short(r['页面ID'])} {r['上线主打词']}（{fmt(r['上线主打词美区'])}）" for _,r in PENDo.head(15).iterrows())}。完整清单见 pending-kd.csv。

## 7. 结构图（简化）

{MER}

## 8. 文件
""" + '\n'.join(f"- {k}：`{v}`" for k,v in OUT.items()) + """

注意：
- 门槛和相关性系数是本版设定的规则，没有实测依据。数值可调，调了以后重跑 build6.py → stage2.py → report6.py 即可。
- 品牌词主打的产品主页，按「有优惠词尽量用」的原则，页面里仍要把价格和免费档放在首屏模块。
- 同名剔除是按关键词规则做的，没有新查前十，所以 Eden AI 剩下的 eden ai 本身也可能混有 Eden AI World 的流量。
"""
open(OUT['report'],'w').write(md)
with pd.ExcelWriter(OUT['workbook']) as xw:
    pd.DataFrame({'说明':md.split('\n')}).to_excel(xw,sheet_name='说明',index=False)
    SA.to_excel(xw,sheet_name='批次-严格KD',index=False); SB.to_excel(xw,sheet_name='批次-Canva+ChatGPT提前',index=False)
    PENDo.to_excel(xw,sheet_name='待补KD',index=False); MERGED.to_excel(xw,sheet_name='合并页面',index=False); HC.to_excel(xw,sheet_name='主打词变化',index=False)
    T.to_excel(xw,sheet_name='页面总表',index=False); HO.to_excel(xw,sheet_name='同名剔除',index=False)
    R['wa'].to_excel(xw,sheet_name='词归属',index=True,index_label='行号')
print('ok', len(md))
