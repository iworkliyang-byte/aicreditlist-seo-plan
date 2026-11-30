import pandas as pd, numpy as np, re, os, warnings; warnings.filterwarnings('ignore')
D='/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/'
S=pd.read_pickle('stage1.pkl'); w=S['w']; owner=S['owner']; pages=[p for p in S['pages'] if not p.get('removed')]; res=S['res']; a=S['a'].set_index('页面ID'); hubs=S['hubs']
pg={p['pid']:p for p in pages}
def fmt(v): return '' if v is None or (isinstance(v,float) and np.isnan(v)) else (f'{int(v):,}' if float(v).is_integer() else f'{v:g}')
def kdt(v): return 'KD未查' if v is None or pd.isna(v) else fmt(v)
def band(k):
    if k is None or pd.isna(k): return 'D'
    return 'A' if k<=30 else ('B' if k<=50 else 'C')
BN={'A':'A 低 KD（≤30）','B':'B 中 KD（30–50）','C':'C 高 KD（>50）','D':'待补KD后定批次'}
# ---- manual head overrides (homonym / quality) ----
OVR={'PP-Requesty':('requesty ai','裸词 requesty 90,500 无前十证据、与 requesty ai（170）差 500 倍，疑似 request 拼写变体，改用 requesty ai'),
     'PP-Factory Droid':('factory droid','factory ai 太泛（无前十证据，可能指工厂 AI），改用 factory droid'),
     'PP-Vidu':('vidu ai','vidu a i 是同量分组里的拼写变体（KD 25），改用正写 vidu ai（同组同量 18,100，KD 48.6），不靠错拼词压 KD'),
     'PP-FLUX':('black forest labs','flux ai 前十第 1 是 flux.ai（PCB 设计 AI，同名），不是 BFL 的 FLUX；改用 black forest labs'),
     'PP-Mistral':('mistral ai','mistral ia 是西/法语拼法，同量级下改用 mistral ai')}
for pid,(kw,why) in OVR.items():
    r=res[pid]; e=r['e']; m=e[e['关键词']==kw]
    if not len(m):
        z=w.loc[pg[pid]['idx']]; z=z[z['关键词']==kw]
        if len(z): m=z.assign(rel=1.0,relwhy='',adj=np.nan,usadj=z['us'])
    if len(m):
        row=m.iloc[0]; fl=r['floor']
        r.update(row=row,status=f'人工改主打词：{why}',src=('deal' if row['意图大类']=='优惠/价格' else 'brand'),passed=bool(row['us']>=fl))
    else: print('OVR missing',pid,kw)
# ---- pages table ----
WRK=lambda s: (-1 if str(s).startswith('上线周') else 0 if str(s).startswith('第一波（第1') else 1 if str(s).startswith('第一波') else 2 if str(s).startswith(('第二波（第一波','第2个月','第一波后','第6')) else 3 if str(s).startswith('第二波') else 4 if str(s).startswith('第3波·第一批') else 5)
def parent_url(p):
    if p['level'].startswith('栏目'): return p['parent']
    if p['parent'].startswith('类型频道：AI API'): return 'HUB-API平台'
    if p['parent']=='产品地图': return 'HUB-产品地图'
    return '首页'
def alt_word(p,cap,minus,exclude):
    e=res[p['pid']]['e']
    s=e[(e['意图大类']=='优惠/价格')&e['KD用值'].notna()&(e['KD用值']<=cap)&(e['us']>=minus)&(e['rel']>=0.8)&(e['关键词']!=exclude)]
    if p['pid'].startswith(('CH-','COL-Claude')): s=s[~s['关键词'].str.contains('cowork|sonnet|opus|haiku')]
    if p['level'].startswith('频道'): s=s[s['broad']]
    if not len(s): return None
    return s.sort_values('adj',ascending=False).iloc[0]
