import pandas as pd, numpy as np, os, re, warnings; warnings.filterwarnings('ignore')
D='/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/'; TAG='2026-11-30-PST'
OUT={k:D+f'channel-split-v6-{k}-{TAG}.{ext}' for k,ext in [('report','md'),('workbook','xlsx'),('pages','csv'),('batches-strict-kd','csv'),('batches-canva-chatgpt-first','csv'),('merged-pages','csv'),('pending-kd','csv'),('head-changes','csv'),('word-assignment','csv'),('homonym-removed','csv'),('structure-mermaid','md')]}
for p in OUT.values(): assert not os.path.exists(p), p
S=pd.read_pickle('stage2.pkl'); T,L,SA,SB,PEND,MERGED,w,uo,ow,HO=[S[k] for k in ['T','L','SA','SB','PEND','MERGED','w','url_owner','owner','HOMO_OUT']]
v5=pd.read_pickle(D+'channel-split-v5-build-2026-11-30/launch.pkl')['df']
def fmt(v): return '' if v is None or (isinstance(v,float) and np.isnan(v)) or v=='' else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
def kdt(v): return 'KD未查' if v is None or v=='' or pd.isna(v) else fmt(v)
T=T.drop(columns=['wr'])
# head changes (URL pages and modules)
v5l=v5.set_index('页面ID')
def v5launch(pid):
    if pid in v5l.index:
        r=v5l.loc[pid]; r=r.iloc[0] if isinstance(r,pd.DataFrame) else r
        return r['上线主打词'] if isinstance(r['上线主打词'],str) else '', r['批次']
    return '',''
T['v5上线主打词'],T['v5批次']=zip(*[v5launch(p) for p in T['页面ID']])
Ls=L.set_index('页面ID')
T['v6上线主打词']=[Ls.loc[p,'上线主打词'] if p in Ls.index else '' for p in T['页面ID']]
ba=SA.set_index('页面ID')['批次']; bb=SB.set_index('页面ID')['批次']
T['v6批次_严格KD']=[ba.get(p, '待补KD后定批次' if p in set(PEND['页面ID']) else ('导航页' if p in ('HUB-新用户','HUB-产品地图') else '随上级页/不单独发URL')) for p in T['页面ID']]
T['v6批次_Canva+ChatGPT提前']=[bb.get(p, x) for p,x in zip(T['页面ID'],T['v6批次_严格KD'])]
HC=T[(T['v5主打词'].fillna('')!=T['v6主打词'].fillna(''))].copy()
HC['变化原因']=HC['选词规则']
HC.loc[HC['页面ID'].isin(['PP-Aider','PP-Modal','PP-Novita AI','PP-文心快码 Comate','PP-Eden AI']),'变化原因']=HC['变化原因'].map(lambda s:'v5 需复核的同名主打词，v6 剔同名词后重选；'+s)
# word assignment
wa=w[['关键词','中文翻译','产品实体','产品家族','意图大类','优惠类型','us','gl','KD用值','计入合计','us_dedup','v6处理']].copy()
wa['v4/v5归属页']=S['w'].index.map(lambda i: '')
pv4=pd.read_pickle(D+'channel-split-v4-build-2026-11-30/plan.pkl')['owner']
wa['v4/v5归属页']=pv4.reindex(wa.index)
wa['v6模块/页面']=ow; wa['v6归属URL页']=uo
wa['v6变化']=np.where(wa['v4/v5归属页']!=wa['v6归属URL页'], np.where(wa['v6处理']!='',wa['v6处理'],'随页面合并改挂上级 URL'), '')
assert wa.index.is_unique and wa['v6归属URL页'].notna().all()
# ---- mermaid ----
ch=T[T['v6层级']=='频道（产品家族）']
def secn(pid):
    t=T[T['上级']==pid]; return (t['v6层级']=='栏目').sum(), t['v6层级'].str.startswith('栏目（频道页内模块').sum()
