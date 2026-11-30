import pandas as pd, numpy as np, re, warnings, sys, collections; warnings.filterwarnings('ignore')
D='/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/'
S=pd.read_pickle(D+'channel-split-v6-build-2026-11-30/stage1.pkl'); w=S['w'].copy(); owner=S['owner'].copy()
NPK=pd.read_pickle('newprod.pkl')
GEN='泛免费工具（暂存）'; HUBF='类别词（无品牌，归类型频道/首页）'
# ---------- word fixes (哥飞 v6 review) ----------
w['v7处理']=w['v6处理']
rm=w['关键词'].eq('chatgpt free o'); w.loc[rm,'v7处理']='剔除：截断残词（哥飞 v6 复核）'; owner[rm]='剔除：v7 截断残词'
w.loc[w['关键词'].eq('claude usage'),'意图备注']='意图错配：用法/用量，不是免费额度（哥飞 v6 复核）'
w.loc[(w['产品实体']=='FLUX')&w['关键词'].str.match(r'^flux ai\b'),'意图备注']='同名风险：flux ai 前十第 1 是 flux.ai（PCB 设计 AI）'
w.loc[w['关键词'].eq('chatgpt price plan'),'意图备注']='月均被 2026-06 单月 368,000 拉高，最新一月 6,600（哥飞实测），弃用'
# ---------- add new products + Jimeng ----------
N=NPK['N'].copy(); J=NPK['J'].copy()
J=J.rename(columns={'美国月搜':'us','全球月搜':'gl'}); J['产品实体']='Dreamina'; J['产品家族']='Dreamina'; J['KD用值']=pd.to_numeric(J['KD'],errors='coerce')
DEAL=re.compile(r'\b(price|prices|pricing|cost|costs|plan|plans|subscription|free|trial|student|students|discount|code|coupon|promo|credits?|premium|pro|plus|paid|how much)\b')
J['意图大类']=J['关键词'].map(lambda s:'优惠/价格' if DEAL.search(s) else '品牌/导航'); J['待定标记']=''; J['存疑标记']=''
def dtype(s):
    if re.search(r'student|education',s): return '学生/教育'
    if re.search(r'trial',s): return '免费试用'
    if re.search(r'code|coupon|promo|discount',s): return '优惠码/折扣'
    if re.search(r'free|credit',s): return '免费档/免费额度/免费API'
    if DEAL.search(s): return '价格/套餐'
    return '品牌/导航'
add=pd.concat([N.assign(来源='v7 新产品（37 候选）'),J.assign(来源='v7 即梦并入 Dreamina')],ignore_index=True)
add=add[~add['关键词'].isin(set(w['关键词']))].drop_duplicates('关键词')
add['优惠类型']=add['关键词'].map(dtype)
add['意图备注']=''; add['计入合计']=True; add['us_dedup']=add['us']; add['broad']=False; add['多品牌']=''; add['匹配品牌文本']=add['产品实体'].str.lower()
add['v7处理']=add['来源']; add['dup_kind']=''; add['dup_of']=''
keep=[c for c in w.columns if c in add.columns]
start=w.index.max()+1; add.index=range(start,start+len(add))
w=pd.concat([w,add[keep+['存疑标记']]],axis=0); owner=pd.concat([owner,pd.Series('',index=add.index)])
w['存疑标记']=w['存疑标记'].fillna('')
# ---------- volume basis ----------
LATEST={'chatgpt plans':33100,'chatgpt price plan':6600,'chatgpt pricing':33100,'workbuddy':110000,'civitai':60500,'doubao':27100,'d-id':301000,'pika':135000,'canva coupons code':18100}
w['最新一月']=w['关键词'].map(LATEST)
# ---------- suspect grouped volumes ----------
grp_rep=set(w.loc[w['dup_kind'].astype(str).str.startswith('疑似分组量'),'dup_of'].astype(str))
w['疑似归组量']=w['关键词'].isin({'google ai plus subscription','canva student'})
CONFIRMED={'canva coupons code','chatgpt plans','chatgpt pricing','claude price','openai api price','perplexity pricing','github copilot price','canva pro free trial'}
deal=w[(w['意图大类']=='优惠/价格')&w['us'].notna()&w['计入合计']]
mx=deal.groupby('产品实体')['us'].apply(lambda s: s.nlargest(2).tolist())
for ent,top in mx.items():
    if len(top)==2 and top[0]>=20000 and top[0]>=10*top[1]:
        w.loc[(w['产品实体']==ent)&(w['us']==top[0])&(w['意图大类']=='优惠/价格'),'疑似归组量']=True
# ---------- page assignment ----------
CHAN={'Claude':'Claude 订阅','ChatGPT':'ChatGPT','OpenAI API':'OpenAI API','Canva':'Canva','Google Gemini':'Gemini / Google AI 订阅','Microsoft Copilot':'Microsoft 365 Copilot'}
FOLD={'OpenAI（其他）':'CH-OpenAI API'}
fam_of=w.groupby('产品实体')['产品家族'].agg(lambda s:s.mode().iloc[0])
pid=pd.Series('',index=w.index)
live=~owner.astype(str).str.startswith('剔除')
for i in w.index[live]:
    pass
fam=w['产品家族']; ent=w['产品实体']
is_gen=fam.eq(GEN); is_hub=fam.eq(HUBF)
pid[live&is_gen]='暂存：泛免费工具（不进页面）'
hubown=owner.where(owner.astype(str).str.startswith(('HUB-','HOME')),'')
pid[live&is_hub]=hubown[live&is_hub].replace({'HUB-优惠码':'HOME','':'HUB-产品地图'})
prod=live&~is_gen&~is_hub
for f,core in CHAN.items():
    m=prod&fam.eq(f)
    pid[m&(ent.eq(core)|w['broad'])]='CH-'+f
for e2,t in FOLD.items(): pid[prod&ent.eq(e2)]=t
rest=prod&pid.eq('')
pid[rest]='P-'+ent[rest]
pid[~live]=owner[~live]
w['v7页面']=pid
# page table
pages={}
for p,g in w[prod].groupby(pid[prod]):
    if p.startswith('CH-'):
        f=p[3:]; par='首页'; lvl='频道（= 核心产品主页）'; e2=CHAN[f]
    else:
        e2=p[2:]; f=fam_of.get(e2,e2)
        par=('CH-'+f) if f in CHAN else ('HUB-API平台' if str(f).startswith('AI API 平台') else 'HUB-产品地图')
        lvl='产品主页'
    pages[p]=dict(页面ID=p,层级=lvl,产品实体=e2,产品家族=f,上级=par,idx=list(g.index))
# ensure every entity in the 37-list that had zero words still gets a page (completeness)
for name,*_ in NPK['NP']:
    if 'P-'+name not in pages: pages['P-'+name]=dict(页面ID='P-'+name,层级='产品主页',产品实体=name,产品家族=name,上级='HUB-产品地图',idx=[])
w.loc[w['关键词'].isin(CONFIRMED),'疑似归组量']=False
pd.to_pickle(dict(w=w,pages=pages,CHAN=CHAN),'s1.pkl')
print(len(w), len(pages), collections.Counter(p['层级'] for p in pages.values()), collections.Counter(p['上级'] for p in pages.values()).most_common(8))
print('suspect',w['疑似归组量'].sum(), w.loc[w['疑似归组量']&(w['意图大类']=='优惠/价格')].sort_values('us',ascending=False)[['关键词','us']].head(12).values.tolist())
