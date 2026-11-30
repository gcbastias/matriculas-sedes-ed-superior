# Extraído de la bitácora de la sesión (2026-06-09T15:23:05.838Z)
import pandas as pd, json, numpy as np
from pyproj import Transformer
from collections import defaultdict

# ── GeoJSON ────────────────────────────────────────────────────────────────────
with open('/mnt/user-data/uploads/Establecimientos_educacion_superior_IDE.geojson') as f:
    gj = json.load(f)
gdf = pd.DataFrame([f['properties'] for f in gj['features']])
gdf['utm_e'] = [f['geometry']['coordinates'][0] for f in gj['features']]
gdf['utm_n'] = [f['geometry']['coordinates'][1] for f in gj['features']]
tr = Transformer.from_crs("EPSG:32719","EPSG:4326",always_xy=True)
lons,lats = tr.transform(gdf['utm_e'].values,gdf['utm_n'].values)
gdf['lon']=lons; gdf['lat']=lats
gdf['COD_INST']=gdf['COD_INST'].astype(int)
gdf['NOMBRE_INM']=gdf['NOMBRE_INM'].fillna('').astype(str).str.upper()
gdf['COMUNA']=gdf['COMUNA'].fillna('').astype(str).str.upper()
gdf['DIRECCION']=gdf['DIRECCION'].fillna('').astype(str).str.upper()
gdf['NUMERO_DI']=gdf['NUMERO_DI'].fillna(0)

# ── Matrícula ──────────────────────────────────────────────────────────────────
mat = pd.read_csv(
    "/mnt/user-data/uploads/matriculas_2025_RM.csv",
    low_memory=False)
mat = mat[mat['cod_inst'] != 54]
mat = mat[~mat['nomb_inst'].str.contains('CONVENIO', na=False)]

def g(cod, kw_nombre=None, kw_dir=None, comuna=None):
    """Obtener centroide de puntos GeoJSON filtrados."""
    pts = gdf[gdf['COD_INST']==cod]
    if kw_nombre: pts = pts[pts['NOMBRE_INM'].str.contains(kw_nombre.upper())]
    if kw_dir:    pts = pts[pts['DIRECCION'].str.contains(kw_dir.upper())]
    if comuna:    pts = pts[pts['COMUNA']==comuna.upper()]
    if len(pts)==0: return None, None, 0
    return round(pts['lat'].mean(),6), round(pts['lon'].mean(),6), len(pts)

# ══════════════════════════════════════════════════════════════════════════════
# TABLA DE COORDENADAS CORRECTAS POR SEDE
# (cod_inst, cod_sede) → (lat, lon, n_pts_fuente)
# ══════════════════════════════════════════════════════════════════════════════
COORDS = {}

# ── PUC (86) — 4 sedes bien diferenciadas en GeoJSON ──────────────────────────
COORDS[(86,5)] = g(86, 'SAN JOAQUIN')      # Campus San Joaquín, Macul
COORDS[(86,1)] = g(86, 'CASA CENTRAL')     # Casa Central, Santiago
COORDS[(86,4)] = g(86, 'LO CONTADOR')      # Lo Contador, Providencia
COORDS[(86,3)] = g(86, 'ORIENTE')          # Campus Oriente, Providencia

# ── USACH (71) — campus único Estación Central ────────────────────────────────
pts_usach = gdf[(gdf['COD_INST']==71) & (gdf['COMUNA']=='ESTACIÓN CENTRAL')]
if len(pts_usach)==0:
    pts_usach = gdf[(gdf['COD_INST']==71) & gdf['COMUNA'].str.contains('ESTACI')]
lat_u, lon_u = round(pts_usach['lat'].mean(),6), round(pts_usach['lon'].mean(),6)
COORDS[(71,1)] = (lat_u, lon_u, len(pts_usach))