rows=[]
for p in pages:
    pid=p['pid']; r=res[pid]; A=a.loc[pid]
    url = not ('页内模块' in p['level'])
    head=r['row'] if r else None
    d=dict(页面ID=pid,v4层级=p['level'],页面=p['name'],上级=p['parent'],上级URL页=parent_url(p),门槛=r['floor'] if r else None,
           v5主打词=A['主打词'] if isinstance(A['主打词'],str) else '',v5主打词美区=A['主打词美区月搜'],v5主打词KD=A['主打词KD'],
           v6主打词=head['关键词'] if head is not None else '',v6主打词美区=head['us'] if head is not None else None,v6主打词KD=head['KD用值'] if head is not None else None,
           主打词类型=('优惠词' if head is not None and head['意图大类']=='优惠/价格' else ('品牌词' if head is not None else '')),相关性系数=head['rel'] if head is not None else None,相关性扣分=head['relwhy'] if head is not None else '',
           选词规则=r['status'] if r else '无可用词',过门槛=bool(r and r['passed']),页面去重美区=w.loc[p['idx'],'us_dedup'].sum(),词数=len(p['idx']),v4波次=A['波次'],wr=WRK(A['波次']))
    if not url: d['v6层级']='栏目（频道页内模块，不单独发 URL）'; d['v6处理']='沿用 v4：页内模块'
    elif d['过门槛']: d['v6层级']=p['level'].replace('，低优先：去重美区<1,000',''); d['v6处理']='保留独立 URL'
    else:
        if p['level'].startswith('栏目'): d['v6层级']='栏目（频道页内模块，不单独发 URL）'; d['v6处理']=f"v6 合并：最佳主打词 {d['v6主打词']}（{fmt(d['v6主打词美区'])}）<{r['floor']}，降为频道页模块"
        else: d['v6层级']='产品卡片（并入上级页，不单独发 URL）'; d['v6处理']=f"v6 合并：最佳主打词 {d['v6主打词'] or '无'}（{fmt(d['v6主打词美区'])}）<{r['floor'] if r else 150}，并入 {d['上级URL页']} 作产品卡片/覆盖"
    rows.append(d)
T=pd.DataFrame(rows)
# hubs
H=[]
for h in hubs:
    d=dict(页面ID=h['pid'],v4层级=h['level'],页面=h['name'],上级='首页' if h['pid']!='HOME' else '',上级URL页='首页' if h['pid']!='HOME' else '',v5主打词=h['lead_kw'],v5主打词美区=h['us'],v5主打词KD=h['kd'],
           v6主打词=h['lead_kw'],v6主打词美区=h['us'],v6主打词KD=h['kd'],主打词类型='类别词',相关性系数=1.0,相关性扣分='',v4波次=h['wave'],wr=WRK(h['wave']),词数=int((owner==h['pid']).sum()),页面去重美区=w.loc[owner==h['pid'],'us_dedup'].sum())
    if h['pid']=='HOME': d.update(门槛='单独考虑（不设）',选词规则='首页必有；沿用哥飞实测 ai free trial（880，最新一月 1,300，KD 15.3）',过门槛=True,v6层级='首页',v6处理='保留')
    elif h['pid'] in ('HUB-新用户','HUB-产品地图'): d.update(门槛='不打词',选词规则='导航页',过门槛=True,v6层级=h['level'],v6处理='保留（导航，不打词）')
    else:
        lt=h['latest'] or h['us']; ok=lt>=200
        d.update(门槛=200,选词规则=f"类型频道按栏目门槛 200 判，用最近一月量 {fmt(lt)}",过门槛=ok,v6层级=(h['level'] if ok else '首页模块（不单独发 URL）'),
                 v6处理=('保留' if ok else f"v6 合并：主打词 {h['lead_kw']}（{fmt(h['us'])}，最新一月 {fmt(h['latest'])}，KD未查）<200，降为首页「优惠码」模块"))
    H.append(d)
T=pd.concat([pd.DataFrame(H),T],ignore_index=True)
# ---- word ownership: URL owner ----
url_owner=owner.copy()
pidrow=T.set_index('页面ID')
for pid,d in pidrow.iterrows():
    m=owner==pid
    if not m.any(): continue
    if d['v6层级'].startswith('栏目（频道页内模块'): url_owner[m]=d['上级URL页']
    elif d['v6层级'].startswith('产品卡片'): url_owner[m]=d['上级URL页']
    elif d['v6层级'].startswith('首页模块'): url_owner[m]='HOME'
