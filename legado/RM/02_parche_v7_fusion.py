# Extraído de la bitácora de la sesión (2026-06-09T15:13:32.759Z)
import pandas as pd, json

df = pd.read_csv('/home/claude/sedes_v7.csv')

# Fusionar las dos entradas de República 239 UNAB
mask1 = (df['cod_inst']==20) & (df['nomb_sede']=='Rep. 239 - Fac. Medicina/Enfermería')
mask2 = (df['cod_inst']==20) & (df['nomb_sede']=='Rep. 239 - Edificio Principal')

mat_total = df[mask1]['matricula_total'].sum() + df[mask2]['matricula_total'].sum()
df.loc[mask1, 'matricula_total'] = mat_total
df.loc[mask1, 'nomb_sede'] = 'Rep. 239 - Fac. Medicina/Enfermería/Principal'
df = df[~mask2].reset_index(drop=True)

print(f"Total sedes: {len(df)} | Matrícula: {df['matricula_total'].sum():,}")
print("\nUNAB final:")
print(df[df['cod_inst']==20][['nomb_sede','comuna_sede','matricula_total','lat','lon']].to_string(index=False))

df.to_csv('/home/claude/sedes_v7.csv', index=False)

# Reconstruir GeoJSON
features=[
    {"type":"Feature",
     "geometry":{"type":"Point","coordinates":[float(r['lon']),float(r['lat'])]},
     "properties":{"cod_inst":int(r['cod_inst']),"nomb_inst":r['nomb_inst'],
        "tipo_inst":r['tipo_inst_1'],"cod_sede":int(r['cod_sede']),
        "nomb_sede":r['nomb_sede'],"comuna":r['comuna_sede'],
        "matricula_2025":int(r['matricula_total']),"direccion":r['direccion'],
        "n_puntos_geo":int(r['n_puntos_geo'])}}
    for _,r in df.iterrows()
]
with open('/home/claude/sedes_v7.geojson','w',encoding='utf-8') as f:
    json.dump({"type":"FeatureCollection","features":features},f,ensure_ascii=False,indent=2)
print(f"✓ GeoJSON: {len(features)} features")
