import pandas as pd, numpy as np, re, copy, warnings; warnings.filterwarnings('ignore')
D='/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/'; V4=D+'channel-split-v4-build-2026-11-30/'
P=pd.read_pickle(V4+'plan.pkl'); a=pd.read_pickle(V4+'allpages.pkl')
import sys; sys.path.insert(0,V4); import prodmap as PM
AMBB={x.lower() for x in PM.AMBIG2}|{'pika','replicate','cline','coze','trae','udio','dify','d-id','pi','mistral','flux','jasper','fireflies','runway','pixelcut','workbuddy','doubao','lovart','vidu','minimax','kimi','qodo','rytr','fliki','notta','merlin','mem','monica','sider','lindy','reve','warp','zed','amp','continue','genmo'}
w=P['w'].copy(); owner=P['owner'].copy(); pages=copy.deepcopy(P['pages']); pg={p['pid']:p for p in pages}
w['v6处理']=''
# ---------- 1) homonym re-scan fixes (v6) ----------
HOMO={
 'Aider':r'first aider|hang free aider',
 'Modal':r'multi-?modal|modal ai drone',
 'Novita AI':None,  # whitelist below
 '文心快码 Comate':r'meaning|in english|spanish|scrabble',
 'Eden AI':r'eden ai chat|eden ai app|eden ai login|eden ai home|is eden ai safe|my eden ai|exiles of eden|eden ai world|edenai world|ash(es)? (to|of) eden|garden of eden|metal eden|dan koe|girlfriend|eva ai',
 'VEED':r'veed (plant|leaf)',
 'Fish Audio':r'big fish audio',
 'Sora':r'yosuga|kasugano|kingdom hearts|sora (no|ni|ga|wa)\b|sora sora|sora takenouchi|sora ninja',
 'Cursor':r'mouse|arrow|sweezy|custom cursor|cursor do |download a cursor|cursor for download|cursor to download|cute cursor',
 'Codex':r'gigas|pharmaceutical|seraphinianus|alimentarius|sinaiticus|leicester|warhammer|astartes|40k|codex of|codex de ',
 'Cline':r'sibcy|emma cline|patsy cline|cline (realtor|realty|author|writer)',
 'Kimi':r'kimi (na wa|ni todoke|no |wa |ga |uso)|shigatsu|hana[- ]?kimi|raikkonen|räikkönen|antonelli',
 'Cartesia':r'yugioh|yu-gi-oh|blazing cartesia|virtuous|cartesia capital',
 'Kling':r'kling-on|klingon',
 'Veo':r'veo (games|camera|cam|sports|soccer|go)\b',
 'Gemini / Google AI 订阅':r'signs gemini|gemini (sign|zodiac|horoscope|man|woman|men|women|traits|season|dates?|birthday|constellation|twins|compatib|crypto|exchange)',
 'Midjourney':r'midjourney medical',
 'RunPod':r'zwift',
 'Mistral':r'marcela mistral|karely|les mistral|mistral (wind|restaurant|grill|boat)',
 'Udio':r'udio mark',
 'Dify':r'battery',
 'WellSaid':r'wellsaid meaning',
 'Pi':r'raspberry',
 'Nebius AI Studio':r'nebius company|nebius competitors',
}
homo=pd.Series(False,index=w.index)
for ent,rx in HOMO.items():
    m=w['产品实体']==ent
    if ent=='Novita AI':
        bad=m & (w['关键词'].str.contains('air purifier') | ~w['关键词'].str.contains(r'novita ?ai|novita\.ai|novita (api|gpu|llm|models?|pricing|price|credits?|promo|coupon|discount|serverless|sandbox|inference)',regex=True))
    else:
        bad=m & w['关键词'].str.contains(rx,regex=True)
    homo|=bad
w.loc[homo,'v6处理']='剔除：v6 同名复核（非该 AI 产品）'
HOMO_OUT=w[homo][['关键词','产品实体','产品家族','意图大类','us','KD用值']].assign(原归属页=owner[homo]).sort_values(['产品实体','us'],ascending=[True,False])
owner.loc[homo]='剔除：v6 同名复核'
# ---------- 2) legacy Claude entities ----------
oc=w['产品实体']=='Claude免费版与用量限额'
w.loc[oc,['产品实体','产品家族']]=['OpusClip','OpusClip']; w.loc[oc,'v6处理']='v6 改挂：旧实体「Claude免费版与用量限额」实为 OpusClip 词'
owner.loc[oc]='PP-OpusClip'
cs=w['产品实体']=='Claude消费订阅'
CAPI='COL-Claude API（价格/套餐/免费档/免费额度/免费API/品牌/导航）'
w.loc[cs,['产品实体','产品家族']]=['Claude API','Claude']; w.loc[cs,'v6处理']='v6 并入 Claude 频道：旧实体「Claude消费订阅」（sonnet 模型价，归 Claude API）'
owner.loc[cs]=CAPI
for pid in ['PP-Claude免费版与用量限额','PP-Claude消费订阅']: pg[pid]['removed']='v6 删除：旧实体并入（见 v6处理 列）'
# rebuild idx from owner
for p in pages: p['idx']=list(owner.index[owner==p['pid']])
# ---------- 3) relevance + repick ----------
DEALV=set('price prices pricing cost costs plan plans subscription subscriptions free trial trials student students education edu discount discounts code codes coupon coupons promo deal deals how much is does per month monthly year yearly annual pro plus premium team teams business enterprise api credits credit tokens token limit limits tier tiers paid offer offers cheap cheapest worth it for the a of to in and vs cancel refund'.split())
GEO=re.compile(r'\b(india|indian|uk|canada|australia|pakistan|philippines|nigeria|europe|eu|inr|rupees?|pkr|naira|euros?|pounds?|aud|cad|singapore|malaysia|indonesia|bangladesh|egypt|kenya|south africa|uae|dubai|brazil|mexico|japan|korea|china)\b')
NONEN=re.compile(r'\b(gratis|gratuit|gratuito|kostenlos|precio|preço|prix|preis|descuento|cupom|cupon|rabatt|ia)\b')
VER=re.compile(r'\b(sonnet|opus|haiku|flash|turbo|mini|nano|lite|o\d|v\d+(\.\d+)?|\d+(\.\d+)?)\b')
def brandtoks(p):
    e=w.loc[p['idx'],'匹配品牌文本'].dropna().astype(str)
    s=set()
    for t in e.head(200): s|=set(re.findall(r'[a-z0-9\.]+',t.lower()))
    s|=set(re.findall(r'[a-z0-9\.]+',p['name'].lower()))
    return s
