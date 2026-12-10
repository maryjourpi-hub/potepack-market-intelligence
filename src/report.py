from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def run():
    x=pd.read_csv(ROOT/'data/mercado.csv'); out=x.estado_auditoria.value_counts().rename_axis('estado').reset_index(name='registros'); out.to_csv(ROOT/'results/calidad.csv',index=False); print(out.to_string(index=False))
if __name__=='__main__': run()