# ── UNAB (20) — sedes desde GeoJSON por campus ────────────────────────────────
COORDS[(20,'REP')] = g(20, 'REPUBLICA', None, 'SANTIAGO')
COORDS[(20,'AV')]  = g(20, 'ANTONIO VARAS')
COORDS[(20,'BEL')] = g(20, 'BELLAVISTA')
COORDS[(20,'LL')]  = g(20, 'LOS LEONES')
COORDS[(20,'CRE')] = g(20, 'CREATIVO')
COORDS[(20,'CAS')] = g(20, 'CASONA')

# ── U Autónoma (31) — 2 campus ────────────────────────────────────────────────
COORDS[(31,4)] = g(31, None, None, 'PROVIDENCIA')   # Campus Providencia
COORDS[(31,3)] = g(31, None, None, 'SAN MIGUEL')    # Campus El Llano

# ── UDD (45) — 2 sedes ────────────────────────────────────────────────────────
# Sede SC Apoquindo (Av. Plaza 680): puntos RESB
COORDS[(45,4)] = g(45, 'RESB')
# Sede Las Condes vieja (Medicina, etc.) misma dirección aproximada
COORDS[(45,2)] = g(45, 'FACULTAD DE MEDICINA')

# ── IP INACAP (100) — 8 sedes ─────────────────────────────────────────────────
COORDS[(100,13)] = g(100, 'MAIPU')
COORDS[(100,20)] = g(100, 'RENCA')
COORDS[(100,38)] = g(100, 'SANTIAGO SUR')
COORDS[(100,19)] = g(100, 'APOQUINDO')
COORDS[(100,34)] = g(100, 'SANTIAGO CENTRO')
COORDS[(100,40)] = g(100, 'PUENTE ALTO')
COORDS[(100,42)] = (None,None,0)  # La Granja no está en GeoJSON → usar manual
COORDS[(100,39)] = g(100, 'ÑUÑOA')

# ── CFT INACAP (430) — mismas sedes ───────────────────────────────────────────
for cs,kw in [(12,'MAIPU'),(15,'SANTIAGO CENTRO'),(36,'SANTIAGO SUR'),(37,'PUENTE ALTO'),
              (10,'RENCA'),(39,'ÑUÑOA'),(14,'APOQUINDO')]:
    COORDS[(430,cs)] = g(430, kw)
COORDS[(430,34)] = (None,None,0)  # La Granja

# ── IP AIEP (143) — 7 sedes ───────────────────────────────────────────────────
COORDS[(143,26)] = g(143, 'BELLAVISTA')
COORDS[(143,15)] = g(143, 'BARRIO UNIVERSITARIO')
COORDS[(143,23)] = g(143, 'SAN JOAQUIN')
COORDS[(143,29)] = g(143, 'MAIPU')
COORDS[(143,27)] = g(143, 'SANTIAGO NORTE')
COORDS[(143,30)] = g(143, 'SAN BERNADO')
COORDS[(143,7)]  = g(143, 'PROVIDENCIA')

# ── CFT Santo Tomás (260) — 3 sedes ──────────────────────────────────────────
# Santiago → Manuel Rodríguez Sur 159
pts_st_stgo = gdf[(gdf['COD_INST']==260) & (gdf['COMUNA']=='SANTIAGO')]
COORDS[(260,21)] = (round(pts_st_stgo['lat'].mean(),6), round(pts_st_stgo['lon'].mean(),6), len(pts_st_stgo))
# Puente Alto
pts_st_pa = gdf[(gdf['COD_INST']==260) & (gdf['COMUNA']=='PUENTE ALTO')]
COORDS[(260,47)] = (round(pts_st_pa['lat'].mean(),6), round(pts_st_pa['lon'].mean(),6), len(pts_st_pa))
# San Joaquín
pts_st_sj = gdf[(gdf['COD_INST']==260) & (gdf['COMUNA']=='SAN JOAQUÍN')]
COORDS[(260,50)] = (round(pts_st_sj['lat'].mean(),6), round(pts_st_sj['lon'].mean(),6), len(pts_st_sj))

