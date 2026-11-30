# Extraído de la bitácora de la sesión (2026-06-09T19:48:01.353Z)
import pandas as pd, json
from pyproj import Transformer

# Centroides desde GeoJSON
with open('/mnt/user-data/uploads/Establecimientos_educacion_superior_IDE.geojson') as f:
    gj = json.load(f)
gdf = pd.DataFrame([f['properties'] for f in gj['features']])
gdf['utm_e'] = [f['geometry']['coordinates'][0] for f in gj['features']]
gdf['utm_n'] = [f['geometry']['coordinates'][1] for f in gj['features']]
tr = Transformer.from_crs("EPSG:32719","EPSG:4326",always_xy=True)
lons,lats = tr.transform(gdf['utm_e'].values,gdf['utm_n'].values)
gdf['lon']=lons; gdf['lat']=lats
gdf['COD_INST']=gdf['COD_INST'].astype(int)
gdf['NOMBRE_INM']=gdf['NOMBRE_INM'].fillna('').str.upper()
gdf['DIRECCION']=gdf['DIRECCION'].fillna('').str.upper()
uch_geo = gdf[gdf['COD_INST']==70]

# Centroide Letelier (Compañía 1264): punto del GeoJSON
pt_let = uch_geo[uch_geo['DIRECCION'].str.contains('COMPA')]
lat_let = round(pt_let['lat'].mean(),6) if len(pt_let) else -33.43917
lon_let = round(pt_let['lon'].mean(),6) if len(pt_let) else -70.65473

# Centroide Pedro de la Barra (Morandé 750)
pt_ped = uch_geo[uch_geo['DIRECCION'].str.contains('MORANDE')]
lat_ped = round(pt_ped['lat'].mean(),6) if len(pt_ped) else -33.43501
lon_ped = round(pt_ped['lon'].mean(),6) if len(pt_ped) else -70.65483

print(f"Letelier (Compañía): ({lat_let}, {lon_let}) — {len(pt_let)} pts")
print(f"Pedro de la Barra (Morandé): ({lat_ped}, {lon_ped}) — {len(pt_ped)} pts")

# Cargar CSV final y actualizar
df = pd.read_csv('/home/claude/sedes_final.csv')

# Quitar las matrículas de artes que estaban en JGM
# JGM actual = 7177 (incluye 1088 de Artes Visuales/Diseño/Teoría que SÍ van a JGM,
# más 434 Letelier y 172 Pedro Barra que hay que sacar)
artes_letelier    = {"DANZA","INTERPRETACION MUSICAL","TEORIA DE LA MUSICA","INGENIERIA EN SONIDO"}
artes_pedro_barra = {"ACTUACION TEATRAL","DISEÑO TEATRAL"}

mat = pd.read_csv("/mnt/user-data/uploads/matriculas_2025_RM.csv", low_memory=False)
uch = mat[mat['cod_inst']==70]
n_let = sum(len(uch[uch['nomb_carrera']==c]) for c in artes_letelier)   # 434
n_ped = sum(len(uch[uch['nomb_carrera']==c]) for c in artes_pedro_barra) # 172

# Actualizar JGM: restar lo que sale
mask_jgm = (df['cod_inst']==70) & (df['nomb_sede']=='Campus Juan Gómez Millas')
df.loc[mask_jgm, 'matricula_total'] -= (n_let + n_ped)

# Agregar las 2 nuevas sedes de Artes
nuevas = pd.DataFrame([
    dict(cod_inst=70, nomb_inst='UNIVERSIDAD DE CHILE', tipo_inst_1='Universidades',
         cod_sede=1, nomb_sede='Fac. Artes - Sede Letelier',
         comuna_sede='SANTIAGO', direccion='Compañía 1264, Santiago',
         lat=lat_let, lon=lon_let, n_puntos_geo=len(pt_let), matricula_total=n_let),
    dict(cod_inst=70, nomb_inst='UNIVERSIDAD DE CHILE', tipo_inst_1='Universidades',
         cod_sede=1, nomb_sede='Fac. Artes - Sede Pedro de la Barra',
         comuna_sede='SANTIAGO', direccion='Morandé 750, Santiago',
         lat=lat_ped, lon=lon_ped, n_puntos_geo=len(pt_ped), matricula_total=n_ped),
])

df = pd.concat([df, nuevas], ignore_index=True)
df = df.sort_values('matricula_total', ascending=False).reset_index(drop=True)

# Verificar UCh completa
uch_df = df[df['cod_inst']==70]
print(f"\nUCh — {len(uch_df)} campus, {uch_df['matricula_total'].sum():,} estudiantes")
print(uch_df[['nomb_sede','comuna_sede','matricula_total','lat','lon']].to_string(index=False))
print(f"\nTotal sedes: {len(df)} | Matrícula: {df['matricula_total'].sum():,}")

# Guardar
df.to_csv('/home/claude/sedes_final.csv', index=False)

# GeoJSON completo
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

print(f"\n✓ GeoJSON completo: {len(features_all)} features")
print(f"✓ GeoJSON UCh: {len(features_uch)} campus")
