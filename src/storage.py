"""Persistencia local: una base por modo, edición transaccional de tablas."""
from pathlib import Path
import sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
TABLES={'mercado':'mercado.csv','catalogo':'catalogo.csv','competidores':'competidores.csv','branding':'branding.csv','campanas':'campanas.csv','tendencias':'tendencias.csv','foda':'foda.csv','clientes':'clientes.csv'}
def connect(mode):
    if mode not in ('demo','empresa'): raise ValueError('Modo inválido')
    folder=ROOT/'local'; folder.mkdir(exist_ok=True)
    con=sqlite3.connect(folder/(mode+'.sqlite'))
    for table,filename in TABLES.items():
        if not con.execute('SELECT 1 FROM sqlite_master WHERE type=? AND name=?',('table',table)).fetchone():
            private=ROOT/'privado'/filename
            source=private if mode=='empresa' and private.exists() else ROOT/'data'/filename
            df=pd.read_csv(source)
            if mode=='empresa' and table not in ('mercado','competidores') and not private.exists(): df=df.iloc[:0]
            df.to_sql(table,con,index=False)
    return con

def load(con,table):
    if table not in TABLES: raise ValueError('Tabla inválida')
    return pd.read_sql_query('SELECT * FROM '+table,con)

def save(con,table,df):
    if table not in TABLES: raise ValueError('Tabla inválida')
    if list(df.columns)!=list(load(con,table).columns): raise ValueError('Columnas incompatibles')
    idcol={'mercado':'id_observacion','catalogo':'sku','competidores':'empresa'}.get(table)
    if idcol and (df[idcol].isna().any() or df[idcol].astype(str).str.strip().eq('').any() or df[idcol].duplicated().any()): raise ValueError('Identificadores vacíos o duplicados')
    df.to_sql(table,con,index=False,if_exists='replace')