# ── IP Santo Tomás (116) — 2 sedes ────────────────────────────────────────────
pts_ipt_stgo = gdf[(gdf['COD_INST']==116) & (gdf['COMUNA']=='SANTIAGO')]
COORDS[(116,31)] = (round(pts_ipt_stgo['lat'].mean(),6), round(pts_ipt_stgo['lon'].mean(),6), len(pts_ipt_stgo))
pts_ipt_sj = gdf[(gdf['COD_INST']==116) & (gdf['COMUNA']=='SAN JOAQUÍN')]
COORDS[(116,39)] = (round(pts_ipt_sj['lat'].mean(),6), round(pts_ipt_sj['lon'].mean(),6), len(pts_ipt_sj))

# ── UDLA (19) — 5 sedes ───────────────────────────────────────────────────────
COORDS[(19,1)] = g(19, 'CAMPUS PROVIDENCIA')        # Providencia
COORDS[(19,4)] = g(19, 'CAMPUS SANTIAGO CENTRO')    # Santiago Centro
COORDS[(19,2)] = g(19, 'CAMPUS LA FLORIDA')         # La Florida
COORDS[(19,3)] = g(19, 'CAMPUS MAIPU')              # Maipú
# Melipilla no está en GeoJSON → manual
COORDS[(19,9)] = (-33.6800,-71.2100,0)

# ── UBO (50) — 2 sedes ────────────────────────────────────────────────────────
# Casa Central: Viel 1497
pts_ubo_cc = gdf[(gdf['COD_INST']==50) & (gdf['NOMBRE_INM'].str.contains('CASA CENTRAL'))]
COORDS[(50,1)] = (round(pts_ubo_cc['lat'].mean(),6), round(pts_ubo_cc['lon'].mean(),6), len(pts_ubo_cc))
# Campus Rondizzoni: General Gana + Viel Poniente
pts_ubo_r = gdf[(gdf['COD_INST']==50) & (gdf['NOMBRE_INM'].str.contains('RONDIZZONI|BOULEVARD'))]
COORDS[(50,2)] = (round(pts_ubo_r['lat'].mean(),6), round(pts_ubo_r['lon'].mean(),6), len(pts_ubo_r))

# ── U Central (4) — 2 sedes (mismo barrio pero distintos edificios) ───────────
# Santa Isabel / Lord Cochrane → campus principal
pts_uc = gdf[(gdf['COD_INST']==4)]
lat_uc, lon_uc = round(pts_uc['lat'].mean(),6), round(pts_uc['lon'].mean(),6)
COORDS[(4,1)] = (lat_uc, lon_uc, len(pts_uc))
COORDS[(4,9)] = (lat_uc, lon_uc, len(pts_uc))  # Sub-campus Almagro Norte, mismo barrio

# ── U Mayor (10) — 9 sedes ────────────────────────────────────────────────────
COORDS[(10,6)]  = g(10, 'HUECHURABA')
COORDS[(10,7)]  = g(10, 'MANUEL MONTT')
# Del Claustro: Portugal 351 Santiago → CAMPUS EL CLAUSTRO
COORDS[(10,5)]  = g(10, 'EL CLAUSTRO')
# Sede Oriente: Apoquindo (CAMPUS ORIENTE / CONSERVATORIO)
COORDS[(10,12)] = g(10, 'CAMPUS ORIENTE')
# Sede Alameda: Alameda
pts_um_al = gdf[(gdf['COD_INST']==10) & (gdf['NOMBRE_INM'].str.contains('ALAMEDA'))]
COORDS[(10,2)]  = (round(pts_um_al['lat'].mean(),6), round(pts_um_al['lon'].mean(),6), len(pts_um_al))
# Santo Domingo
COORDS[(10,8)]  = g(10, 'SANTO DOMINGO')
# Alonso de Córdova: RECTORIA LAS CONDES
COORDS[(10,10)] = g(10, 'RECTORIA')
# Conservatorio
COORDS[(10,9)]  = g(10, 'CONSERVATORIO')
# República
COORDS[(10,11)] = g(10, 'REPUBLICA', None, 'SANTIAGO')

