import pandas as pd, numpy as np, re, warnings, collections
warnings.filterwarnings('ignore')
S = pd.read_pickle('s1.pkl')
w, pages, CHAN = S['w'], S['pages'], S['CHAN']
DEALV = set('price prices pricing cost costs plan plans subscription subscriptions free trial trials student students education edu discount discounts code codes coupon coupons promo deal deals how much is does per month monthly year yearly annual pro plus premium team teams business enterprise api credits credit tokens token limit limits tier tiers paid offer offers cheap cheapest worth it for the a of to in and vs'.split())
GEO = re.compile(r'\b(india|indian|uk|canada|australia|pakistan|philippines|nigeria|europe|eu|inr|rupees?|pkr|naira|euros?|pounds?|aud|cad|singapore|malaysia|indonesia|bangladesh|egypt|kenya|south africa|uae|dubai|brazil|mexico|japan|korea|china)\b')
NONEN = re.compile(r'\b(gratis|gratuit|gratuito|kostenlos|precio|preço|prix|preis|descuento|cupom|cupon|rabatt|ia)\b')
VER = re.compile(r'\b(sonnet|opus|haiku|flash|turbo|mini|nano|lite|o\d|v\d+(\.\d+)?|\d+(\.\d+)?)\b')
GRAYH = re.compile(r'apk|mod\b|crack|hack|jailbreak|account for sale|key\b')
# 哥飞 v7：不能当过渡主词
NO_INTERIM = {'canva pro subscription'}
OVR = {'CH-Canva': ('canva pro price', '哥飞 v8：主打词改为 canva pro price（14,800 / 最新一月 6,600 / KD 23.2，A档）；比 canva pro free trial（最新 1,600，趋势 −52%）现在的量高约 4 倍、难度更低；价格是六字段第一项，更贴定位。canva pro free trial 降为页内 H2，继续收长尾。第 2 批可定稿，不再等一周复核。'), 'P-Google Flow': ('google flow free', '哥飞 v8 实测 KD 92.6（极难），否掉独立 URL；本页不独立发布，主打词仅作段落记录，不进入批次排序')}

def btoks(p):
    s = set()
    idx = p['idx']
    if len(idx):
        for t in w.loc[idx, '匹配品牌文本'].dropna().astype(str).head(200):
            s |= set(re.findall(r'[a-z0-9\.]+', t.lower()))
    return s | set(re.findall(r'[a-z0-9\.]+', str(p['产品实体']).lower()))

def rel(r, bt):
    s = r['关键词'].lower(); x = 1.0; why = []
    if r.get('多品牌') == '是':
        x *= 0.5; why.append('多品牌')
    if VER.search(' '.join(t for t in s.split() if t not in bt and t != '365')):
        x *= 0.7; why.append('具体型号/版本')
    if GEO.search(s):
        x *= 0.6; why.append('非美区地名/币种')
    if NONEN.search(s):
        x *= 0.5; why.append('非英语')
    if GRAYH.search(s):
        x *= 0.3; why.append('破解/灰色')
    if len([t for t in s.split() if t not in DEALV and t not in bt]) > 2:
        x *= 0.8; why.append('长尾修饰多')
    return x, '、'.join(why)

