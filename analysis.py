import pandas as pd, numpy as np, json
from scipy import stats
from pathlib import Path
P=Path(__file__).parent
x=pd.read_csv(P/'orders.csv'); raw=len(x)
x['ts']=pd.to_datetime(x.created_at.str.replace('Z','',regex=False),format='mixed')+pd.to_timedelta(np.where(x.created_at.str.endswith('Z'),330,0),unit='m')
citymap={'Bombay':'Mumbai','mumbai':'Mumbai','bengaluru':'Bengaluru','Bangalore':'Bengaluru','BLR':'Bengaluru','Gurgaon':'Gurugram','gurugram':'Gurugram','hyderabad':'Hyderabad','Hyd':'Hyderabad'}
x['city']=x.city.str.strip().replace(citymap)
exact=x.duplicated().sum(); dup=x.order_id.duplicated().sum()
# Prefer app, then first row; paired timestamps agree after conversion.
x=x.sort_values('source_system',kind='stable').drop_duplicates('order_id')
test=x.is_test.sum(); x=x[~x.is_test].copy()
launch=pd.Timestamp('2026-09-28'); end=x.loc[x.status=='DELIVERED','ts'].max().normalize(); print('end',end)
x['band']=np.where(x.ts.dt.hour<4,'night','day')
x['base_id']=x.order_id.str.removesuffix('-R')
d=x[x.status=='DELIVERED'].copy(); r=x[x.status=='REFUNDED'].copy(); c=x[x.status=='CANCELLED'].copy()
r['refund']=-r.gmv
ref=r.groupby('base_id').refund.sum(); d['refund']=d.order_id.map(ref).fillna(0); d['net_gmv']=d.gmv-d.refund
cost=json.load(open(P/'cost_sheet.json')); rider=pd.read_csv(P/'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
d['rider_cost']=d.ts.dt.hour.map(rider);d['packaging']=cost['packaging_cost_per_order'];d['margin']=cost['gross_margin_on_goods']*(d.gmv-d.discount-d.refund)+d.delivery_fee-d.rider_cost-d.packaging
s=pd.read_csv(P/'stores.csv'); eligible=s[s.night_enabled].store_id
# Store cost on every observed night through the last night in the dataset, allocated equally to orders at store-night grain.
d['date']=d.ts.dt.normalize(); post=d[d.ts>=launch].copy(); n=post[post.band=='night']; day=post[post.band=='day']; nights=pd.date_range(launch,end,freq='D'); storecost=pd.MultiIndex.from_product([eligible,nights],names=['store_id','date']).to_frame(index=False); counts=n.groupby(['store_id','date']).size(); storecost['orders']=[counts.get((a,b),0) for a,b in zip(storecost.store_id,storecost.date)]; storecost['cost']=2300.; n=n.copy(); n['store_cost']=n.set_index(['store_id','date']).index.map(counts).map(lambda v:2300/v); n['margin']-=n.store_cost
# Aggregate fixed cost directly, including zero order store nights.
night_margin=n.margin.sum()-2300*(storecost.orders==0).sum(); print('counts',raw,exact,dup,test,len(d),len(r),len(c)); print('store nights',len(storecost),(storecost.orders==0).sum(),n.store_id.isin(eligible).mean());
print('q1',len(d));print('q2',post.groupby('city').net_gmv.sum().sort_values(ascending=False));print('q3',len(n)/len(post));
for name,a,margin in [('night',n,night_margin),('day',day,day.margin.sum())]:
 print(name,'n',len(a),'aov',a.gmv.mean(),'ontime',(a.delivered_minutes<=a.promised_minutes).mean(),'refundrate',a.refund.sum()/a.gmv.sum(),'margin',margin/len(a))
cm=n.groupby('city').agg(orders=('order_id','size'),margin=('margin','sum')); cm['margin']-=storecost[storecost.orders==0].assign(city=lambda a:a.store_id.map(s.set_index('store_id').city)).groupby('city').cost.sum().reindex(cm.index,fill_value=0);cm['per']=cm.margin/cm.orders;print(cm)
print('repeat',(n.groupby('customer_id').size()>=2).mean())
a=pd.read_csv(P/'experiment_assignment.csv'); print(a.experiment_group.value_counts());
for g in ['free_delivery','control']:
 users=a[a.experiment_group==g].customer_id; v=n.customer_id.value_counts().reindex(users,fill_value=0); print(g,len(users),v.sum(),v.mean(),v.var());
# Save compact outputs
pd.DataFrame({'raw':[raw],'exact_duplicates':[exact],'duplicate_order_rows':[dup],'test_rows_after_dedup':[test],'delivered':[len(d)],'refunds':[len(r)],'cancelled':[len(c)],'utc_raw':[pd.read_csv(P/'orders.csv').created_at.str.endswith('Z').sum()]}).to_csv(P/'audit_results.csv',index=False)
post.to_csv(P/'clean_delivered.csv',index=False); n.to_csv(P/'night_orders.csv',index=False); storecost.to_csv(P/'store_nights.csv',index=False)