pp=T[T['v6层级']=='内页（产品主页）']; api=pp[pp['上级URL页']=='HUB-API平台']; pm=pp[pp['上级URL页']=='HUB-产品地图']
def kdn(df): 
    k=df['页面ID'].isin(PEND['页面ID']); return (~k).sum(), k.sum()
M=['```mermaid','flowchart LR',
 f'  HOME["首页 · ai free trial<br/>880 / KD 15.3<br/>+ 优惠码模块（原 HUB-优惠码并入）"]']
for pid,nm in [('HUB-免费额度','免费额度'),('HUB-学生','学生优惠'),('HUB-API平台','API 平台优惠')]:
    r=T[T['页面ID']==pid].iloc[0]; M.append(f'  HOME --> {pid.replace("-","_")}["类型频道：{nm}<br/>{r["v6主打词"]} {fmt(r["v6主打词美区"])} / KD {kdt(r["v6主打词KD"])}"]')
M.append('  HOME -.-> HUB_新用户["新用户（noindex 导航）"]')
M.append(f'  HOME --> HUB_产品地图["产品地图（导航，不打词）"]')
M.append('  HOME --> CH["19 个产品频道"]')
for _,r in ch.sort_values('v6主打词美区',ascending=False).iterrows():
    a,b=secn(r['页面ID']); nid='C_'+re.sub(r'\W','',r['页面'])
    M.append(f'  CH --> {nid}["{r["页面"]}<br/>{r["v6主打词"]} {fmt(r["v6主打词美区"])} / KD {kdt(r["v6主打词KD"])}<br/>栏目 URL {a} · 模块 {b}"]')
k1,k2=kdn(pm); M.append(f'  HUB_产品地图 --> PM["产品主页 {len(pm)} 个<br/>KD 已知 {k1} · 待补KD {k2}"]')
M.append(f'  HUB_产品地图 -.-> PMC["产品卡片（低于 150 并入）{(MERGED["上级URL页"]=="HUB-产品地图").sum()} 个"]')
k1,k2=kdn(api); M.append(f'  HUB_API平台 --> AP["API 平台产品页 {len(api)} 个<br/>KD 已知 {k1} · 待补KD {k2}"]')
M.append(f'  HUB_API平台 -.-> APC["产品卡片（低于 150 并入）{(MERGED["上级URL页"]=="HUB-API平台").sum()} 个"]')
M.append('```')
MER='\n'.join(M)
open(OUT['structure-mermaid'],'w').write('# channel-split v6 结构图（简化）\n\n实线 = 独立 URL；虚线 = 导航或并入卡片。\n\n'+MER+'\n')
# ---- csvs ----
T.to_csv(OUT['pages'],index=False,encoding='utf-8-sig'); SA.to_csv(OUT['batches-strict-kd'],index=False,encoding='utf-8-sig'); SB.to_csv(OUT['batches-canva-chatgpt-first'],index=False,encoding='utf-8-sig')
MERGED.to_csv(OUT['merged-pages'],index=False,encoding='utf-8-sig')
PENDo=PEND[['页面ID','v6层级','页面','上级URL页','上线主打词','上线主打词美区','主打词类型','门槛','页面去重美区','选词规则']].assign(过门槛='是')
PENDo.to_csv(OUT['pending-kd'],index=False,encoding='utf-8-sig')
HCc=HC[['页面ID','v6层级','页面','v5主打词','v5主打词美区','v5主打词KD','v6主打词','v6主打词美区','v6主打词KD','主打词类型','变化原因','v6处理']]
HCc.to_csv(OUT['head-changes'],index=False,encoding='utf-8-sig')
wa.to_csv(OUT['word-assignment'],encoding='utf-8-sig',index_label='行号'); HO.to_csv(OUT['homonym-removed'],index=False,encoding='utf-8-sig')
pd.to_pickle(dict(T=T,HC=HCc,PENDo=PENDo,MER=MER,OUT=OUT,wa=wa),'report6.pkl')
print({k:os.path.basename(v) for k,v in OUT.items()})
print(len(HCc), (HCc['v6层级'].str.startswith(('频道','栏目（','栏目','内页','首页'))).sum())
