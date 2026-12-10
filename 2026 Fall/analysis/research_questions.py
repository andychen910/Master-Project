#!/usr/bin/env python3
"""Reproducible association analysis for the four research questions."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.stats.diagnostic import acorr_ljungbox, het_breuschpagan
from scipy.stats import chi2

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'data_prep/output'; O=Path(__file__).resolve().parent/'output'; O.mkdir(exist_ok=True)
d=pd.read_csv(D/'national_monthly_analysis.csv',parse_dates=['date']).sort_values('date').set_index('date').asfreq('MS')
for c in ['FEDFUNDS','GS10','UNRATE']: d['d_'+c]=d[c].diff()
for c in ['CPIAUCSL','PAYEMS']: d['yoy_'+c]=100*np.log(d[c]).diff(12)
d['lag_yoy']=d.hpi_log_growth_yoy.shift(); d['lag_mom']=d.hpi_log_growth_mom.shift()
for k in range(25): d[f'r{k}']=d.d_FEDFUNDS.shift(k)
controls=['yoy_CPIAUCSL','d_UNRATE','yoy_PAYEMS','lag_yoy']
common=d.dropna(subset=['hpi_log_growth_yoy']+controls+[f'r{k}' for k in range(25)]).copy()
# HAC assumes consecutive observations. Fail explicitly if missing periods would compress time.
def consecutive(frame, freq):
 p=frame.index.to_period(freq)
 return len(p)==0 or len(pd.period_range(p.min(),p.max(),freq=freq))==len(p)
def fit(frame,formula,lags=12):
 model=smf.ols(formula,data=frame,missing='drop')
 used=frame.loc[model.data.row_labels]
 if not consecutive(used,'M'):
  groups=(used.index.to_series().diff().dt.days > 32).cumsum()
  used=used.loc[groups==groups.value_counts().idxmax()]
  model=smf.ols(formula,data=used,missing='raise')
 return model.fit(cov_type='HAC',cov_kwds={'maxlags':lags}),used
rows=[]; cum=[]
for k in [6,12,18,24]:
 terms=[f'r{i}' for i in range(k+1)]; formula='hpi_log_growth_yoy ~ '+' + '.join(terms+controls)
 m,u=fit(common,formula,12)
 for h in range(k+1):
  ix=terms[:h+1]; b=float(m.params[ix].sum()); se=float(np.sqrt(m.cov_params().loc[ix,ix].to_numpy().sum()))
  cum.append(dict(window=k,month=h,estimate=b,ci_low=b-1.96*se,ci_high=b+1.96*se,n=len(u)))
 rows.append(dict(specification=f'lag_{k}',estimate=b,ci_low=b-1.96*se,ci_high=b+1.96*se,n=len(u),start=str(u.index.min().date()),end=str(u.index.max().date()),outcome='yoy HPI growth',rate='federal funds change',note='sum of direct lag coefficients; not dynamic multiplier'))
pd.DataFrame(cum).to_csv(O/'common_sample_cumulative.csv',index=False)
fig,ax=plt.subplots(figsize=(9,5))
for k,g in pd.DataFrame(cum).groupby('window'):
 ax.plot(g.month,g.estimate,label=f'{k} months')
 if k==12: ax.fill_between(g.month,g.ci_low,g.ci_high,alpha=.15)
ax.axhline(0,color='black',lw=.7);ax.set(xlabel='Months after rate change',ylabel='Sum of direct coefficients',title='Cumulative direct lag coefficients (common sample)');ax.legend(title='Window; band: 12m');fig.tight_layout();fig.savefig(O/'common_sample_cumulative.png',dpi=180);plt.close(fig)
base='hpi_log_growth_yoy ~ d_FEDFUNDS + yoy_CPIAUCSL + d_UNRATE + yoy_PAYEMS + lag_yoy'
specs=[('baseline',base,d,'d_FEDFUNDS'),('treasury','hpi_log_growth_yoy ~ d_GS10 + yoy_CPIAUCSL + d_UNRATE + yoy_PAYEMS + lag_yoy',d,'d_GS10'),('monthly_growth','hpi_log_growth_mom ~ d_FEDFUNDS + yoy_CPIAUCSL + d_UNRATE + yoy_PAYEMS + lag_mom',d,'d_FEDFUNDS'),('pre_covid',base,d.loc[:'2020-02-01'],'d_FEDFUNDS'),('from_2000',base,d.loc['2000-01-01':],'d_FEDFUNDS'),('fewer_controls','hpi_log_growth_yoy ~ d_FEDFUNDS + lag_yoy',d,'d_FEDFUNDS')]
for name,formula,df,term in specs:
 m,u=fit(df,formula); lo,hi=m.conf_int().loc[term];rows.append(dict(specification=name,estimate=float(m.params[term]),ci_low=float(lo),ci_high=float(hi),n=len(u),start=str(u.index.min().date()),end=str(u.index.max().date()),outcome='monthly HPI growth' if name=='monthly_growth' else 'yoy HPI growth',rate='Treasury yield change' if name=='treasury' else 'federal funds change',note='HAC 12 months'))
pd.DataFrame(rows).to_csv(O/'robustness_comparison.csv',index=False)
bm,bu=fit(d,base)
diag={'baseline_sample':{'start':str(bu.index.min().date()),'end':str(bu.index.max().date()),'n':len(bu)},'breusch_pagan_p':float(het_breuschpagan(bm.resid,bm.model.exog)[1]),'ljung_box_12_p':float(acorr_ljungbox(bm.resid,lags=[12],return_df=True).lb_pvalue.iloc[0]),'adf':{}}
for col in ['hpi_log_growth_yoy','hpi_log_growth_mom','d_FEDFUNDS','yoy_CPIAUCSL','d_UNRATE','yoy_PAYEMS']:
 x=d[col].dropna(); diag['adf'][col]={'n':len(x),'p_value':float(adfuller(x,autolag='AIC')[1]),'note':'unit-root null; descriptive diagnostic, not proof of stationarity'}
(O/'research_diagnostics.json').write_text(json.dumps(diag,indent=2)+'\n')
# Quarter fixed effects removed exactly by subtracting Arizona in each quarter.
p=pd.read_csv(D/'state_panel_long.csv');p['period']=pd.PeriodIndex(p.quarter,freq='Q');p=p.sort_values(['state','period']);p['lag_hpi']=p.groupby('state').hpi_log_growth.shift(1);p['drate']=p.groupby('state').FEDFUNDS.diff();p=p[p.period>=pd.Period('1987Q1')]
wide=p.pivot(index='period',columns='state',values='hpi_log_growth');lag=p.pivot(index='period',columns='state',values='lag_hpi');rates=p.drop_duplicates('period').set_index('period').drate
states=['CA','FL','IL','NY','OH','TX']; idx=wide.dropna().index.intersection(lag.dropna().index).intersection(rates.dropna().index); idx=idx.sort_values()
assert len(pd.period_range(idx.min(),idx.max(),freq='Q'))==len(idx)
# Estimate six equations jointly with common lag coefficient; quarter cluster HAC
# on time-series scores accounts for common shocks and serial dependence.
Y=[];X=[]
for q in idx:
 for s in states:
  Y.append(wide.loc[q,s]-wide.loc[q,'AZ']);X.append([int(s==t) for t in states]+[rates.loc[q]*int(s==t) for t in states]+[lag.loc[q,s]-lag.loc[q,'AZ']])
Y=np.array(Y);X=np.array(X);res=sm.OLS(Y,X).fit(); bread=np.linalg.inv(X.T@X); score=(X*res.resid[:,None]).reshape(len(idx),6,-1).sum(axis=1); meat=score.T@score
for l in range(1,5):
 gamma=score[l:].T@score[:-l];meat+=(1-l/5)*(gamma+gamma.T)
cov=bread@meat@bread; se=np.sqrt(np.maximum(np.diag(cov),0)); slopes=[]
for j,s in enumerate(states):
 b=res.params[6+j]; v=se[6+j];slopes.append({'state':s,'reference':'AZ','difference_log_growth_per_rate_pp':b,'ci_low':b-1.96*v,'ci_high':b+1.96*v})
sub=res.params[6:12]; V=cov[6:12,6:12]; rank=int(np.linalg.matrix_rank(V)); stat=float(sub@np.linalg.pinv(V)@sub); joint={'chi2':stat,'df':rank,'p_value':float(chi2.sf(stat,rank)),'quarters':len(idx),'first':str(idx.min()),'last':str(idx.max()),'method':'Quarter-level HAC score covariance, Bartlett bandwidth 4; asymptotic over quarters, 7 states fixed','note':'Relative differences only; no common absolute rate effect identified. Common lag coefficient imposed. Inference conditional on model; assess sensitivity to bandwidth and specification.'}
pd.DataFrame(slopes).to_csv(O/'state_relative_effects.csv',index=False);(O/'state_joint_test.json').write_text(json.dumps(joint,indent=2)+'\n')
fig,ax=plt.subplots(figsize=(8,4.8)); a=pd.DataFrame(slopes); ax.errorbar(a.state,a.difference_log_growth_per_rate_pp,yerr=[a.difference_log_growth_per_rate_pp-a.ci_low,a.ci_high-a.difference_log_growth_per_rate_pp],fmt='o',capsize=4);ax.axhline(0,color='black',lw=.7);ax.set(title='Rate association relative to Arizona',xlabel='State',ylabel='Difference in quarterly HPI log growth per rate pp');fig.tight_layout();fig.savefig(O/'state_relative_effects.png',dpi=180);plt.close(fig)
print('ROBUSTNESS\n',pd.DataFrame(rows).to_string(index=False));print('JOINT\n',joint);print('DIAGNOSTICS\n',diag)