def relevance(r,bt,ptype):
    s=r['关键词'].lower(); rel=1.0; why=[]
    if r['多品牌']=='是': rel*=0.5; why.append('多品牌')
    if VER.search(' '.join(t for t in s.split() if t not in bt and t!='365')): rel*=0.7; why.append('具体型号/版本')
    if re.search(r'\b(youtube|facebook|instagram|tiktok|twitter|discord|roblox|minecraft|fortnite)\b',s) and r['意图大类']!='优惠/价格': rel*=0.5; why.append('他站/游戏词')
    if GEO.search(s): rel*=0.6; why.append('非美区地名/币种')
    if NONEN.search(s): rel*=0.5; why.append('非英语词（美区英文站不作主打）')
    extra=[t for t in s.split() if t not in DEALV and t not in bt]
    if len(extra)>2: rel*=0.8; why.append('长尾修饰多')
    if r['意图大类']!='优惠/价格' and s.strip() in AMBB: rel*=0.6; why.append('裸品牌词同名风险')
    if re.search(r' a i\b',s): rel*=0.9; why.append('拼写变体')
    if re.search(r'\bvs$|^vs\b',s) or s.split()[-1] in ('vs','or','and'): rel*=0.3; why.append('残句')
    if ptype and r['优惠类型']!=ptype and r['意图大类']=='优惠/价格': rel*=0.8; why.append('与栏目类型不同')
    return rel,'、'.join(why)
FLOOR={'channel':1000,'section':200,'product':150}
def lvlkey(p):
    if p['level'].startswith('频道'): return 'channel'
    if p['level'].startswith('栏目'): return 'section'
    return 'product'
def pick6(p):
    lk=lvlkey(p); fl=FLOOR[lk]
    e=w.loc[p['idx']]; e=e[e['计入合计']&e['us'].notna()&(e['意图备注']=='')]
    if lk=='channel': e=e[e['broad']]
    if not len(e): return None
    ptype=p['name'].split('·')[1] if (lk=='section' and '·' in p['name']) else None
    bt=brandtoks(p)
    rr=e.apply(lambda r: relevance(r,bt,ptype),axis=1)
    e=e.assign(rel=[x[0] for x in rr],relwhy=[x[1] for x in rr])
    e=e.assign(adj=np.where(e['KD用值'].notna(), e['us']/(e['KD用值']+10)*e['rel'], np.nan), usadj=e['us']*e['rel'])
    deal=e[e['意图大类']=='优惠/价格']; brand=e[e['意图大类']!='优惠/价格']
    def choose(c):
        c=c[c['rel']>0.5]
        if not len(c): return None,''
        k=c[c['KD用值'].notna()&(c['KD用值']<=50)].sort_values('adj',ascending=False)
        if len(k):
            top=k.iloc[0]
            if len(k)>1 and k.iloc[1]['adj']>=0.9*top['adj'] and k.iloc[1]['us']>top['us']: return k.iloc[1],'KD≤50；相关性加权分差<10%，取量大者'
            return top,'KD≤50 内「月搜÷(KD+10)×相关性」最高'
        k=c[c['KD用值'].notna()].sort_values('adj',ascending=False)
        if len(k): return k.iloc[0],'无 KD≤50 词，取 KD>50 中加权分最高（高KD兜底）'
        k=c.sort_values('usadj',ascending=False)
        return k.iloc[0],'达标词 KD 全未查，按 月搜×相关性 暂定'
    for src,c,tag in [('deal',deal[deal['us']>=fl],'优惠词'),('brand',brand[brand['us']>=fl],'品牌词')]:
        r,st=choose(c)
        if r is not None: return dict(row=r,status=f'{tag}达标（≥{fl}）；{st}',src=src,passed=True,floor=fl,e=e)
    # below floor: best available (deal first) for reporting
    r,st=choose(deal) if len(deal) else (None,'')
    if r is None: r,st=choose(brand)
    if r is None and len(e): r=e.sort_values('us',ascending=False).iloc[0]; st='仅有低相关词'
    return dict(row=r,status=f'低于门槛 {fl}：最佳词 {st}',src='below',passed=False,floor=fl,e=e)
res={}
for p in pages:
    if p.get('removed'): continue
    res[p['pid']]=pick6(p)
pd.to_pickle(dict(w=w,owner=owner,pages=pages,res=res,HOMO_OUT=HOMO_OUT,a=a,hubs=P['hubs']),'stage1.pkl')
print('homonym removed',homo.sum(), HOMO_OUT.groupby('产品实体').size().to_dict())