def head(p):
    if not p['idx']:
        return None, '页内没有带量的「品牌+价格/免费/优惠码」词：主打词待拓词（页面照常承载优惠信息）', pd.DataFrame()
    e = w.loc[p['idx']]
    e = e[(e['意图大类'] == '优惠/价格') & e['计入合计'] & e['us'].notna() & (e['us'] > 0) & (e['意图备注'].fillna('') == '') & ~e['疑似归组量']]
    e = e[~e['关键词'].str.contains(r'\balternatives?\b|\breviews?\b|\bvs\b|reddit')]
    # 备注里有哥飞补丁的词仍可作主打（意图备注不再为空），上面会把它们滤掉。
    # 对「被补丁写入意图备注、但仍是合格优惠词」的词，再加回（不含弃用/错配）。
    back = w.loc[p['idx']]
    back = back[(back['意图大类'] == '优惠/价格') & back['计入合计'] & back['us'].notna() & (back['us'] > 0) & ~back['疑似归组量']]
    back = back[back['关键词'].isin({
        'canva pro price', 'canva pro free trial', 'google ai pricing', 'github copilot price', 'claude code install', 'google ai studio free tier', 'google flow free', 'grok price', 'claude price', 'claude coding pricing', 'claude api price'
    })]
    if len(back):
        e = pd.concat([e, back]).drop_duplicates('关键词')
    if p['层级'].startswith('频道') and p['页面ID'] != 'CH-Canva':
        if 'broad' in e.columns:
            e = e[e['broad']]
    if not len(e):
        return None, '页内没有带量的「品牌+价格/免费/优惠码」词：主打词待拓词（页面照常承载优惠信息）', e
    bt = btoks(p)
    rr = e.apply(lambda r: rel(r, bt), axis=1)
    e = e.assign(rel=[a for a, _ in rr], relwhy=[b for _, b in rr])
    e = e[e['rel'] > 0.5]
    if not len(e):
        return None, '带量优惠词都相关性过低：主打词待定', e
    e = e.assign(adj=np.where(e['KD用值'].notna(), e['us'] / (e['KD用值'] + 10) * e['rel'], np.nan), usadj=e['us'] * e['rel'])
    if p['页面ID'] in OVR:
        kw, why = OVR[p['页面ID']]
        m = e[e['关键词'] == kw]
        if len(m):
            return m.iloc[0], '人工：' + why, e
    for lo, hi, tag in [(-1, 40, 'KD≤40'), (40, 50, 'KD 40–50')]:
        k = e[e['KD用值'].notna() & (e['KD用值'] > lo) & (e['KD用值'] <= hi)].sort_values('adj', ascending=False)
        if len(k):
            t = k.iloc[0]
            if len(k) > 1 and k.iloc[1]['adj'] >= 0.9 * t['adj'] and k.iloc[1]['us'] > t['us']:
                t = k.iloc[1]
            return t, f'{tag} 内「月均÷(KD+10)×相关性」最高', e
    k = e[e['KD用值'].isna()].sort_values('usadj', ascending=False)
    if len(k):
        return k.iloc[0], '无 KD≤50 的优惠词；取 KD未查的优惠词里 月均×相关性 最高（待补KD）', e
    k = e.sort_values('adj', ascending=False)
    return k.iloc[0], '只有 KD>50 的优惠词（高KD，后上）', e

def band(k):
    return 'D' if k is None or (isinstance(k, float) and pd.isna(k)) else ('A' if k <= 30 else 'B' if k <= 50 else 'C')

