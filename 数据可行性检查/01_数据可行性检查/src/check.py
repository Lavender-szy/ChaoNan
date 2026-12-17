from audit import *
diag=[];events=[]
for food,g in p.groupby('food'):
 for name,b in [('截至8月',g[g.target<'2026-09-01']),('9至11月',g[g.target>='2026-09-01'])]:
  e=b.dropna(subset=['w','gap','change','r'])
  events.append([food,name,len(e),e.date.nunique(),e[e.w!=0].date.nunique(),e.change.sum(),e.down.sum(),len(e.dropna(subset=['lag_w'])),len(b.dropna(subset=['m','w','next_m']))])
 b=g[g.target<'2026-09-01']
 for label in ['change','down','next_m']:
  for features in (['m w'] if label=='next_m' else ['r','r w','r w gap','r gap','r D F','r D F w','r D F w gap','r D F gap']):
   cols=features.split();d=b.dropna(subset=[label]+cols);y=d[label].values
   if len(set(y))<2:diag.append([food,label,features,len(d),None,None,None,None,None,'样本或类别不足']);continue
   a=d[cols].values
   if label=='change':a=abs(a)
   z=(a-a.mean(0))/np.maximum(a.std(0),1e-10);x=np.c_[np.ones(len(y)),z];rank=np.linalg.matrix_rank(x)
   vif=max(np.linalg.pinv(z.T@z/len(y)).diagonal()) if rank==x.shape[1] else None
   if label=='next_m':ok=rank==x.shape[1];epv=None
   else:
    epv=min(sum(y),len(y)-sum(y))/len(cols)
    fit=minimize(lambda t:sum(np.logaddexp(0,x@t)-y*(x@t)),np.zeros(x.shape[1]),jac=lambda t:x.T@(expit(x@t)-y),method='BFGS')
    ok=fit.success and max(abs(fit.x))<15 and rank==x.shape[1]
   diag.append([food,label,features,len(d),d.date.nunique(),d[d.w!=0].date.nunique(),rank,vif,epv,'数值可拟合' if ok else '秩/分离/收敛风险'])
out(pd.DataFrame(diag,columns='商品 标签 特征 行数 日期 批变日 秩 最大VIF EPV 初筛'.split()),'诊断')
e=pd.DataFrame(events,columns='商品 期间 简化行 日期 批变日 调价 降价 滞后行 OLS行'.split());out(e,'事件');print(e)
c=pd.read_csv('result/窗口.csv').groupby(['商品','间隔','窗口']).sum(numeric_only=True).reset_index();out(c,'敏感性');print(c[c.间隔==4])
out(p.groupby(['food','date']).agg(有效=('R','count'),变价=('change','sum'),标签=('change','count'),参考价=('M','median')).reset_index(),'按日')
print(p.groupby('food').R.count(),len(a))
