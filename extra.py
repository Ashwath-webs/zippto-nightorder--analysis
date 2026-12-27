import pandas as pd,numpy as np
from scipy import stats
from pathlib import Path
P=Path(__file__).parent
post=pd.read_csv(P/'clean_delivered.csv',parse_dates=['ts','date']); night=pd.read_csv(P/'night_orders.csv',parse_dates=['ts','date']); a=pd.read_csv(P/'experiment_assignment.csv'); d=post[post.band=='day'];
# Experiment at user level
rows=[]
for group,g in a.groupby('experiment_group'):
 users=g.customer_id; q=night[night.customer_id.isin(users)]; counts=q.customer_id.value_counts().reindex(users,fill_value=0); gm=q.groupby('customer_id').gmv.sum().reindex(users,fill_value=0); mar=q.groupby('customer_id').margin.sum().reindex(users,fill_value=0); rows.append((group,len(users),len(q),counts.mean(),counts.var(),(counts>0).mean(),q.gmv.mean(),q.margin.mean(),mar.mean()));
print('experiment',rows)
g1,g0=rows[1],rows[0]; se=np.sqrt(g1[4]/g1[1]+g0[4]/g0[1]); diff=g1[3]-g0[3]; print('freq diff',diff,'CI',diff-1.96*se,diff+1.96*se,'p',2*stats.norm.sf(abs(diff/se)))
for i in [5,6,7]: print('lift',i,g1[i]/g0[i]-1)
# bonus exposure-adjusted day metrics, all customers
ids=set(night.customer_id); c=a[['customer_id']].copy(); c['cohort']=np.where(c.customer_id.isin(ids),'night user','no night order'); dc=d.groupby('customer_id').agg(day_orders=('order_id','size'),day_gmv=('gmv','sum')); c=c.join(dc,on='customer_id').fillna({'day_orders':0,'day_gmv':0}); print('bonus',c.groupby('cohort').agg(users=('customer_id','size'),day_orders=('day_orders','mean'),day_gmv=('day_gmv','mean'),day_active=('day_orders',lambda s:(s>0).mean())))
print('weekly',night.assign(week=(night.date-pd.Timestamp('2026-09-28')).dt.days//7+1).groupby(['week',night.customer_id.map(a.set_index('customer_id').experiment_group)]).size().unstack().to_string())
# audit conflicts and timestamp consistency
x=pd.read_csv(P/'orders.csv'); t=pd.to_datetime(x.created_at.str.replace('Z','',regex=False),format='mixed')+pd.to_timedelta(np.where(x.created_at.str.endswith('Z'),330,0),unit='m'); x['ts']=t; x['city']=x.city.str.strip().replace({'Bombay':'Mumbai','mumbai':'Mumbai','bengaluru':'Bengaluru','Bangalore':'Bengaluru','BLR':'Bengaluru','Gurgaon':'Gurugram','gurugram':'Gurugram','hyderabad':'Hyderabad','Hyd':'Hyderabad'}); print('city aliases',(~x.city.eq(pd.read_csv(P/'orders.csv').city)).sum()); print('utc mismatch',((x.source_system=='legacy_pos')!=x.created_at.str.endswith('Z')).sum()); print('missing delivered',x[(x.status=='DELIVERED')&x.delivered_minutes.isna()].shape); print('refund orphan',(~night.order_id.isna()).sum());
