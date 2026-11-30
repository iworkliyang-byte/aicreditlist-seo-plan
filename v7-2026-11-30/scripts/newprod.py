import pandas as pd, re, sys
V4='/workspace/ai-official-benefits-kw-filter-2026-11-28-pst/channel-split-v4-build-2026-11-30/'
sys.path.insert(0,V4); import prodmap as PM
e=pd.read_pickle(V4+'newall_excluded.pkl')
# name, regex (must match), exclude regex, category, has deals (knowledge), flag
NP=[
 ('PolyBuzz',r'poly ?buzz',r'',"角色聊天",'有 VIP 订阅（据公开信息，未逐项核验）','陪聊类：上线前核内容政策'),
 ('MagicSchool',r'magic ?school',r'bus|magic school bus',"教育 AI",'免费版 + MagicSchool Plus 付费；教师免费',''),
 ('Perchance',r'perchance',r'',"图像/文字生成",'完全免费、无付费方案（只算免费档）','存疑：没有付费方案或优惠，只有免费档'),
 ('Gauth',r'gauth',r'',"作业辅导",'Gauth Plus 订阅',''),
 ('Question AI',r'question ?ai\b|questionai',r'',"作业辅导",'有付费订阅（据公开信息）','名字泛，词义易混，需核实'),
 ('Turnitin',r'turnitin',r'',"查重/AI 检测",'机构授权为主，个人没有公开价','存疑：无个人方案或公开价；v1 曾排除'),
 ('Chai',r'\bchai (?:ai|app)|\bchai\.ai|chai ai',r'tea|latte|masala|chai ?tea',"角色聊天",'Chai Ultra 订阅','陪聊类：上线前核内容政策'),
 ('OpenArt',r'open ?art(?: ?ai|\.ai)',r'',"AI 绘图",'免费额度 + 付费方案',''),
 ('Originality.ai',r'originality(?:\.| )?ai',r'',"AI 检测",'按点数付费 / 订阅',''),
 ('Harvey',r'^harvey ai|harvey ai (?:login|pricing|price|cost|legal|law|review|app|valuation)?$|harvey\.ai',r'steve|gabe|meme|dent|specter|milk|valuation|funding|ceo|careers?|jobs?',"法律 AI",'只有企业销售，没有公开价','存疑：无公开价或个人方案'),
 ('Pollo AI',r'pollo ?ai|pollo\.ai',r'carciofi|funghi|pizza|tropical|loco|pollo a la',"AI 视频",'点数/订阅方案',''),
 ('EaseMate',r'easemate',r'',"AI 助手",'免费 + 付费方案',''),
 ('Beacons',r'beacons ?ai|beacons\.ai',r'',"创作者工具",'免费 + 付费方案','AI 属性弱（主业是 link-in-bio）'),
 ('Plaud',r'plaud',r'',"AI 录音笔",'硬件 + 会员方案（含免费分钟数）',''),
 ('Retell AI',r'retell ?ai|retellai',r'revenue|funding|valuation',"语音 Agent",'按量付费，含免费额度',''),
 ('JustDone',r'just ?done ?ai|justdone',r'',"AI 写作",'订阅','口碑风险（退款投诉多）'),
 ('Talkie',r'talkie ?ai|talkie app|talkie\.ai',r'',"角色聊天",'Talkie+ 订阅','陪聊类：上线前核内容政策'),
 ('Fathom',r'fathom ?ai|fathom (?:note|meeting|video|recorder)',r'',"会议记录",'免费版 + 付费方案',''),
 ('Mureka',r'mureka',r'',"AI 音乐",'免费额度 + 付费方案',''),
 ('Figma AI',r'figma ai|figma make|figma\'s ai',r'report',"设计 AI",'包含在 Figma 付费方案里，AI 点数另计',''),
 ('Glean',r'glean ?ai|glean\.ai|glean (?:pricing|agents?)',r'',"企业搜索",'只有企业销售','存疑：无公开价或个人方案'),
 ('Sintra',r'sintra ?ai|sintra\.ai',r'portugal|palace|lisbon',"AI 员工",'订阅（有折扣活动）',''),
 ('Replika',r'replika',r'',"陪伴聊天",'Replika Pro 订阅','陪伴类：有恋爱模式，上线前核内容政策'),
 ('Vizard',r'vizard',r'wizard',"AI 剪辑",'免费 + 付费方案',''),
 ('Fyxer',r'fyxer',r'careers?|revenue|funding',"AI 邮件助理",'订阅，有免费试用',''),
 ('Hume AI',r'hume ?ai|hume\.ai',r'acquisition|revenue|funding|david hume',"语音 AI",'API 免费额度 + 付费',''),
 ('Reface',r'reface',r'',"换脸",'Reface Pro 订阅','换脸类：上线前核合规'),
 ('NoteGPT',r'notegpt|note ?gpt',r'',"AI 笔记",'免费 + 付费方案',''),
 ('Soundful',r'soundful',r'',"AI 音乐",'免费 + 付费方案',''),
 ('Durable',r'durable ?ai|durable\.co|durable website',r'10web',"AI 建站",'免费试用 + 付费方案',''),
]
EXIST={'10web':'PP-10Web','flair':'PP-Flair AI','elementor':'PP-Elementor AI','hostinger':'PP-Hostinger AI','jimeng':'PP-Dreamina'}
DEAL=re.compile(r'\b(price|prices|pricing|cost|costs|plan|plans|subscription|subscriptions|free|trial|student|students|education|discount|discounts|code|codes|coupon|coupons|promo|deal|deals|credits?|tokens?|premium|pro|plus|ultra|unlimited|paid|how much|cheap|offer)\b')
GRAY=re.compile(r'nsfw|porn|sex|nude|naked|hentai|18\+|uncensored|jailbreak|mod apk|apk mod|crack|hack|cracked|premium apk|pro apk|free premium')
rows=[]
for name,rx,ex,cat,deals,flag in NP:
    m=e['关键词'].str.contains(rx,regex=True,case=False)
    if ex: m&=~e['关键词'].str.contains(ex,regex=True,case=False)
    d=e[m].copy()
    d=d[~d['关键词'].str.contains(GRAY)]
    d=d[~d['关键词'].map(lambda s: bool(PM.CORPINFO.search(s)))]
    d=d.drop_duplicates('关键词')
    d['产品实体']=name; d['产品家族']=name; d['类别']=cat; d['优惠情况']=deals; d['存疑标记']=flag
    d['意图大类']=d['关键词'].map(lambda s:'优惠/价格' if DEAL.search(s) else '品牌/导航')
    d['待定标记']=d['关键词'].str.extract(r'\b(login|log in|sign in|download|install|cancel|refund)\b')[0].map({'login':'登录','log in':'登录','sign in':'登录','download':'下载','install':'下载','cancel':'取消','refund':'退款'}).fillna('')
    rows.append(d)
N=pd.concat(rows,ignore_index=True)
N=N.rename(columns={'美国月搜':'us','全球月搜':'gl'})
N['KD用值']=pd.to_numeric(N['KD'],errors='coerce')
s=N.groupby('产品实体').agg(词数=('关键词','size'),美区合计=('us','sum'),优惠词数=('意图大类',lambda x:(x=='优惠/价格').sum()),KD已知=('KD用值',lambda x:x.notna().sum()))
print(s.sort_values('美区合计',ascending=False).to_string())
# jimeng & existing
J=e[e['关键词'].str.contains(r'jimeng',case=False)&~e['关键词'].str.contains(GRAY)].drop_duplicates('关键词')
print('jimeng words',len(J), J['美国月搜'].sum())
pd.to_pickle(dict(N=N,J=J,NP=NP,EXIST=EXIST),'newprod.pkl')