# ── UAI (23) — 3 sedes ────────────────────────────────────────────────────────
COORDS[(23,2)] = g(23, 'PEÑALOLEN')
# Vitacura y Errázuriz → CAMPUS PRESIDENTE ERRAZURIZ (mismo campus Las Condes/Vitacura)
lat_uai_v, lon_uai_v, n_v = g(23, 'PRESIDENTE ERRAZURIZ')
COORDS[(23,4)] = (lat_uai_v, lon_uai_v, n_v)
COORDS[(23,3)] = g(23, 'VITACURA')

# ── USM (88) — 2 sedes ────────────────────────────────────────────────────────
COORDS[(88,6)] = g(88, 'SAN JOAQUIN')
COORDS[(88,4)] = g(88, 'VITACURA')

# ── U Andes (34) — campus único Las Condes ────────────────────────────────────
pts_ua = gdf[(gdf['COD_INST']==34) & (gdf['COMUNA']=='LAS CONDES')]
COORDS[(34,1)] = (round(pts_ua['lat'].mean(),6), round(pts_ua['lon'].mean(),6), len(pts_ua))

# ── UTEM (85) — 3 sedes ───────────────────────────────────────────────────────
# Casa Central: Santiago (Dieciocho sector)
pts_utem_cc = gdf[(gdf['COD_INST']==85) & (gdf['COMUNA']=='SANTIAGO')]
COORDS[(85,1)] = (round(pts_utem_cc['lat'].mean(),6), round(pts_utem_cc['lon'].mean(),6), len(pts_utem_cc))
# Sede Macul: Ñuñoa (JPA)
pts_utem_m = gdf[(gdf['COD_INST']==85) & (gdf['COMUNA']=='ÑUÑOA')]
COORDS[(85,4)] = (round(pts_utem_m['lat'].mean(),6), round(pts_utem_m['lon'].mean(),6), len(pts_utem_m))
# Sede Providencia
pts_utem_p = gdf[(gdf['COD_INST']==85) & (gdf['COMUNA']=='PROVIDENCIA')]
COORDS[(85,3)] = (round(pts_utem_p['lat'].mean(),6), round(pts_utem_p['lon'].mean(),6), len(pts_utem_p))

# ── UAHC (11) — 2 sedes ───────────────────────────────────────────────────────
pts_uahc_p = gdf[(gdf['COD_INST']==11) & (gdf['COMUNA']=='PROVIDENCIA')]
COORDS[(11,1)] = (round(pts_uahc_p['lat'].mean(),6), round(pts_uahc_p['lon'].mean(),6), len(pts_uahc_p))
pts_uahc_s = gdf[(gdf['COD_INST']==11) & (gdf['COMUNA']=='SANTIAGO')]
COORDS[(11,2)] = (round(pts_uahc_s['lat'].mean(),6), round(pts_uahc_s['lon'].mean(),6), len(pts_uahc_s))

# ── UCh (70) — 6 campus ───────────────────────────────────────────────────────
# Ya calculados en el análisis previo
COORDS[(70,'AB')]       = (-33.441383,-70.639942,5)
COORDS[(70,'BEAUCHEF')] = (-33.456842,-70.663587,21)
COORDS[(70,'FEN')]      = (-33.418611,-70.608451,4)
COORDS[(70,'JGM')]      = (-33.464348,-70.595034,7)
COORDS[(70,'ELISA')]    = (-33.421157,-70.653530,7)
COORDS[(70,'SUR')]      = (-33.572867,-70.631360,3)

