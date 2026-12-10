"""Modelos comerciales independientes de la interfaz."""
import math
import numpy as np
import pandas as pd
from scipy.optimize import linprog

def unit_price(price, pieces):
    if not math.isfinite(price) or not math.isfinite(pieces) or price < 0 or pieces <= 0 or pieces != int(pieces): raise ValueError('Precio o cantidad inválidos')
    return price/pieces

def entry_cost(price, minimum, multiple, shipping, accessory=0):
    if min(price,shipping,accessory)<0 or minimum<1 or multiple<1: raise ValueError('Datos inválidos')
    return math.ceil(minimum/multiple)*multiple*(price+accessory)+shipping

def weighted(scores, weights):
    s=np.asarray(scores,dtype=float); w=np.asarray(weights,dtype=float)
    if s.shape!=w.shape or np.any(~np.isfinite(w)) or np.any(w<0) or w.sum()<=0 or np.any((s<0)|(s>100)): raise ValueError('Puntuaciones o pesos inválidos')
    valid=np.isfinite(s); coverage=w[valid].sum()/w.sum()
    return (float(np.dot(s[valid],w[valid])/w[valid].sum()) if coverage else None, float(coverage))

def stats(values):
    x=pd.Series(values,dtype=float).dropna(); x=x[np.isfinite(x)]
    if x.empty:return {}
    q=x.quantile([.25,.5,.75]); sd=x.std() if len(x)>1 else np.nan
    return dict(n=len(x),media=x.mean(),mediana=q.loc[.5],desviacion=sd,varianza=sd**2,cv=sd/x.mean() if x.mean()!=0 else np.nan,q1=q.loc[.25],q3=q.loc[.75],iqr=q.loc[.75]-q.loc[.25])

def pricing(price,cost,discount,units):
    if min(price,cost,units)<0 or not 0<=discount<1: raise ValueError('Parámetros inválidos')
    p=price*(1-discount); m=p-cost
    return dict(precio=p,contribucion=m, margen=m/p if p else None,total=m*units,descuento_maximo=1-cost/price if price else None)

def metrics(spend,revenue,new_customers,orders,sessions,contribution):
    if min(spend,revenue,new_customers,orders,sessions)<0: raise ValueError('Datos negativos')
    return dict(CAC=spend/new_customers if new_customers else None,ROAS=revenue/spend if spend else None,conversion=orders/sessions if sessions else None,ticket=revenue/orders if orders else None,resultado=contribution-spend)

def clv(contribution, retention, rate, months):
    if not 0<=retention<=1 or rate<=-1 or months<1: raise ValueError('Parámetros inválidos')
    return sum(contribution*retention**(t-1)/(1+rate)**t for t in range(1,months+1))

def allocate(budget,returns,caps):
    r=np.asarray(returns,float); c=np.asarray(caps,float)
    if budget<0 or np.any(c<0) or r.shape!=c.shape or not len(r): raise ValueError('Parámetros inválidos')
    out=linprog(-r,A_ub=[np.ones(len(r))],b_ub=[budget],bounds=[(0,x) for x in c],method='highs')
    if not out.success: raise ValueError(out.message)
    return out.x,float(np.dot(r,out.x))

def simulate(clicks,prob,contribution,spend,n=5000,seed=42):
    if clicks<0 or not 0<=prob<=1 or spend<0 or n<1: raise ValueError('Parámetros inválidos')
    profit=np.random.default_rng(seed).binomial(clicks,prob,n)*contribution-spend
    loss=-profit; k=max(1,math.ceil(.05*n)); tail=np.sort(loss)[-k:]
    return profit,dict(media=float(profit.mean()),prob_perdida=float((profit<0).mean()),VaR95=float(np.quantile(loss,.95)),CVaR95=float(tail.mean()))
