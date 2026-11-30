# Extraído de la bitácora de la sesión (2026-06-09T15:18:33.126Z)
import pandas as pd, json

df = pd.read_csv('/home/claude/sedes_v7.csv')

# Remover las 4 entradas UCh antiguas
df = df[df['cod_inst'] != 70].copy()

# Agregar las 6 nuevas
uch_nuevas = [
    (70,"UNIVERSIDAD DE CHILE","Universidades",1,"Campus Andrés Bello",    "SANTIAGO",      "Av. Diagonal Paraguay 265, Santiago",           -33.441383,-70.639942, 5, 7757),
    (70,"UNIVERSIDAD DE CHILE","Universidades",1,"Campus Beauchef",         "SANTIAGO",      "Av. Beauchef 850, Santiago",                    -33.456842,-70.663587,21, 5892),
    (70,"UNIVERSIDAD DE CHILE","Universidades",1,"Campus Andrés Bello - FEN","PROVIDENCIA",  "Av. Andrés Bello 2365, Providencia",            -33.418611,-70.608451, 4, 3767),
    (70,"UNIVERSIDAD DE CHILE","Universidades",1,"Campus Juan Gómez Millas","ÑUÑOA",         "Av. Capitán Ignacio Carrera Pinto 1025, Ñuñoa", -33.464348,-70.595034, 7, 5725),
    (70,"UNIVERSIDAD DE CHILE","Universidades",1,"Campus Dra. Eloísa Díaz", "INDEPENDENCIA", "Av. Independencia 1027, Independencia",         -33.421157,-70.653530, 7, 8230),
    (70,"UNIVERSIDAD DE CHILE","Universidades",1,"Campus Sur",              "LA PINTANA",    "Av. Santa Rosa 11315, La Pintana",               -33.572867,-70.631360, 3, 2477),
]
nuevas_df = pd.DataFrame(uch_nuevas, columns=[
    'cod_inst','nomb_inst','tipo_inst_1','cod_sede','nomb_sede','comuna_sede',
    'direccion','lat','lon','n_puntos_geo','matricula_total'])

df = pd.concat([df, nuevas_df], ignore_index=True)
df = df.sort_values('matricula_total', ascending=False).reset_index(drop=True)

print(f"Total sedes: {len(df)} | Matrícula: {df['matricula_total'].sum():,}")
print(f"\nUCH:")
print(df[df['cod_inst']==70][['nomb_sede','comuna_sede','matricula_total','lat','lon']].to_string(index=False))

df.to_csv('/home/claude/sedes_v7.csv', index=False)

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