# Coordenadas manuales para sedes sin GeoJSON o problemas
COORDS_MANUAL = {
    # INACAP La Granja
    (100,42): (-33.542100,-70.623900,0),
    (430,34): (-33.542100,-70.623900,0),
    # UDLA Melipilla
    (19,9):   (-33.680000,-71.210000,0),
    # Sin GeoJSON
    (912,1):  (-33.474500,-70.578500,0),
    (912,2):  (-33.606700,-70.900900,0),
    (912,3):  (-33.458700,-70.699500,0),
    (912,4):  (-33.259800,-70.678200,0),
    (912,10): (-33.631000,-70.910000,0),
    (16,1):   (-33.452400,-70.657100,0),
    (89,2):   (-33.428300,-70.613000,0),
}

# ══════════════════════════════════════════════════════════════════════════════
# CONSTRUIR TABLA FINAL — institución por institución
# ══════════════════════════════════════════════════════════════════════════════

# Cargar la tabla v7 como base (ya tiene bien las sedes desagregadas por carrera)
base = pd.read_csv('/home/claude/sedes_v7.csv')

# Función para actualizar coordenadas
def update_coords(df, cod_inst, cod_sede, lat, lon, n_pts):
    mask = (df['cod_inst']==cod_inst) & (df['cod_sede']==cod_sede)
    if lat is not None:
        df.loc[mask,'lat'] = lat
        df.loc[mask,'lon'] = lon
        df.loc[mask,'n_puntos_geo'] = n_pts
    return df

result = base.copy()

# ── Actualizar coordenadas para todas las instituciones ─────────────────────
# PUC
for cs,key in [(5,(86,5)),(1,(86,1)),(4,(86,4)),(3,(86,3))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,86,cs,lat,lon,n)

# USACH
lat,lon,n = COORDS[(71,1)]
result = update_coords(result,71,1,lat,lon,n)

# U Autónoma
for cs,key in [(4,(31,4)),(3,(31,3))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,31,cs,lat,lon,n)

# UDD
for cs,key in [(4,(45,4)),(2,(45,2))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,45,cs,lat,lon,n)

# IP INACAP
for cs in [13,20,38,19,34,40,42,39]:
    key = (100,cs)
    lat,lon,n = COORDS.get(key, COORDS_MANUAL.get(key,(None,None,0)))
    if lat: result = update_coords(result,100,cs,lat,lon,n)

# CFT INACAP
for cs in [12,15,36,37,10,39,14,34]:
    key = (430,cs)
    lat,lon,n = COORDS.get(key, COORDS_MANUAL.get(key,(None,None,0)))
    if lat: result = update_coords(result,430,cs,lat,lon,n)

# IP AIEP
for cs in [26,15,23,29,27,30,7]:
    lat,lon,n = COORDS.get((143,cs),(None,None,0))
    if lat: result = update_coords(result,143,cs,lat,lon,n)

# CFT Santo Tomás
for cs,key in [(21,(260,21)),(47,(260,47)),(50,(260,50))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,260,cs,lat,lon,n)

# IP Santo Tomás
for cs,key in [(31,(116,31)),(39,(116,39))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,116,cs,lat,lon,n)

# UDLA
for cs in [1,4,2,3,9]:
    lat,lon,n = COORDS.get((19,cs), COORDS_MANUAL.get((19,cs),(None,None,0)))
    if lat: result = update_coords(result,19,cs,lat,lon,n)

# UBO
for cs,key in [(1,(50,1)),(2,(50,2))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,50,cs,lat,lon,n)

# U Central
for cs,key in [(1,(4,1)),(9,(4,9))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,4,cs,lat,lon,n)

# U Mayor
for cs in [6,7,5,12,2,8,10,9,11]:
    lat,lon,n = COORDS.get((10,cs),(None,None,0))
    if lat: result = update_coords(result,10,cs,lat,lon,n)

# UAI
for cs,key in [(2,(23,2)),(4,(23,4)),(3,(23,3))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,23,cs,lat,lon,n)

# USM
for cs,key in [(6,(88,6)),(4,(88,4))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,88,cs,lat,lon,n)

