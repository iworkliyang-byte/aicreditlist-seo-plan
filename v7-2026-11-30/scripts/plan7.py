import pandas as pd, numpy as np, re, warnings, collections; warnings.filterwarnings('ignore')
S=pd.read_pickle('s1.pkl'); w,pages,CHAN=S['w'],S['pages'],S['CHAN']
DEALV=set('price prices pricing cost costs plan plans subscription subscriptions free trial trials student students education edu discount discounts code codes coupon coupons promo deal deals how much is does per month monthly year yearly annual pro plus premium team teams business enterprise api credits credit tokens token limit limits tier tiers paid offer offers cheap cheapest worth it for the a of to in and vs'.split())
GEO=re.compile(r'\b(india|indian|uk|canada|australia|pakistan|philippines|nigeria|europe|eu|inr|rupees?|pkr|naira|euros?|pounds?|aud|cad|singapore|malaysia|indonesia|bangladesh|egypt|kenya|south africa|uae|dubai|brazil|mexico|japan|korea|china)\b')
NONEN=re.compile(r'\b(gratis|gratuit|gratuito|kostenlos|precio|preço|prix|preis|descuento|cupom|cupon|rabatt|ia)\b')
VER=re.compile(r'\b(sonnet|opus|haiku|flash|turbo|mini|nano|lite|o\d|v\d+(\.\d+)?|\d+(\.\d+)?)\b')
GRAYH=re.compile(r'apk|mod\b|crack|hack|jailbreak|account for sale|key\b')
def btoks(p):
    s=set()
    for t in w.loc[p['idx'],'匹配品牌文本'].dropna().astype(str).head(200): s|=set(re.findall(r'[a-z0-9\.]+',t.lower()))
    return s|set(re.findall(r'[a-z0-9\.]+',str(p['产品实体']).lower()))
def rel(r,bt):
    s=r['关键词'].lower(); x=1.0; why=[]
    if r.get('多品牌')=='是': x*=0.5; why.append('多品牌')
    if VER.search(' '.join(t for t in s.split() if t not in bt and t!='365')): x*=0.7; why.append('具体型号/版本')
    if GEO.search(s): x*=0.6; why.append('非美区地名/币种')
    if NONEN.search(s): x*=0.5; why.append('非英语')
    if GRAYH.search(s): x*=0.3; why.append('破解/灰色')
    if len([t for t in s.split() if t not in DEALV and t not in bt])>2: x*=0.8; why.append('长尾修饰多')
    return x,'、'.join(why)
OVR={'CH-Canva':('canva pro free trial','哥飞 v6 复核：比 canva coupons code（KD 43、-24%）更合定位')}
def head(p):
    e=w.loc[p['idx']]; e=e[(e['意图大类']=='优惠/价格')&e['计入合计']&e['us'].notna()&(e['us']>0)&(e['意图备注'].fillna('')=='')&~e['疑似归组量']]
    e=e[~e['关键词'].str.contains(r'\balternatives?\b|\breviews?\b|\bvs\b|reddit')]
    if p['层级'].startswith('频道') and p['页面ID']!='CH-Canva': e=e[e['broad']]
    if not len(e): return None,'页内没有带量的「品牌+价格/免费/优惠码」词：主打词待拓词（页面照常承载优惠信息）',e
    bt=btoks(p); rr=e.apply(lambda r: rel(r,bt),axis=1)
    e=e.assign(rel=[a for a,_ in rr],relwhy=[b for _,b in rr]); e=e[e['rel']>0.5]
    if not len(e): return None,'带量优惠词都相关性过低：主打词待定',e
    e=e.assign(adj=np.where(e['KD用值'].notna(),e['us']/(e['KD用值']+10)*e['rel'],np.nan),usadj=e['us']*e['rel'])
    if p['页面ID'] in OVR:
        kw,why=OVR[p['页面ID']]; m=e[e['关键词']==kw]
        if len(m): return m.iloc[0],'人工：'+why,e
    for lo,hi,tag in [(-1,40,'KD≤40'),(40,50,'KD 40–50')]:
        k=e[e['KD用值'].notna()&(e['KD用值']>lo)&(e['KD用值']<=hi)].sort_values('adj',ascending=False)
        if len(k):
            t=k.iloc[0]
            if len(k)>1 and k.iloc[1]['adj']>=0.9*t['adj'] and k.iloc[1]['us']>t['us']: t=k.iloc[1]
            return t,f'{tag} 内「月均÷(KD+10)×相关性」最高',e
    k=e[e['KD用值'].isna()].sort_values('usadj',ascending=False)
    if len(k): return k.iloc[0],'无 KD≤50 的优惠词；取 KD未查的优惠词里 月均×相关性 最高（待补KD）',e
    k=e.sort_values('adj',ascending=False)
    return k.iloc[0],'只有 KD>50 的优惠词（高KD，后上）',e
