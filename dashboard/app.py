from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
import pandas as pd
import numpy as np
from src import models as m, storage as db
st.set_page_config(page_title='PotePack Market Intelligence',layout='wide')
st.title('PotePack | Market Intelligence')
mode=st.sidebar.radio('Espacio de trabajo',['demo','empresa'],format_func=lambda x:'Demostración' if x=='demo' else 'Empresarial')
st.caption('Investigación exploratoria · MXN · Los datos faltantes no equivalen a cero')
logo=db.ROOT/'privado/logo.png'
if mode=='empresa' and logo.exists(): st.sidebar.image(str(logo),width=160)
con=db.connect(mode)
nav=st.sidebar.radio('Módulo',['Inicio','Competidores','Mercado e historial','Catálogo propio','Benchmarking','Branding e índice','FODA','Clientes y segmentación','Tendencias','Campañas','Pricing','Accesibilidad','Optimización','Riesgo y CLV','Datos y respaldo'])
market=db.load(con,'mercado'); cat=db.load(con,'catalogo')
def edit(table):
    df=db.load(con,table)
    st.caption('Añade, modifica o elimina filas; pulsa Guardar para conservar los cambios. Para historial, añade una fila con nuevo ID y fecha.')
    # String columns are editable even when the seed table is empty.
    for c in df.columns:
        if df[c].isna().all(): df[c]=df[c].astype('object')
    edited=st.data_editor(df,num_rows='dynamic',key=mode+table,use_container_width=True)
    if st.button('Guardar cambios',key='save'+table):
        try: db.save(con,table,edited); st.success('Guardado'); st.rerun()
        except Exception as e: st.error(str(e))
    st.download_button('Exportar CSV',df.to_csv(index=False).encode('utf-8-sig'),table+'.csv',key='exp'+table)
    upload=st.file_uploader('Importar CSV con las mismas columnas (reemplaza tabla)',type='csv',key='up'+table)
    if upload and st.checkbox('Confirmo reemplazo de esta tabla',key='confirm'+table) and st.button('Importar',key='imp'+table):
        try: db.save(con,table,pd.read_csv(upload)); st.rerun()
        except Exception as e: st.error(str(e))
def num(label,value=0.,min_value=0.,key=None): return st.number_input(label,min_value=min_value,value=value,key=key)
def show(d): st.dataframe(pd.DataFrame([d]),use_container_width=True)
if nav=='Inicio':
    a,b,c,d=st.columns(4); a.metric('Empresas con observaciones',market.empresa.nunique()); b.metric('Observaciones',len(market)); c.metric('Modelos propios',len(cat)); d.metric('Unitarios preliminares',pd.to_numeric(market.precio_unitario_preliminar_mxn,errors='coerce').notna().sum())
    st.bar_chart(market.groupby('empresa').size()); st.dataframe(market.estado_auditoria.value_counts().rename('registros')); st.info('La base externa es una muestra intencional, no un censo. La auditoría previa no verificó cada ficha. No hay ventas históricas propias incluidas.')
elif nav=='Competidores': edit('competidores')
elif nav=='Mercado e historial': edit('mercado')
elif nav=='Catálogo propio': edit('catalogo')
elif nav=='Benchmarking':
    st.warning('Selecciona únicamente observaciones comparables. Los registros preliminares no acreditan equivalencia, IVA, accesorios ni envío.')
    valid=market.copy(); valid['precio']=pd.to_numeric(valid.precio_unitario_preliminar_mxn,errors='coerce'); valid=valid.dropna(subset=['precio'])
    opts=valid.id_observacion.astype(str).tolist(); ids=st.multiselect('Observaciones elegidas manualmente',opts,format_func=lambda i: i+' | '+str(valid.loc[valid.id_observacion.astype(str)==i,'producto'].iloc[0]))
    sel=valid[valid.id_observacion.astype(str).isin(ids)]; st.dataframe(sel)
    if len(sel):
        # One median per firm avoids weighting a firm by the size of its catalogue.
        med=sel.groupby('empresa').precio.median(); show(m.stats(med)); st.bar_chart(med)
        p=num('Precio propio unitario en base fiscal comparable',27.); st.metric('Índice exploratorio de precio',round(p/med.median()*100,2) if med.median()>0 else 'No calculable')
