import pandas as pd,numpy as np,matplotlib.pyplot as plt,matplotlib.dates as md
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False})
p=pd.read_csv('data/processed/非平衡.csv',parse_dates=['date']);s=pd.read_csv('result/网点质量.csv')
for n,title in enumerate(['来源日期覆盖','样页有价率','网点报价','相邻期间方向','批发与零售走势','观察调价率','最长连续持平','相对其他网点偏离','样本损耗','简化样本事件数'],1):
 fig,ax=plt.subplots(1,2,figsize=(13,6),layout='constrained')
 for a,(f,g) in zip(ax,p.groupby('food')):
  t=s[s.商品==f].set_index('网点');x=g.pivot(index='date',columns='site',values='R')
  a.set_title(f+' · '+str(g.R.count())+' 条有效报价')
  if n==1:
   for i,z in enumerate([g.dropna(subset=['R']).date.unique(),pd.date_range('2026-01-01','2026-11-30'),g.dropna(subset=['change','r']).date.unique()]):a.scatter(z,[i]*len(z),marker='|',s=130)
   a.set_yticks(range(3),['奉贤有效','原表日历','配对起点'])
  if n==2:
   b=x.notna().groupby(x.index.month).mean().T;a.imshow(b,vmin=0,vmax=1,aspect='auto',cmap='YlGnBu');a.set_yticks(range(len(b)),b.index);a.set_xticks(range(len(b.columns)),b.columns);a.set_xlabel('月份 · 深色为高覆盖，分母为已取得样页')
  if n==3:x.plot(ax=a,linewidth=.85);a.legend(fontsize=6,ncol=2);a.set_ylabel('原表报价');a.set_xlabel('监测日，连线仅表示观察顺序')
  if n==4:t[['涨','跌','平']].plot.barh(stacked=True,ax=a,color=['#c46c43','#167973','#bdd0dc']);a.set_xlabel('期数')
  if n==5:g.groupby('date')[['W','R']].median().rename(columns={'W':'批发（元/斤）','R':'网点中位（原表数值）'}).plot(ax=a);a.set_xlabel('日期 · 单位核准前不解释价差')
  if n in [6,7]:t['调价率' if n==6 else '最长平'].plot.barh(ax=a,color='#167973');a.set_xlabel('比例' if n==6 else '连续观察期')
  if n==8:a.hist(g.gap.dropna(),bins=30,color='#167973');a.set_xlabel('偏离（%）');a.set_ylabel('记录数')
  if n==9:a.bar(['有价','可比变动','简化','完整'],[g.R.count(),g.r.count(),len(g.dropna(subset=['change','r','gap','w'])),len(g.dropna(subset=['change','D','F','gap','w']))],color='#167973')
  if n==10:
   e=pd.read_csv('result/事件.csv');e[e.商品==f].set_index('期间')[['调价','降价','批变日']].plot.bar(ax=a,rot=0);a.set_ylabel('次数 / 天')
 fig.suptitle(str(n)+'   '+title+'   |   2026年1—11月 · 非完整样页',fontsize=16)
 for ext in ['png','pdf']:fig.savefig('figure/'+str(n).zfill(2)+'.'+ext,dpi=165)
 plt.close(fig)
