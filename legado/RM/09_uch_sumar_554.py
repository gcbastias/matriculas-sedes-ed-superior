# Extraído de la bitácora de la sesión (2026-06-09T19:46:29.537Z)
import pandas as pd, json

df = pd.read_csv('/home/claude/sedes_final.csv')

# Sumar las 554 de Casa Central a JGM
mask_jgm = (df['cod_inst']==70) & (df['nomb_sede']=='Campus Juan Gómez Millas')
mask_cc  = (df['cod_inst']==70) & (df['nomb_sede']=='Casa Central')

df.loc[mask_jgm, 'matricula_total'] += df.loc[mask_cc, 'matricula_total'].values[0]

# Eliminar Casa Central
df = df[~mask_cc].reset_index(drop=True)
df = df.sort_values('matricula_total', ascending=False).reset_index(drop=True)

# Verificar UCh
uch = df[df['cod_inst']==70]
print(f"UCh — {len(uch)} campus, {uch['matricula_total'].sum():,} estudiantes")
print(uch[['nomb_sede','comuna_sede','matricula_total','lat','lon']].to_string(index=False))
print(f"\nTotal sedes: {len(df)} | Matrícula total: {df['matricula_total'].sum():,}")

# Guardar CSV/GeoJSON completo
df.to_csv('/home/claude/sedes_final.csv', index=False)
features_all=[
    {"type":"Feature",
     "geometry":{"type":"Point","coordinates":[float(r['lon']),float(r['lat'])]},
     "properties":{"cod_inst":int(r['cod_inst']),"nomb_inst":r['nomb_inst'],
        "tipo_inst":r['tipo_inst_1'],"cod_sede":int(r['cod_sede']),
        "nomb_sede":r['nomb_sede'],"comuna":r['comuna_sede'],
        "matricula_2025":int(r['matricula_total']),"direccion":r['direccion'],
        "n_puntos_geo":int(r['n_puntos_geo'])}}
    for _,r in df.iterrows()
]
with open('/home/claude/sedes_final.geojson','w',encoding='utf-8') as f:
    json.dump({"type":"FeatureCollection","features":features_all},f,ensure_ascii=False,indent=2)

# GeoJSON solo UCh
features_uch = [f for f in features_all if f['properties']['cod_inst']==70]
with open('/home/claude/uch_sedes.geojson','w',encoding='utf-8') as f:
    json.dump({"type":"FeatureCollection","features":features_uch},f,ensure_ascii=False,indent=2)
print(f"\n✓ GeoJSON UCh: {len(features_uch)} campus")
for feat in features_uch:
    p = feat['properties']
    c = feat['geometry']['coordinates']
    print(f"  {p['nomb_sede']:30s} {p['comuna']:15s} {p['matricula_2025']:6,} mat  ({c[1]:.5f}, {c[0]:.5f})")
