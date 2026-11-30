import pandas as pd, numpy as np, re, os, json, warnings, shutil; warnings.filterwarnings('ignore')
D='/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/'; TAG='2026-11-30-PST'
names=['report.md','workbook.xlsx','pages.csv','page-sections.csv','batches-candidate.csv','pending-kd.csv','info-pages.csv','entry-word-plan.csv','second-url-candidates.csv','coverage.csv','new-products.csv','kd48-status.csv','word-assignment.csv','structure-mermaid.md']
OUT={n:D+f'channel-split-v7-{n.rsplit(".",1)[0]}-{TAG}.{n.rsplit(".",1)[1]}' for n in names}
for p in OUT.values(): assert not os.path.exists(p),p
S1=pd.read_pickle('s1.pkl'); w=S1['w']; S=pd.read_pickle('s3.pkl'); P,SECT,EP,C2,BT,PEND,INFO=[S[k] for k in ['P','SECT','EP','C2','BT','PEND','INFO']]
NPK=pd.read_pickle('newprod.pkl')
fmt=lambda v: '' if v is None or (isinstance(v,float) and np.isnan(v)) or v=='' else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
kdt=lambda v: 'KD未查' if v is None or (isinstance(v,float) and np.isnan(v)) else fmt(v)
sh=lambda p: re.sub(r'^(CH|P|HUB)-','',p)
# ---- coverage ----
TYPEHOME={'价格与套餐':'产品地图价格列','免费档 / 免费额度 / 免费 API':'HUB-免费额度','免费试用':'首页（Free Trials 清单）','学生 / 教育优惠':'HUB-学生','优惠码 / 折扣':'首页 H2 优惠码模块','新用户 / 首月价':'HUB-新用户（noindex）'}
cov=[]
prodP=P[P['层级'].isin(['产品主页','频道（= 核心产品主页）'])]
for _,r in prodP.iterrows():
    secs=SECT[SECT['页面ID']==r['页面ID']]['段落'].tolist()
    api=r['上级']=='HUB-API平台' or 'API' in str(r['产品实体'])
    cov.append(dict(产品实体=r['产品实体'],产品家族=r['产品家族'],产品主页=r['页面ID'],上级=r['上级'],表里有词的优惠类型='；'.join(secs) or '（无）',
        类型频道入口='；'.join(sorted(set(TYPEHOME[s] for s in secs)|({'HUB-API平台'} if api else set()))) or '产品地图卡片',产品地图卡片='有',
        页面优惠模板='价格 / 免费档 / 试用 / 学生 / API 额度 / 优惠码 六格全列，官方没有的写「无」',候选批次=r['候选批次']))
COV=pd.DataFrame(cov)
ents=set(w.loc[w['v7页面'].astype(str).str.startswith(('CH-','P-')),'产品实体'])|{n for n,*_ in NPK['NP']}
covered=set(COV['产品实体'])|{'OpenAI（其他）'}
assert ents<=covered, ents-covered
# ---- word assignment ----
WA=w[['关键词','产品实体','产品家族','意图大类','优惠类型','待定标记','us','最新一月','KD用值','疑似归组量','意图备注','v7处理','v7页面']].rename(columns={'us':'月均（美区）','v7页面':'v7归属页'})
assert WA.index.is_unique
pageset=set(P['页面ID'])
bad=WA[~WA['v7归属页'].isin(pageset)&~WA['v7归属页'].astype(str).str.startswith(('剔除','暂存'))]
assert len(bad)==0, bad['v7归属页'].value_counts().head()
# ---- new products ----
NP=[]
for name,rx,ex,cat,deals,flag in NPK['NP']:
    r=P[P['页面ID']=='P-'+name].iloc[0]
    NP.append(dict(产品=name,类别=cat,优惠情况=deals,存疑=flag or '',表里词数=int(r['词数']) if pd.notna(r['词数']) else 0,优惠词数=int(r['优惠词数']) if pd.notna(r['优惠词数']) else 0,
        去重月均合计=r['去重月均合计'],主打词=r['主打词'] or '（表里没有带量的「品牌+价格/免费」词，待拓词）',主打词月均=r['主打词月均'],主打词KD=r['主打词KD'],候选批次=r['候选批次']))
for k,v in NPK['EXIST'].items():
    NP.append(dict(产品=k,类别='已在产品地图' if k!='jimeng' else '即梦 = Dreamina 国内版',优惠情况='',存疑='',表里词数=None,优惠词数=None,去重月均合计=None,主打词='',候选批次='',
        **{'处理':('v6 并成卡片，v7 恢复为产品主页（优惠信息完整规则）' if k!='jimeng' else f"并入 P-Dreamina（{len(NPK['J'])} 个词）")}))