elif nav=='Branding e índice':
    st.caption('Escala 0–100. Registra evidencia y fecha. Vacío = desconocido. Índice parcial con cobertura explícita.')
    edit('branding'); df=db.load(con,'branding'); cols=['afinidad','similitud','accesibilidad','branding','digital','logistica']; w=[num('Peso '+c,float(v),key='w'+c) for c,v in zip(cols,[25,25,20,10,10,10])]; rows=[]
    for _,r in df.iterrows():
        try:
            score,cov=m.weighted(pd.to_numeric(r[cols],errors='coerce'),w); rows.append(dict(empresa=r.empresa,indice=score,cobertura=cov,completo=cov>=.999999))
        except ValueError as e: st.error(f'{r.empresa}: {e}')
    st.dataframe(pd.DataFrame(rows))
elif nav=='FODA': edit('foda')
elif nav=='Clientes y segmentación':
    st.caption('Usa identificadores seudonimizados, no nombres ni teléfonos. Segmentos definidos por el usuario; no clustering validado.')
    edit('clientes'); df=db.load(con,'clientes');
    if len(df): st.dataframe(df.groupby('segmento').id_cliente.nunique().rename('clientes únicos'))
elif nav=='Tendencias':
    edit('tendencias'); df=db.load(con,'tendencias')
    if len(df):
        df['fecha']=pd.to_datetime(df.fecha,errors='coerce'); df['valor']=pd.to_numeric(df.valor,errors='coerce'); st.line_chart(df.dropna(subset=['fecha','valor']).pivot_table(index='fecha',columns='serie',values='valor',aggfunc='mean'))
elif nav=='Campañas':
    st.caption('Importes sin IVA. Ingreso y contribución atribuibles bajo un criterio consistente. Ratios sin denominador son no calculables.')
    edit('campanas'); df=db.load(con,'campanas'); rows=[]
    for _,r in df.iterrows():
        try:
            x=[float(r[k]) for k in ['gasto','ingreso_neto','clientes_nuevos','pedidos','sesiones','contribucion_antes_publicidad']]
            if not np.isfinite(x).all(): continue
            rows.append(dict(campana=r.campana,**m.metrics(*x)))
        except (TypeError,ValueError): continue
    st.dataframe(pd.DataFrame(rows))
elif nav=='Pricing':
    st.caption('Escenario, no altera precios del catálogo. Importes sin IVA.')
    p=num('Precio',27.); c=num('Costo variable completo',12.); d=st.slider('Descuento %',0,99,10)/100; q=num('Piezas',100); show(m.pricing(p,c,d,q))
elif nav=='Accesibilidad':
    st.caption('Escenario con envío y accesorios explícitos. No presupone políticas comerciales reales.')
    p=num('Precio unitario con IVA',27.); q=num('Mínimo',10); mult=num('Múltiplo',10); e=num('Envío',150.); a=num('Accesorio por pieza',0.)
    try: st.metric('Desembolso mínimo',f'${m.entry_cost(p,q,mult,e,a):,.2f}')
    except ValueError as ex: st.error(str(ex))
elif nav=='Optimización':
    st.caption('Hipótesis de contribución neta incremental por peso publicitario; modelo lineal sin rendimientos decrecientes.')
    budget=num('Presupuesto',5000.); channels=['Instagram','Google','Otros']; returns=[]; caps=[]
    for i,k in enumerate(channels): returns.append(st.number_input('Retorno neto por peso '+k,value=float(.4+i*.1))); caps.append(num('Límite '+k,3000.))
    x,y=m.allocate(budget,returns,caps); st.dataframe(pd.DataFrame({'canal':channels,'asignacion':x})); st.metric('Contribución incremental hipotética',round(y,2))
elif nav=='Riesgo y CLV':
    st.caption('Simulación binomial de conversiones independientes, parámetros hipotéticos, semilla reproducible.')
    clicks=num('Clics',1000); prob=st.slider('Conversión %',0.,100.,2.)/100; contribution=num('Contribución por pedido',150.); spend=num('Gasto de campaña',3000.); profit,out=m.simulate(clicks,prob,contribution,spend); show(out); hist,bins=np.histogram(profit,bins=25); st.bar_chart(pd.Series(hist,index=np.round(bins[:-1],2)))
    st.subheader('Valor presente de contribución por cliente'); retention=st.slider('Retención mensual',0.,1.,.8); rate=num('Tasa de descuento mensual %',1.)/100; months=num('Meses',12); st.metric('CLV antes de CAC',round(m.clv(contribution,retention,rate,months),2))
else:
    st.caption('Respaldo local independiente por modo. No publiques archivos de local/ ni privado/.')
    path=db.ROOT/'local'/(mode+'.sqlite'); st.download_button('Descargar base SQLite',path.read_bytes(),path.name)
    if mode=='demo' and st.checkbox('Confirmo eliminar todos los cambios de demostración') and st.button('Restablecer demostración'):
        con.close(); path.unlink(); st.rerun()
con.close()