SEC = {'价格/套餐': '价格与套餐', '免费档/免费额度/免费API': '免费档 / 免费额度 / 免费 API', '免费试用': '免费试用', '学生/教育': '学生 / 教育优惠', '优惠码/折扣': '优惠码 / 折扣', '新用户/首月': '新用户 / 首月价'}
rows, secrows = [], []
for pid, p in pages.items():
    h, st, e = head(p)
    allw = w.loc[p['idx']] if p['idx'] else w.iloc[0:0]
    dl = allw[allw['意图大类'] == '优惠/价格'] if len(allw) else allw
    l1a = bool(((dl['KD用值'] <= 40) & dl['KD用值'].notna()).any()) if len(dl) else False
    l1b = len(allw) >= 3 and allw['us_dedup'].fillna(0).sum() >= 100 if len(allw) else False
    types = [t for t in SEC if len(dl) and (dl['优惠类型'] == t).any()]
    for t in types:
        d = dl[dl['优惠类型'] == t].sort_values('us', ascending=False)
        secrows.append(dict(页面ID=pid, 产品实体=p['产品实体'], 段落=SEC[t], 词数=len(d), 段落最大词=d.iloc[0]['关键词'], 月均=d.iloc[0]['us'], KD=d.iloc[0]['KD用值'],
                            承载页=p.get('承载页', pid), 独立URL=p.get('独立URL', True)))
    hd = dict(主打词=h['关键词'] if h is not None else '', 主打词月均=h['us'] if h is not None else np.nan,
              主打词最新一月=h['最新一月'] if h is not None else np.nan, 主打词KD=h['KD用值'] if h is not None else np.nan)
    interim = ''
    if h is not None and band(hd['主打词KD']) == 'B' and len(e) and 'rel' in e:
        x = e[(e['KD用值'] <= 30) & (e['us'] >= 500) & (e['rel'] >= 0.8) & (e['关键词'] != h['关键词']) & ~e['关键词'].isin(NO_INTERIM)]
        if p['层级'].startswith('频道') and pid != 'CH-Canva' and 'broad' in x.columns:
            x = x[x['broad']]
        if len(x):
            x = x.sort_values('adj', ascending=False).iloc[0]
            interim = f"{x['关键词']}（{int(x['us']):,} / KD {x['KD用值']:g}）"
    src = 'v6 沿用'
    if not len(allw):
        src = 'v7 新产品（表里无词）'
    elif allw['v7处理'].astype(str).str.startswith('v7 新产品').all():
        src = 'v7 新产品'
    if p.get('独立URL') is False:
        src = (src + '；' if src else '') + 'v8 降为段落'
    rows.append(dict(
        页面ID=pid, 层级=p['层级'], 产品实体=p['产品实体'], 产品家族=p['产品家族'], 上级=p['上级'], **hd,
        KD档=band(hd['主打词KD']), 选词规则=st, 可选过渡词=interim,
        第一层_有KD40内意图词=l1a, 第一层_3词合计100=l1b, 第一层通过=l1a or l1b,
        页内优惠段落='；'.join(SEC[t] for t in types) or '（表里暂无优惠词，按官方信息补段落）',
        词数=len(allw), 优惠词数=len(dl), 品牌导航词数=int((allw['意图大类'] != '优惠/价格').sum()) if len(allw) else 0,
        去重月均合计=allw['us_dedup'].fillna(0).sum() if len(allw) else 0,
        存疑标记='；'.join(sorted(set(x for x in allw.get('存疑标记', pd.Series(dtype=str)).fillna('') if x))),
        来源=src, 独立URL=p.get('独立URL', True), 承载页=p.get('承载页', pid), v8变动=p.get('v8变动', ''),
    ))

P = pd.DataFrame(rows)
SECT = pd.DataFrame(secrows)
HUBS = [
    dict(页面ID='HOME', 层级='首页', 产品实体='—', 产品家族='HOME', 上级='', 主打词='ai free trial', 主打词月均=880, 主打词最新一月=1300, 主打词KD=15.3, KD档='A',
         选词规则='定位词不是流量词（哥飞）；优惠码模块用 H2 并入', 第一层通过=True, 页内优惠段落='免费试用清单；优惠码 / 折扣（H2）', 独立URL=True, 承载页='HOME'),
    dict(页面ID='HUB-免费额度', 层级='类型频道', 产品实体='—', 产品家族='HUB-免费额度', 上级='首页', 主打词='free ai credits', 主打词月均=110, 主打词最新一月=320, 主打词KD=24.8, KD档='A',
         选词规则='按月均 110 记录（最新一月 320 只作标注）；按「优惠信息完整」规则存在，不受量线约束', 第一层通过=True, 页内优惠段落='全站免费档 / 免费额度 / 免费 API 汇总', 独立URL=True, 承载页='HUB-免费额度'),
    dict(页面ID='HUB-学生', 层级='类型频道', 产品实体='—', 产品家族='HUB-学生', 上级='首页', 主打词='ai student discounts', 主打词月均=320, 主打词最新一月=np.nan, 主打词KD=32.4, KD档='B',
         选词规则='沿用', 第一层通过=True, 页内优惠段落='全站学生 / 教育优惠汇总', 独立URL=True, 承载页='HUB-学生'),
    dict(页面ID='HUB-API平台', 层级='类型频道', 产品实体='—', 产品家族='HUB-API平台', 上级='首页', 主打词='cheapest llm api', 主打词月均=260, 主打词最新一月=np.nan, 主打词KD=35.8, KD档='B',
         选词规则='沿用', 第一层通过=True, 页内优惠段落='API 平台价格与免费额度汇总', 独立URL=True, 承载页='HUB-API平台'),
    dict(页面ID='HUB-新用户', 层级='类型频道（noindex）', 产品实体='—', 产品家族='HUB-新用户', 上级='首页', 主打词='', KD档='—',
         选词规则='导航，noindex，永不进 sitemap（哥飞 v7 确认）', 第一层通过=True, 页内优惠段落='新用户 / 首月价汇总', 独立URL=True, 承载页='HUB-新用户'),
    dict(页面ID='HUB-产品地图', 层级='产品地图（导航）', 产品实体='—', 产品家族='HUB-产品地图', 上级='首页', 主打词='', KD档='—',
         选词规则='导航，不打词；每个在册产品一张优惠卡片（不收的四产品除外）', 第一层通过=True, 页内优惠段落='全部在册产品的价格 / 免费档 / 试用 / 学生 / 优惠码卡片', 独立URL=True, 承载页='HUB-产品地图'),
]
P = pd.concat([pd.DataFrame(HUBS), P], ignore_index=True)
for c in ['词数', '优惠词数', '品牌导航词数', '去重月均合计']:
    for h in HUBS:
        P.loc[P['页面ID'] == h['页面ID'], c] = int((w['v8页面'] == h['页面ID']).sum()) if c == '词数' else np.nan