def band(k): return 'D' if k is None or pd.isna(k) else ('A' if k<=30 else 'B' if k<=50 else 'C')
SEC={'价格/套餐':'价格与套餐','免费档/免费额度/免费API':'免费档 / 免费额度 / 免费 API','免费试用':'免费试用','学生/教育':'学生 / 教育优惠','优惠码/折扣':'优惠码 / 折扣','新用户/首月':'新用户 / 首月价'}
rows=[]; secrows=[]
for pid,p in pages.items():
    h,st,e=head(p); allw=w.loc[p['idx']]
    dl=allw[allw['意图大类']=='优惠/价格']
    l1a=bool(((dl['KD用值']<=40)&dl['KD用值'].notna()).any())
    l1b=len(allw)>=3 and allw['us_dedup'].fillna(0).sum()>=100
    types=[t for t in SEC if (dl['优惠类型']==t).any()]
    for t in types:
        d=dl[dl['优惠类型']==t].sort_values('us',ascending=False)
        secrows.append(dict(页面ID=pid,产品实体=p['产品实体'],段落=SEC[t],词数=len(d),段落最大词=d.iloc[0]['关键词'],月均=d.iloc[0]['us'],KD=d.iloc[0]['KD用值']))
    hd=dict(主打词=h['关键词'] if h is not None else '',主打词月均=h['us'] if h is not None else np.nan,主打词最新一月=h['最新一月'] if h is not None else np.nan,主打词KD=h['KD用值'] if h is not None else np.nan)
    # interim (v5): B head with KD<=30 deal word >=500 and rel>=0.8
    interim=''
    if h is not None and band(hd['主打词KD'])=='B' and len(e) and 'rel' in e:
        x=e[(e['KD用值']<=30)&(e['us']>=500)&(e['rel']>=0.8)&(e['关键词']!=h['关键词'])]
        if p['层级'].startswith('频道') and pid!='CH-Canva': x=x[x['broad']]
        if len(x): x=x.sort_values('adj',ascending=False).iloc[0]; interim=f"{x['关键词']}（{int(x['us']):,} / KD {x['KD用值']:g}）"
    rows.append(dict(页面ID=pid,层级=p['层级'],产品实体=p['产品实体'],产品家族=p['产品家族'],上级=p['上级'],**hd,KD档=band(hd['主打词KD']),选词规则=st,
        可选过渡词=interim,第一层_有KD40内意图词=l1a,第一层_3词合计100=l1b,第一层通过=l1a or l1b,页内优惠段落='；'.join(SEC[t] for t in types) or '（表里暂无优惠词，按官方信息补段落）',
        词数=len(allw),优惠词数=len(dl),品牌导航词数=int((allw['意图大类']!='优惠/价格').sum()),去重月均合计=allw['us_dedup'].fillna(0).sum(),
        存疑标记='；'.join(sorted(set(x for x in allw.get('存疑标记',pd.Series(dtype=str)).fillna('') if x))),
        来源=('v7 新产品' if allw['v7处理'].astype(str).str.startswith('v7 新产品').all() and len(allw) else ('v7 新产品（表里无词）' if not len(allw) else 'v6 沿用'))))
P=pd.DataFrame(rows); SECT=pd.DataFrame(secrows)
# hubs
HUBS=[dict(页面ID='HOME',层级='首页',产品实体='—',产品家族='HOME',上级='',主打词='ai free trial',主打词月均=880,主打词最新一月=1300,主打词KD=15.3,KD档='A',选词规则='定位词不是流量词（哥飞）；优惠码模块用 H2 并入',第一层通过=True,页内优惠段落='免费试用清单；优惠码 / 折扣（H2）'),
 dict(页面ID='HUB-免费额度',层级='类型频道',产品实体='—',产品家族='HUB-免费额度',上级='首页',主打词='free ai credits',主打词月均=110,主打词最新一月=320,主打词KD=24.8,KD档='A',选词规则='按月均 110 记录（最新一月 320 只作标注）；按「优惠信息完整」规则存在，不受量线约束',第一层通过=True,页内优惠段落='全站免费档 / 免费额度 / 免费 API 汇总'),
 dict(页面ID='HUB-学生',层级='类型频道',产品实体='—',产品家族='HUB-学生',上级='首页',主打词='ai student discounts',主打词月均=320,主打词最新一月=np.nan,主打词KD=32.4,KD档='B',选词规则='沿用',第一层通过=True,页内优惠段落='全站学生 / 教育优惠汇总'),
 dict(页面ID='HUB-API平台',层级='类型频道',产品实体='—',产品家族='HUB-API平台',上级='首页',主打词='cheapest llm api',主打词月均=260,主打词最新一月=np.nan,主打词KD=35.8,KD档='B',选词规则='沿用',第一层通过=True,页内优惠段落='API 平台价格与免费额度汇总'),
 dict(页面ID='HUB-新用户',层级='类型频道（noindex）',产品实体='—',产品家族='HUB-新用户',上级='首页',主打词='',KD档='—',选词规则='导航，noindex',第一层通过=True,页内优惠段落='新用户 / 首月价汇总'),
 dict(页面ID='HUB-产品地图',层级='产品地图（导航）',产品实体='—',产品家族='HUB-产品地图',上级='首页',主打词='',KD档='—',选词规则='导航，不打词；每个产品一张优惠卡片',第一层通过=True,页内优惠段落='全部产品的价格 / 免费档 / 试用 / 学生 / 优惠码卡片')]
P=pd.concat([pd.DataFrame(HUBS),P],ignore_index=True)
for c in ['词数','优惠词数','品牌导航词数','去重月均合计']:
    for h in HUBS: P.loc[P['页面ID']==h['页面ID'],c]=int((w['v7页面']==h['页面ID']).sum()) if c=='词数' else np.nan
pd.to_pickle(dict(P=P,SECT=SECT),'s2.pkl')
print(P['层级'].value_counts()); print(P['KD档'].value_counts()); print('L1 fail',(~P['第一层通过']).sum(), 'no head',(P['主打词']=='').sum())
pd.set_option('display.width',250)
print(P[P['层级'].str.startswith('频道')][['页面ID','主打词','主打词月均','主打词KD','选词规则','可选过渡词']].to_string())
print(P[P['页面ID'].isin(['P-Perplexity','P-GitHub Copilot','P-Cursor','P-Grok','P-Claude Code','P-Claude API','P-Doubao','P-豆包 Doubao','P-WorkBuddy','P-Civitai','P-Pika','P-D-ID'])][['页面ID','主打词','主打词月均','主打词KD','KD档','第一层通过']].to_string())
