import pandas as pd, warnings; warnings.filterwarnings('ignore')
S=pd.read_pickle('stage1.pkl'); a=S['a'].set_index('页面ID'); res=S['res']
rows=[]
for p in S['pages']:
    if p.get('removed') or '页内模块' in p['level']: continue
    r=res[p['pid']]; h=None if r is None else r['row']
    rows.append(dict(pid=p['pid'][:40],lvl=p['level'][:6],old=a.loc[p['pid'],'主打词'],oldus=a.loc[p['pid'],'主打词美区月搜'],oldkd=a.loc[p['pid'],'主打词KD'],
      new=None if h is None else h['关键词'],us=None if h is None else h['us'],kd=None if h is None else h['KD用值'],rel=None if h is None else h['rel'],src=None if r is None else r['src']))
d=pd.DataFrame(rows); pd.set_option('display.width',250); pd.set_option('display.max_rows',400)
print(d.to_string())
