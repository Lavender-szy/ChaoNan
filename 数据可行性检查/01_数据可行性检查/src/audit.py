from pathlib import Path as P
import json,re,bs4,itertools
import pandas as pd,numpy as np
from scipy.optimize import minimize
from scipy.special import expit
def save(d,name):d.to_csv(name+'.csv',index=False,encoding='utf-8-sig')
def out(d,n):save(d,'result/'+n)
rows=[];log=[]
for f in sorted(P('data/raw/fengxian').glob('*.json')):
 for u,lines in json.loads(f.read_text(encoding='utf-8-sig')):
  try:
   d=pd.Timestamp('-'.join(re.search(r'(202\d)年(\d+)月(\d+)日主副食品',' '.join(lines)).groups()))
   if d>pd.Timestamp('2026-11-30'):continue
   head=next(x for x in lines if '商品名称' in x).split(' | ')[2:]
   assert '南桥菜场' in head
   pub=re.search(r'202\d-\d\d-\d\d',' '.join(lines))
   count=0
   for l in lines:
    v=l.split(' | ')
    if len(v)<3 or v[1] not in ['青菜','鲜猪精瘦肉'] or len(v)!=len(head)+2:continue
    count+=1
    for i,y in zip(head,v[2:]):
     val=pd.to_numeric(y,errors='coerce')
     rows.append([d,i,v[1],val if val>0 else np.nan,y,u,pub[0] if pub else None])
   log.append([u,count])
  except Exception:log.append([u,0])
save(pd.DataFrame(log,columns=['url','匹配行数']),'logs/网页')
a=pd.DataFrame(rows,columns=['date','site','food','R','raw','url','published'])
keys=['date','site','food']
save(a[a.duplicated(keys,False)],'logs/重复')
a=a[a.groupby(keys).R.transform('nunique')<=1].sort_values('R').drop_duplicates(keys).sort_values(keys)
a['type']=np.where(a.site.str.contains('联华|大润发'),'超市','市场待核')
a['missing']=np.where(a.R.isna(),'原表无有效数值','')
save(a,'data/interim/全部样页')
w=pd.read_csv(next(P('data/raw/原项目').glob('上海两*')),index_col=0,parse_dates=True)
ret=pd.read_csv(next(P('data/raw/原项目').glob('上海每日*')),index_col=0,parse_dates=True)
print(a.groupby(a.date.dt.year).date.agg(['min','max','nunique']))
hist=[]
for f in P('data/raw/wholesale').glob('*.html'):
 t=bs4.BeautifulSoup(f.read_bytes(),'html.parser').get_text(' ',strip=True)
 m=re.search('(上海市江桥批发市场经营管理有限公司-油菜|上海农产品中心批发市场有限公司-白条猪).*?当日价格： *([.0-9]+)',t)
 if m:hist.append([f.name,*m.groups()])
out(pd.DataFrame(hist,columns=['快照','商品','元每公斤']),'批发抽查')
a=a[a.date.dt.year==2026].copy()
dates=pd.DatetimeIndex(sorted(a.date.unique()))
def longest(z):return max([len(list(g)) for k,g in itertools.groupby(z) if k]+[0])
stats=[];planes=[];counts=[];same=[]
for food,g in a.groupby('food'):
 j=int(food!='青菜')
 x=g.pivot(index='date',columns='site',values='R').reindex(dates)
 for i,k in itertools.combinations(x,2):
  b=x[[i,k]].dropna()
  if len(b):same.append([food,i,k,len(b),(b[i]==b[k]).mean()])
 for i,y in x.items():
  others=x.drop(columns=i);med=others.median(axis=1).where((others.count(axis=1)>=3)&y.notna())
  b=pd.DataFrame(dict(R=y,M=med,W=w.iloc[:,3*j].reindex(dates)/2))
  for span in [3,4,7]:
   t=b.copy();t['site']=i;t['food']=food
   ok=pd.Series([False]+[np.busday_count(s.date(),e.date())==1 and (e-s).days<=span and e.weekday()<5 and s.weekday()<5 for s,e in zip(dates,dates[1:])],index=dates)
   for v in 'RMW':t[v.lower()]=t[v].pct_change(fill_method=None).where(ok)*100
   t['gap']=(y/med-1)*100
   z=t.r.ne(0).where(t.r.notna()).astype(float)
   t['change']=z.shift(-1);t['down']=(t.r<0).astype(float).where(z.notna()).shift(-1)
   t['next_m']=t.m.shift(-1);t['next_r']=t.r.shift(-1);t['target']=dates.to_series().shift(-1)
   t['D']=(dates.to_series()-dates.to_series().where(z==1).groupby(z.isna().cumsum()).ffill()).dt.days
   t['lag_w']=t.w.shift().where(ok)
   for n in [5,10,20]:
    t['F']=z.rolling(n).mean()
    valid=t.dropna(subset=['F','D','gap','w','change'])
    counts.append([food,i,span,n,len(valid),len(valid.dropna(subset=['lag_w'])),len(t.dropna(subset=['m','w','next_m']))])
    if span==4 and n==10:
     planes.append(t.copy())
     stats.append([food,i,str(y.first_valid_index())[:10],str(y.last_valid_index())[:10],len(y),y.count(),y.isna().mean(),longest(y.isna()),y.nunique(),y.mean(),y.std(),y.std()/y.mean(),(t.r>0).sum(),(t.r<0).sum(),(z==0).sum(),z.mean(),longest(z==0),z.count()/max(1,((z==1)|(z.notna()&z.shift().isna())).sum()),len(valid)])
p=pd.concat(planes).rename_axis('date').reset_index()
s=pd.DataFrame(stats,columns='商品 网点 起日 末日 样页日 有价 缺价率 最长缺行 价格种数 均价 标准差 变异系数 涨 跌 平 调价率 最长平 近似持续期 模型行'.split())
out(s,'网点质量');out(pd.DataFrame(same,columns='商品 甲 乙 重叠 同价率'.split()),'网点对照')
out(pd.DataFrame(counts,columns='商品 网点 间隔 窗口 完整 滞后 OLS'.split()),'窗口')
save(p,'data/processed/非平衡');save(p.dropna(subset=['W','R']),'data/processed/批零匹配')
save(p.merge(s[s.缺价率<=.1].iloc[:,:2],left_on=['food','site'],right_on=['商品','网点']),'data/processed/稳定点')
v=p.dropna(subset=['F','D','gap','w','change']);save(v,'data/processed/建模')
print(s.groupby('商品')[['有价','涨','跌','平','模型行']].sum(),len(dates))
print(s[['商品','网点','价格种数','涨','跌','模型行']].to_string(index=False))

