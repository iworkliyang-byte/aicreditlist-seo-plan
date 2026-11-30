import pandas as pd, numpy as np, re, warnings, collections; warnings.filterwarnings('ignore')
S=pd.read_pickle('s1.pkl'); w=S['w']; T=pd.read_pickle('s2.pkl'); P,SECT=T['P'],T['SECT']
fmt=lambda v: '' if v is None or (isinstance(v,float) and np.isnan(v)) else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
# ---------- entry-word plan ----------
live=~w['v7页面'].astype(str).str.startswith(('剔除','暂存'))
E=w[live&w['待定标记'].isin(['登录','下载','取消','退款'])&w['计入合计']&~w['关键词'].str.contains(r'apk|mod\b|crack|hack|for pc free download full')].copy()
E['簇']=E['待定标记'].map({'登录':'登录','下载':'下载/安装','取消':'取消/退款','退款':'取消/退款'})
rows=[]
for (pid,c),g in E.groupby(['v7页面','簇']):
    g=g.sort_values('us',ascending=False); tot=g['us_dedup'].fillna(0).sum(); top=g.iloc[0]
    kdk=g['KD用值'].dropna(); best=kdk.min() if len(kdk) else np.nan
    if tot>=5000:
        if c=='登录':
            if pd.notna(top['KD用值']) and top['KD用值']<=40: form='专页候选'
            elif pd.isna(top['KD用值']): form='待补KD后判（量够专页，KD未查）'
            else: form=f"H2 段落（量够，但登录词 KD {top['KD用值']:g}>40，前十基本是官网）"
        else:
            if len(kdk)==0: form='专页候选（KD未查，需补KD）'
            elif best<=50: form='专页候选'
            else: form=f'H2 段落（量够，但簇内最低 KD {best:g}>50）'
    elif tot>=500: form='H2 段落'
    else: form='官方入口模块 / FAQ'
    title={'登录':'{e} 登录与账号指南 + 当前优惠','下载/安装':'{e} 下载与安装指南 + 当前优惠','取消/退款':'如何取消 {e} 订阅 / 退款 + 更便宜的方案与当前优惠'}[c]
    ent=P.set_index('页面ID').loc[pid,'产品实体'] if pid in set(P['页面ID']) else pid
    rows.append(dict(页面ID=pid,产品实体=ent,簇=c,词数=len(g),簇去重月均=tot,最大词=top['关键词'],最大词月均=top['us'],最大词KD=top['KD用值'],簇内最低KD=best,建议形式=form,专页标题建议=title.format(e=ent) if form.startswith(('专页','待补')) else '',前5词='；'.join(g['关键词'].head(5))))
EP=pd.DataFrame(rows).sort_values('簇去重月均',ascending=False)
# ---------- second-URL candidates (max 2 URLs per product) ----------
cand=[]
for _,r in EP[EP['建议形式'].str.startswith(('专页','待补'))].iterrows():
    cand.append(dict(rk=(0 if r['建议形式']=='专页候选' else 1 if r['建议形式'].startswith('专页候选') else 2),页面ID=r['页面ID'],产品实体=r['产品实体'],候选第2URL=r['专页标题建议'],类型='入口词专页（'+r['簇']+'）',依据=f"簇去重月均 {fmt(r['簇去重月均'])}；最大词 {r['最大词']}（{fmt(r['最大词月均'])} / {('KD '+fmt(r['最大词KD'])) if pd.notna(r['最大词KD']) else 'KD未查'}）",量=r['簇去重月均']))
st=SECT[(SECT['段落'].str.startswith('学生'))&(SECT['月均']>=1000)&SECT['KD'].notna()&(SECT['KD']<=50)]
for _,r in st.iterrows():
    cand.append(dict(rk=0,页面ID=r['页面ID'],产品实体=r['产品实体'],候选第2URL=f"{r['产品实体']} 学生 / 教育优惠",类型='学生专页',依据=f"{r['段落最大词']}（{fmt(r['月均'])} / KD {fmt(r['KD'])}）",量=r['月均']))
C2=pd.DataFrame(cand).sort_values(['页面ID','rk','量'],ascending=[True,True,False]).drop(columns='rk')
C2['取舍']=''
for pid,g in C2.groupby('页面ID'):
    C2.loc[g.index[0],'取舍']='首选（一个产品最多 2 个 URL）'
    C2.loc[g.index[1:],'取舍']='落选：改为主页 H2 段落'