url_owner=url_owner.replace({'首页':'HOME'})
# ---- interim heads & bands for URL pages ----
L=T[T['v6层级'].map(lambda s: not s.startswith(('栏目（频道页内模块','产品卡片','首页模块')))&(T['v6主打词']!='')].copy()
ehs=[]
for i,d in L.iterrows():
    eh,eus,ekd,note,alt30=d['v6主打词'],d['v6主打词美区'],d['v6主打词KD'],'',''
    p=pg.get(d['页面ID']); fl=d['门槛'] if isinstance(d['门槛'],(int,float)) else 0
    if p is not None and band(ekd)=='C':
        x=alt_word(p,50,fl,eh)
        if x is not None: note=f"主打词 {eh}（{fmt(eus)} / KD {fmt(ekd)}）KD>50，先用过渡主打词，有权重后换回"; eh,eus,ekd=x['关键词'],x['us'],x['KD用值']
        else: note='页内没有 KD≤50 且过门槛的优惠词可作过渡，放高 KD 批'
    if p is not None and band(ekd)=='B':
        x=alt_word(p,30,max(500,fl),eh)
        if x is not None:
            note=f"主打词 {eh}（{fmt(eus)} / KD {fmt(ekd)}）在 30–50 档；页内有 KD≤30、月搜≥500 的优惠词，先作过渡主打词，之后换回"; eh,eus,ekd=x['关键词'],x['us'],x['KD用值']
        else:
            y=alt_word(p,30,fl,eh)
            if y is not None: alt30=f"{y['关键词']}（{fmt(y['us'])} / KD {fmt(y['KD用值'])}）"
    ehs.append((eh,eus,ekd,note,alt30,band(ekd)))
L['上线主打词'],L['上线主打词美区'],L['上线主打词KD'],L['说明'],L['可选KD30内过渡词'],L['KD档']=zip(*ehs)
L['score']=[(u/(k+10)) if pd.notna(k) and pd.notna(u) else -1 for u,k in zip(L['上线主打词美区'],L['上线主打词KD'])]
NAV=T[T['页面ID'].isin(['HUB-新用户','HUB-产品地图'])]
def sequence(first_forced):
    pool=L[L['KD档']!='D'].copy()
    order={'A':0,'B':1,'C':2}
    pool['k']=pool['KD档'].map(order).astype(float); pool.loc[pool['页面ID']=='HOME','k']=-9
    for j,pid in enumerate(first_forced): pool.loc[pool['页面ID']==pid,'k']=-8+j*0.01
    pool=pool.sort_values(['k','wr','score'],ascending=[True,True,False])
    queue=list(pool.to_dict('records')); seq=[]
    while queue:
        for x in queue:
            par=x['上级URL页']
            if any(q['页面ID']==par for q in queue): continue
            seq.append(x); queue=[q for q in queue if q is not x]; break
        else: seq+=queue; break
    out=pd.DataFrame(seq); out.insert(0,'发布序号',range(1,len(out)+1)); out.insert(1,'批次',[f'第{(i)//10+1}批' for i in range(len(out))])
    out['KD档']=out['KD档'].map(BN)
    for pid in first_forced:
        m=out['页面ID']==pid
        out.loc[m,'说明']=out.loc[m,'说明'].map(lambda s:(s+'；' if s else '')+'例外：按建议提前到第1批（非 KD 顺序）')
    return out
COLS=['发布序号','批次','KD档','页面ID','v6层级','页面','上级URL页','上线主打词','上线主打词美区','上线主打词KD','v6主打词','v6主打词美区','v6主打词KD','主打词类型','可选KD30内过渡词','页面去重美区','v4波次','说明']
SA=sequence([])[COLS]; SB=sequence(['CH-Canva','CH-ChatGPT'])[COLS]
PEND=L[L['KD档']=='D'].sort_values('上线主打词美区',ascending=False)
MERGED=T[T['v6处理'].str.startswith('v6 合并')]
pd.to_pickle(dict(T=T,L=L,SA=SA,SB=SB,PEND=PEND,MERGED=MERGED,url_owner=url_owner,owner=owner,w=w,HOMO_OUT=S['HOMO_OUT'],NAV=NAV),'stage2.pkl')
print('URL pages',len(L)+len(NAV),'batched',len(SA),'pending',len(PEND),'merged',len(MERGED))
print(MERGED['v4层级'].value_counts())
print(SA.groupby('批次',sort=False).agg(n=('页面','size'),kd=('KD档',lambda s:'/'.join(sorted(set(x[0] for x in s)))),us=('上线主打词美区','sum'),kdmax=('上线主打词KD','max')).to_string())
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',40)
print(SA[['发布序号','批次','页面ID','上线主打词','上线主打词美区','上线主打词KD','v6主打词','v6主打词KD']].to_string())
