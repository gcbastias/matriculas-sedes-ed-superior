"""Compara la salida del pipeline (sin reglas de campus ni correcciones) con la capa final validada de la RM.
Esperado: (a) total base = 520.588; (b) las instituciones con riesgo multicampus detectadas incluyen las 8
desagregadas a mano (UCh, UDP, UNAB, USS, UST, UFT, UCSH, IP Los Leones); (c) las diferencias por institución
corresponden a exclusiones/fusiones documentadas."""
import pandas as pd, geopandas as gpd, sys
from pathlib import Path
B = Path(__file__).resolve().parents[2]
ref = gpd.read_file(sys.argv[1]) if len(sys.argv) > 1 else None
base = pd.read_csv(B / 'salidas/RM/1_matricula_por_sede.csv')
riesgo = pd.read_csv(B / 'salidas/RM/1_instituciones_con_riesgo_multicampus.csv')
manual = {70: 'UCh', 3: 'UDP', 20: 'UNAB', 39: 'USS', 13: 'UST', 2: 'UFT', 42: 'UCSH', 155: 'IP Los Leones'}
det = set(riesgo.cod_inst)
print('desagregadas a mano detectadas por el pipeline:', {v: (k in det) for k, v in manual.items()})
print('otras instituciones marcadas con riesgo (revisar si realmente tienen varios campus):', sorted(det - set(manual)))
if ref is not None:
    a = base.groupby('nomb_inst').matricula.sum()
    b = ref.groupby('inst').matricula.sum()
    d = (a.sub(b, fill_value=0)).loc[lambda s: s != 0].sort_values()
    print(f'\nDiferencias base - capa final por institución (n={len(d)}; suma={int(d.sum()):,}):')
    print(d.to_string())
