# Extraído de la bitácora de la sesión (2026-06-09T19:45:05.701Z)
import pandas as pd, json

df = pd.read_csv('/home/claude/sedes_final.csv')

# Remover las filas UCh existentes (4-6 campus anteriores)
df = df[df['cod_inst'] != 70].copy()

# Agregar las 8 filas correctas
uch_rows = [
    # (nomb_sede, direccion, comuna, lat, lon, n_pts, matricula)
    ("Campus Beauchef",         "Av. Beauchef 850, Santiago",                    "SANTIAGO",      -33.456842,-70.663587, 21, 5877),
    ("Campus Andrés Bello",     "Av. Diagonal Paraguay 265, Santiago",            "SANTIAGO",      -33.441341,-70.638623,  7, 2954),
    ("Casa Central",            "Av. Libertador B. O'Higgins 1058, Santiago",     "SANTIAGO",      -33.438929,-70.657859,  4,  554),
    ("Campus Derecho",          "Pío Nono 1, Providencia",                        "PROVIDENCIA",   -33.435270,-70.633999,  3, 2838),
    ("Campus FEN",              "Av. Andrés Bello 2365, Providencia",             "PROVIDENCIA",   -33.418611,-70.608451,  4, 4376),
    ("Campus Juan Gómez Millas","Av. Capitán Ignacio Carrera Pinto 1025, Ñuñoa",  "ÑUÑOA",         -33.464348,-70.595034,  7, 6623),
    ("Campus Dra. Eloísa Díaz", "Av. Independencia 1027, Independencia",          "INDEPENDENCIA", -33.421157,-70.653530,  7, 7915),
    ("Campus Sur",              "Av. Santa Rosa 11315, La Pintana",               "LA PINTANA",    -33.572867,-70.631360,  3, 2711),
]
nuevas = pd.DataFrame([
    dict(cod_inst=70, nomb_inst='UNIVERSIDAD DE CHILE', tipo_inst_1='Universidades',
         cod_sede=1, nomb_sede=nm, comuna_sede=com, direccion=dir_,
         lat=lat, lon=lon, n_puntos_geo=n, matricula_total=mat)
    for nm,dir_,com,lat,lon,n,mat in uch_rows
])
# La matrícula de las sedes UCh se toma de la salida del script 07 (antes estaba escrita a mano)
import json as _j
_m = {v['nomb_sede']: int(v['matricula_total']) for v in _j.load(open('/home/claude/uch_campus_8.json')).values()}
nuevas['matricula_total'] = nuevas['nomb_sede'].map(_m)

df = pd.concat([df, nuevas], ignore_index=True)
df = df.sort_values('matricula_total', ascending=False).reset_index(drop=True)

# Verificar
uch_check = df[df['cod_inst']==70]
print(f"UCh — {len(uch_check)} campus, {uch_check['matricula_total'].sum():,} estudiantes")
print(uch_check[['nomb_sede','comuna_sede','matricula_total','lat','lon']].to_string(index=False))
print(f"\nTotal sedes: {len(df)} | Matrícula: {df['matricula_total'].sum():,}")

df.to_csv('/home/claude/sedes_final.csv', index=False)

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
with open('/home/claude/sedes_final.geojson','w',encoding='utf-8') as f:
    json.dump({"type":"FeatureCollection","features":features},f,ensure_ascii=False,indent=2)
print(f"✓ GeoJSON: {len(features)} features")