P['独立URL'] = P['独立URL'].fillna(True)
P['承载页'] = P['承载页'].fillna(P['页面ID'])
P['v8变动'] = P['v8变动'].fillna('')

# 判断用月均：默认等于主打词月均；哥飞明确要求改用最新一月判断的，只改这一列，不覆盖表内月均
JUDGE_VOL_BY_HEAD = {
    'google ai studio free tier': 1600,  # 哥飞 v8：26-05~07 爆量拉高月均 5,400，现最新一月 1,600、−74%，判断分量用 1,600
}
P['判断用月均'] = P['主打词月均']
for kw, v in JUDGE_VOL_BY_HEAD.items():
    P.loc[P['主打词'].eq(kw), '判断用月均'] = v
P['预筛难度'] = ''
P['预筛状态'] = '未跑（不得填入 KD用值或 KD档）'
P['v9变动'] = P.get('v8变动', pd.Series('', index=P.index)).fillna('')
P.loc[P['页面ID'].eq('CH-Canva'), 'v9变动'] = (
    '主打词由 canva pro free trial 改为 canva pro price（14,800 / 最新 6,600 / KD 23.2，A档）；'
    'canva pro free trial 降为页内 H2；第 2 批可定稿，不再等一周复核'
)
P.loc[P['页面ID'].eq('P-Google Flow'), 'v9变动'] = (
    '哥飞 v8 实测 google flow free KD 92.6（极难），否掉独立 URL；保留为 CH-Google Gemini 段落'
)
P.loc[P['页面ID'].eq('P-Gemini API / AI Studio'), 'v9变动'] = (
    '哥飞 v8：Gemini 家族定为 2 个独立 URL，本页保留；判断分量按最新一月 1,600（月均 5,400 保留不覆盖）；'
    '与 google ai pricing 前十网址重合度待验证，重合度高则并入频道页做段落'
)
P.loc[P['页面ID'].eq('CH-Google Gemini'), 'v9变动'] = (
    '哥飞 v8：Gemini 家族定为 2 个独立 URL（本频道 + API/AI Studio），不补第 3 页；'
    'google flow free 实测 KD 92.6 已否掉；与 google ai studio free tier 前十重合度待验证'
)

pd.to_pickle(dict(P=P, SECT=SECT, NO_INTERIM=NO_INTERIM, JUDGE_VOL_BY_HEAD=JUDGE_VOL_BY_HEAD), 's2.pkl')
print(P['层级'].value_counts().to_string())
print('独立URL', int(P['独立URL'].eq(True).sum()), '降为段落', int(P['独立URL'].eq(False).sum()))
print('L1 fail', int((~P['第一层通过']).sum()), 'no head', int((P['主打词'].fillna('') == '').sum()))
pd.set_option('display.width', 250)
print(P[P['层级'].astype(str).str.startswith('频道')][['页面ID', '主打词', '主打词月均', '主打词最新一月', '主打词KD', '可选过渡词']].to_string())
print(P[P['页面ID'].isin(['P-Grok', 'P-GitHub Copilot', 'CH-Canva', 'CH-ChatGPT', 'P-Gemini API / AI Studio', 'P-Veo', 'P-Google Flow'])][['页面ID', '主打词', '主打词月均', '主打词KD', '独立URL', '承载页', '第一层通过']].to_string())
