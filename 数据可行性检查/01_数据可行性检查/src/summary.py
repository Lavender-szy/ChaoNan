import pandas as pd,numpy as np,json
from pathlib import Path
p=pd.read_csv('data/processed/非平衡.csv')
d=p.dropna(subset=['r','gap','w','change']).copy()
d.to_csv('data/processed/简化.csv',index=False,encoding='utf-8-sig')
a=pd.read_csv('data/interim/全部样页.csv')
print(a[(a.published>a.date)&(a.date>'2026')].date.unique())
print(d.groupby('food').apply(lambda v:v[v.next_m!=0].date.nunique()))
print(d.groupby('food').apply(lambda v:v.groupby('date').change.mean().autocorr()))
print(d.groupby('food').apply(lambda v:v.groupby('date').change.sum().gt(0).sum()))
print(pd.read_csv('result/网点对照.csv').query('重叠>=30 and 同价率==1'))
di=pd.read_csv('result/网点质量.csv')
def run(x):
 return max([len(g) for _,g in x.groupby(x.ne(x.shift()).cumsum()) if g.iloc[0]>0]+[0])
for i,row in di.iterrows():
 y=p[(p.site==row.网点)&(p.food==row.商品)]
 di.loc[i,'近似持续期']=y[y.r.notna()].groupby((y.r.ne(0)|y.r.shift().isna()).cumsum()).size().mean()
di.to_csv('result/网点质量.csv',index=False,encoding='utf-8-sig')
grade=pd.DataFrame([['A 调价','C','简化青菜可以试拟合，完整窗口无训练样本'],['B 降价','C','早期仅18和8次，不适合多参数模型'],['C 参考价','B','可作探索，独立日期不足以确认泛化'],['D 相对价差','A','限定已采同日网点，补固定网点复核'],['E 模拟','C','补齐日期与公布时点，核单位后再比较'],['F 利润','D','缺门店进价、销量与损耗'],['G 叮咚','C','只作方法参考，城市与商品编码未映射']],columns=['任务','评级','依据'])
grade.to_csv('result/评级.csv',index=False,encoding='utf-8-sig')
tabs={}
for f in sorted(Path('result').glob('*.csv')):
 df=pd.read_csv(f).round(4)
 tabs[f.stem]=[list(df)]+json.loads(df.to_json(orient='values'))
Path('logs/tables.json').write_text(json.dumps(tabs,ensure_ascii=False),encoding='utf8')