C2['前提']='上线前先验证与主页前十网址的重合度；重合度高就不拆，只做段落'
# ---------- batches ----------
B1=[('HOME','前轮实测：前十有 DR 1、DR 5 的弱站'),('HUB-免费额度','给站点一个权益侧的定位信号'),('CH-Claude','前轮实测：前十 9 席全第三方，最弱 DR 9 / 14 个月'),('CH-OpenAI API','前轮实测：第 1 名全站仅 512 流量'),('P-Perplexity','盘面最干净'),('P-GitHub Copilot','官方占 3 席，可争位约 7 个'),('CH-Canva','比 canva coupons code（43 且 -24%）更合定位')]
Pi=P.set_index('页面ID')
placed={p:1 for p,_ in B1}
pool=P[~P['页面ID'].isin(placed)&P['KD档'].isin(['A','B','C'])&P['第一层通过']&(P['主打词']!='')].copy()
pool=pd.concat([pool,P[P['页面ID'].eq('HUB-产品地图')]])
pool['k']=pool['KD档'].map({'A':0,'B':1,'C':2}).fillna(-1)
pool.loc[pool['页面ID'].isin(['HUB-产品地图','HUB-学生','HUB-API平台']),'k']=-1
pool['score']=pool['主打词月均']/(pool['主打词KD']+10)
pool=pool.sort_values(['k','score'],ascending=[True,False])
queue=list(pool['页面ID']); seq=[]; b=2
while queue:
    cur=[]; fams=set()
    for pid in list(queue):
        r=Pi.loc[pid]; f=r['产品家族']; par=r['上级']
        if f in fams: continue
        if par in Pi.index and par not in placed and par not in cur and par!='首页': continue
        if pid=='CH-ChatGPT' and b<3: continue
        cur.append(pid); fams.add(f); queue.remove(pid)
        if len(cur)==10: break
    if not cur: break
    for pid in cur: placed[pid]=b
    seq.append(cur); b+=1
rows=[]
for i,(pid,why) in enumerate(B1,1):
    r=Pi.loc[pid]; rows.append(dict(批次='第1批',序号=i,页面ID=pid,层级=r['层级'],产品家族=r['产品家族'],主打词=r['主打词'],月均=r['主打词月均'],最新一月=r['主打词最新一月'],KD=r['主打词KD'],KD档=r['KD档'],依据=why))
n=len(B1)
for bi,cur in enumerate(seq,2):
    for pid in cur:
        n+=1; r=Pi.loc[pid]
        rows.append(dict(批次=f'第{bi}批',序号=n,页面ID=pid,层级=r['层级'],产品家族=r['产品家族'],主打词=r['主打词'],月均=r['主打词月均'],最新一月=r['主打词最新一月'],KD=r['主打词KD'],KD档=r['KD档'],依据=('导航页：优惠信息完整的入口' if pid=='HUB-产品地图' else ('类型频道：优惠信息完整的入口，提前' if pid in ('HUB-学生','HUB-API平台') else (('可选过渡词 '+r['可选过渡词']) if isinstance(r['可选过渡词'],str) and r['可选过渡词'] else '')))))
BT=pd.DataFrame(rows)
PEND=P[(P['KD档']=='D')&P['第一层通过']&(P['主打词']!='')].sort_values('主打词月均',ascending=False)
INFO=P[(~P['第一层通过'])|((P['主打词']=='')&P['层级'].eq('产品主页'))]
P['候选批次']=P['页面ID'].map(lambda p: f'第{placed[p]}批' if p in placed else ('导航（noindex）' if p=='HUB-新用户' else ('待补KD后定批次' if p in set(PEND['页面ID']) else '信息完整页（暂不进打词序列）')))
pd.to_pickle(dict(P=P,SECT=SECT,EP=EP,C2=C2,BT=BT,PEND=PEND,INFO=INFO,E=E),'s3.pkl')
print(BT.groupby('批次',sort=False).agg(n=('页面ID','size'),档=('KD档',lambda s:'/'.join(sorted(set(s)))),fams=('产品家族','nunique')).to_string())
print(BT.head(40)[['批次','页面ID','主打词','月均','KD']].to_string())
print('pending',len(PEND),'info',len(INFO)); print(P['候选批次'].value_counts().head(20))
print(EP[EP['建议形式']!='官方入口模块 / FAQ'].head(40)[['产品实体','簇','簇去重月均','最大词','最大词月均','最大词KD','建议形式']].to_string())
print(C2.to_string())