NP.append(dict(产品='chub',类别='角色聊天（含成人内容）',处理='剔除（灰色/成人）')); NP.append(dict(产品='janitor',类别='角色聊天（含成人内容）',处理='剔除（灰色/成人）'))
NPD=pd.DataFrame(NP)
# ---- kd48 ----
k48=json.load(open(D+'kd48-20261130/words48.json'))['words']
K=w[w['关键词'].isin(k48)][['关键词','产品实体','us','v7页面']].drop_duplicates('关键词')
K['是否当前主打词']=K['关键词'].isin(set(P['主打词']))
K['状态']='已批准，未查到：哥飞接口今日已达每日上限（今日已扣 10,000 / 上限 10,000），本次未扣费；北京时间 08:00（PST 16:00）重置后用同一脚本重跑'
K['KD']=np.nan; K['本次扣费']=0
K=K.rename(columns={'us':'月均（美区）','v7页面':'所在页'})
pend48=PEND[PEND['页面ID'].isin(set(K['所在页']))]
# ---- mermaid ----
ch=P[P['层级'].str.startswith('频道')]
def kids(pid): return P[P['上级']==pid]
M=['```mermaid','flowchart LR','  HOME["首页 · ai free trial<br/>月均 880（最新一月 1,300）/ KD 15.3<br/>H2：优惠码模块"]']
for pid,nm in [('HUB-免费额度','免费额度'),('HUB-学生','学生优惠'),('HUB-API平台','API 平台优惠')]:
    r=P[P['页面ID']==pid].iloc[0]; M.append(f'  HOME --> {pid.replace("-","_")}["类型频道：{nm}<br/>{r["主打词"]} {fmt(r["主打词月均"])} / KD {kdt(r["主打词KD"])}"]')
M+=['  HOME -.-> HUB_新用户["新用户（noindex）"]','  HOME --> HUB_产品地图["产品地图<br/>每个产品一张优惠卡片"]']
for _,r in ch.iterrows():
    nid='C_'+re.sub(r'\W','',r['产品家族']); k=kids(r['页面ID'])
    M.append(f'  HOME --> {nid}["频道 {r["产品家族"]}<br/>{r["主打词"]} {fmt(r["主打词月均"])} / KD {kdt(r["主打词KD"])}<br/>子产品主页 {len(k)} 个"]')
pm=P[P['上级']=='HUB-产品地图']; ap=P[P['上级']=='HUB-API平台']
def st(df): return f"已排批次 {df['候选批次'].str.startswith('第').sum()} · 待补KD {(df['候选批次']=='待补KD后定批次').sum()} · 信息页 {df['候选批次'].str.startswith('信息').sum()}"
M.append(f'  HUB_产品地图 --> PM["产品主页 {len(pm)} 个<br/>{st(pm)}"]')
M.append(f'  HUB_API平台 --> AP["API 平台产品主页 {len(ap)} 个<br/>{st(ap)}"]')
M.append('  PM -.-> E2["第 2 个 URL 候选（入口词 / 学生）<br/>需先验证前十重合度"]')
M.append('```'); MER='\n'.join(M)
open(OUT['structure-mermaid.md'],'w').write('# channel-split v7 结构图（简化）\n\n实线 = 独立 URL；虚线 = noindex 或候选。\n\n'+MER+'\n')
# ---- tables to csv ----
Pout=P.drop(columns=[c for c in ['k','score'] if c in P.columns])
Pout.to_csv(OUT['pages.csv'],index=False,encoding='utf-8-sig'); SECT.to_csv(OUT['page-sections.csv'],index=False,encoding='utf-8-sig')
BT.to_csv(OUT['batches-candidate.csv'],index=False,encoding='utf-8-sig'); PEND.to_csv(OUT['pending-kd.csv'],index=False,encoding='utf-8-sig'); INFO.to_csv(OUT['info-pages.csv'],index=False,encoding='utf-8-sig')
EP.to_csv(OUT['entry-word-plan.csv'],index=False,encoding='utf-8-sig'); C2.to_csv(OUT['second-url-candidates.csv'],index=False,encoding='utf-8-sig'); COV.to_csv(OUT['coverage.csv'],index=False,encoding='utf-8-sig')
NPD.to_csv(OUT['new-products.csv'],index=False,encoding='utf-8-sig'); K.to_csv(OUT['kd48-status.csv'],index=False,encoding='utf-8-sig'); WA.to_csv(OUT['word-assignment.csv'],encoding='utf-8-sig',index_label='行号')
pd.to_pickle(dict(P=P,BT=BT,PEND=PEND,INFO=INFO,EP=EP,C2=C2,COV=COV,NPD=NPD,K=K,MER=MER,OUT=OUT,pend48=pend48,WA=WA,SECT=SECT),'r7.pkl')
print('ok',len(P),len(BT),len(PEND),len(INFO),len(COV),len(pend48))
