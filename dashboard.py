import streamlit as st
import pandas as pd
import plotly.express as px
st.set_page_config(page_title='Zippto Night Owl',layout='wide')
@st.cache_data
def load():
 d=pd.read_csv('clean_delivered.csv',parse_dates=['ts']); a=pd.read_csv('experiment_assignment.csv'); return d.merge(a[['customer_id','experiment_group']],on='customer_id',how='left')
d=load(); st.title('Zippto Night Owl | Profitability monitor'); st.caption('Delivered orders since 28 Sep 2026; IST. Margin includes allocated night-store cost.')
cities=st.multiselect('City',sorted(d.city.unique()),default=sorted(d.city.unique())); bands=st.multiselect('Hour band',['day','night'],default=['day','night']); groups=st.multiselect('Experiment group',sorted(d.experiment_group.unique()),default=sorted(d.experiment_group.unique())); weeks=sorted(d.ts.dt.isocalendar().week.unique()); w=st.multiselect('ISO week',weeks,default=weeks)
f=d[d.city.isin(cities)&d.band.isin(bands)&d.experiment_group.isin(groups)&d.ts.dt.isocalendar().week.isin(w)]
if f.empty: st.warning('No orders match these filters.'); st.stop()
cols=st.columns(6); vals=[('Orders',f'{len(f):,}'),('Net GMV',f'₹{f.net_gmv.sum():,.0f}'),('AOV',f'₹{f.gmv.mean():,.2f}'),('Margin/order',f'₹{f.margin.mean():,.2f}'),('Repeat rate',f'{(f.groupby("customer_id").size()>=2).mean():.1%}'),('On time',f'{(f.delivered_minutes<=f.promised_minutes).mean():.1%}')]
for col,(label,value) in zip(cols,vals): col.metric(label,value)
st.plotly_chart(px.bar(f.groupby(['city','band'],as_index=False).agg(margin=('margin','mean')),x='city',y='margin',color='band',barmode='group',title='Contribution margin per order'),use_container_width=True)
st.plotly_chart(px.line(f.groupby([f.ts.dt.date,'band'],as_index=False).size(),x='ts',y='size',color='band',title='Daily orders'),use_container_width=True)
st.dataframe(f.groupby(['city','band']).agg(orders=('order_id','size'),gmv=('net_gmv','sum'),margin=('margin','mean')),use_container_width=True)