# U Andes
lat,lon,n = COORDS[(34,1)]
result = update_coords(result,34,1,lat,lon,n)

# UTEM
for cs,key in [(1,(85,1)),(4,(85,4)),(3,(85,3))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,85,cs,lat,lon,n)

# UAHC
for cs,key in [(1,(11,1)),(2,(11,2))]:
    lat,lon,n = COORDS[key]
    if lat: result = update_coords(result,11,cs,lat,lon,n)

# UCh — actualizar por nombre de sede
uch_coord_map = {
    'Campus Andrés Bello':      COORDS[(70,'AB')],
    'Campus Beauchef':          COORDS[(70,'BEAUCHEF')],
    'Campus Andrés Bello - FEN':COORDS[(70,'FEN')],
    'Campus Juan Gómez Millas': COORDS[(70,'JGM')],
    'Campus Dra. Eloísa Díaz':  COORDS[(70,'ELISA')],
    'Campus Sur':               COORDS[(70,'SUR')],
}
for nomb,(lat,lon,n) in uch_coord_map.items():
    mask = (result['cod_inst']==70) & (result['nomb_sede']==nomb)
    result.loc[mask,'lat'] = lat
    result.loc[mask,'lon'] = lon
    result.loc[mask,'n_puntos_geo'] = n

# Sin GeoJSON
for (cod,cs),(lat,lon,n) in COORDS_MANUAL.items():
    if lat: result = update_coords(result,cod,cs,lat,lon,n)

# ── Verificación final ────────────────────────────────────────────────────────
result = result.sort_values('matricula_total',ascending=False).reset_index(drop=True)

print(f"Total sedes: {len(result)} | Matrícula: {result['matricula_total'].sum():,}")

# Verificar duplicados de coords
dups = result.groupby(['lat','lon']).filter(lambda x: len(x)>1 and x['cod_inst'].nunique()>1)
if len(dups):
    print(f"\n⚠ Coords compartidas entre DISTINTAS instituciones:")
    print(dups[['cod_inst','nomb_inst','nomb_sede','matricula_total','lat','lon']].to_string(index=False))
else:
    print("✓ Sin coordenadas duplicadas entre distintas instituciones")

# Verificar totales
mat_check = pd.read_csv("/mnt/user-data/uploads/matriculas_2025_RM.csv",low_memory=False)
mat_check = mat_check[mat_check['cod_inst']!=54]
mat_check = mat_check[~mat_check['nomb_inst'].str.contains('CONVENIO',na=False)]
orig = mat_check.groupby('cod_inst').size().reset_index(name='orig')
res  = result.groupby('cod_inst')['matricula_total'].sum().reset_index(name='res')
chk  = orig.merge(res,on='cod_inst',how='outer').fillna(0)
chk['diff'] = chk['res']-chk['orig']
problemas = chk[chk['diff']!=0]
if len(problemas): print("\n⚠ DIFERENCIAS EN TOTALES:"); print(problemas.to_string())
else: print("✓ Todos los totales cuadran")

result.to_csv('/home/claude/sedes_final.csv',index=False)

features=[
    {"type":"Feature",
     "geometry":{"type":"Point","coordinates":[float(r['lon']),float(r['lat'])]},
     "properties":{"cod_inst":int(r['cod_inst']),"nomb_inst":r['nomb_inst'],
        "tipo_inst":r['tipo_inst_1'],"cod_sede":int(r['cod_sede']),
        "nomb_sede":r['nomb_sede'],"comuna":r['comuna_sede'],
        "matricula_2025":int(r['matricula_total']),"direccion":r['direccion'],
        "n_puntos_geo":int(r['n_puntos_geo'])}}
    for _,r in result.iterrows()
]
with open('/home/claude/sedes_final.geojson','w',encoding='utf-8') as f:
    json.dump({"type":"FeatureCollection","features":features},f,ensure_ascii=False,indent=2)
print(f"✓ GeoJSON: {len(features)} features")
