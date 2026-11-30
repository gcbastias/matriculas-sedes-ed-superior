# Extraído de la bitácora de la sesión (2026-06-09T19:45:05.701Z)
import pandas as pd, json
from pyproj import Transformer

# Coordenadas de los 8 campus UCh desde el GeoJSON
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
gdf['COMUNA']=gdf['COMUNA'].fillna('').str.upper()
gdf['DIRECCION']=gdf['DIRECCION'].fillna('').str.upper()

uch_geo = gdf[gdf['COD_INST']==70].copy()

def centroide(mask):
    pts = uch_geo[mask]
    if len(pts)==0: return None, None, 0
    return round(pts['lat'].mean(),6), round(pts['lon'].mean(),6), len(pts)

# Campus Beauchef: puntos FCFM en Santiago (Blanco Encalada, Beauchef, Tupper, Domeyko)
lat_bch, lon_bch, n_bch = centroide(
    (uch_geo['NOMBRE_INM'].str.contains('CIENCIAS FISICAS Y MATEMATICAS')) &
    (uch_geo['COMUNA']=='SANTIAGO')
)

# Campus Andrés Bello: Diagonal Paraguay, Portugal → Arquitectura, Bachillerato, INAP
lat_ab, lon_ab, n_ab = centroide(
    uch_geo['DIRECCION'].str.contains('DIAGONAL PARAGUAY|PORTUGAL 84|SANTA LUCIA|HUERFANOS 1724|JOSE CARRASCO')
)

# Casa Central: Alameda 1058, Morandé, Artes
lat_cc, lon_cc, n_cc = centroide(
    uch_geo['DIRECCION'].str.contains("LIBERTADOR BERNARDO O'HIGGINS 1058|MORANDE|ISMAEL VALDES|LIBERTADOR BERNARDO O'HIGGINS 1633|COMPAÑIA 1264|MATUCANA")
)

# Campus Derecho: Pío Nono, Santa María 76-200
lat_der, lon_der, n_der = centroide(
    uch_geo['NOMBRE_INM'].str.contains('FACULTAD DE DERECHO') &
    (uch_geo['COMUNA']=='PROVIDENCIA')
)

# FEN: Andrés Bello 2365, Bucarest, Los Leones
lat_fen, lon_fen, n_fen = centroide(
    uch_geo['NOMBRE_INM'].str.contains('ECONOMIA Y NEGOCIOS') &
    (uch_geo['COMUNA']=='PROVIDENCIA')
)

# JGM: Carrera Pinto 1025, Las Palmeras, Las Encinas (Ñuñoa)
lat_jgm, lon_jgm, n_jgm = centroide(uch_geo['COMUNA'].isin(['ÑUÑOA','NUÑOA']))

# Eloísa Díaz: Independencia
lat_eli, lon_eli, n_eli = centroide(uch_geo['COMUNA']=='INDEPENDENCIA')

# Campus Sur: La Pintana
lat_sur, lon_sur, n_sur = centroide(uch_geo['COMUNA']=='LA PINTANA')

campus_info = {
    "BEAUCHEF": ("Campus Beauchef",        "Av. Beauchef 850, Santiago",                    "SANTIAGO",       lat_bch, lon_bch, n_bch),
    "AB":       ("Campus Andrés Bello",    "Av. Diagonal Paraguay 265, Santiago",            "SANTIAGO",       lat_ab,  lon_ab,  n_ab),
    "CC":       ("Casa Central",           "Av. Libertador B. O'Higgins 1058, Santiago",     "SANTIAGO",       lat_cc,  lon_cc,  n_cc),
    "DERECHO":  ("Campus Derecho",         "Pío Nono 1, Providencia",                        "PROVIDENCIA",    lat_der, lon_der, n_der),
    "FEN":      ("Campus FEN",             "Av. Andrés Bello 2365, Providencia",             "PROVIDENCIA",    lat_fen, lon_fen, n_fen),
    "JGM":      ("Campus Juan Gómez Millas","Av. Capitán Ignacio Carrera Pinto 1025, Ñuñoa", "ÑUÑOA",          lat_jgm, lon_jgm, n_jgm),
    "ELISA":    ("Campus Dra. Eloísa Díaz","Av. Independencia 1027, Independencia",          "INDEPENDENCIA",  lat_eli, lon_eli, n_eli),
    "SUR":      ("Campus Sur",             "Av. Santa Rosa 11315, La Pintana",               "LA PINTANA",     lat_sur, lon_sur, n_sur),
}

print("Centroides calculados desde GeoJSON:")
for k,(nm,dir_,com,lat,lon,n) in campus_info.items():
    print(f"  {k:10s} {nm:35s} ({lat:.5f}, {lon:.5f}) {n} pts")

# Matrícula por campus
mat = pd.read_csv("/mnt/user-data/uploads/matriculas_2025_RM.csv", low_memory=False)
uch = mat[mat['cod_inst']==70].copy()

CAMPUS_MAP = {
    "INGENIERIA CIVIL":"BEAUCHEF","INGENIERIA CIVIL DE MINAS":"BEAUCHEF","INGENIERIA CIVIL ELECTRICA":"BEAUCHEF",
    "INGENIERIA CIVIL EN BIOTECNOLOGIA":"BEAUCHEF","INGENIERIA CIVIL EN COMPUTACION":"BEAUCHEF",
    "INGENIERIA CIVIL INDUSTRIAL":"BEAUCHEF","INGENIERIA CIVIL MATEMATICA":"BEAUCHEF",
    "INGENIERIA CIVIL MECANICA":"BEAUCHEF","INGENIERIA CIVIL QUIMICA":"BEAUCHEF",
    "INGENIERIA Y CIENCIAS - PLAN COMUN":"BEAUCHEF","INGENIERIA EN RECURSOS HIDRICOS":"BEAUCHEF",
    "INGENIERIA EN SONIDO":"BEAUCHEF","GEOFISICA":"BEAUCHEF","GEOLOGIA":"BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN MATEMATICAS":"BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN ASTRONOMIA O FISICA":"BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN ASTRONOMIA, GEOFISICA O FISICA":"BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN FISICA":"BEAUCHEF",
    "ARQUITECTURA":"AB","PROGRAMA ACADEMICO DE BACHILLERATO":"AB",
    "ESTUDIOS INTERNACIONALES":"AB","ADMINISTRACION PUBLICA":"AB","CIENCIA POLITICA":"AB",
    "ACTUACION TEATRAL":"CC","DANZA":"CC","CINE Y TELEVISION":"CC",
    "ARTES PLASTICAS":"CC","DISEÑO TEATRAL":"CC",
    "DERECHO":"DERECHO",
    "INGENIERIA COMERCIAL":"FEN","CONTADOR AUDITOR":"FEN",
    "INGENIERIA EN INFORMACION Y CONTROL DE GESTION":"FEN",
    "INGENIERIA EN INFORMACION Y CONTROL DE GESTION Y/O CONTADOR AUDITOR":"FEN",
    "DISEÑO":"JGM","LICENCIATURA EN ARTES CON MENCION EN ARTES VISUALES":"JGM",
    "LICENCIATURA EN ARTES CON MENCION EN COMPOSICION":"JGM",
    "ETAPA BASICA DE LA LICENCIATURA EN ARTES CON MENCION EN INTERPRETACION MUSICAL":"JGM",
    "INTERPRETACION MUSICAL":"JGM","TEORIA DE LA MUSICA":"JGM","TEORIA E HISTORIA DEL ARTE":"JGM",
    "LICENCIATURA EN FILOSOFIA":"JGM","LICENCIATURA EN HISTORIA":"JGM",
    "LICENCIATURA EN LINGÜISTICA Y LITERATURA":"JGM",
    "LICENCIATURA EN LINGÜISTICA Y LITERATURA INGLESAS":"JGM","ANTROPOLOGIA-ARQUEOLOGIA":"JGM",
    "GEOGRAFIA":"JGM","HISTORIA":"JGM","SOCIOLOGIA":"JGM","PSICOLOGIA":"JGM",
    "TRABAJO SOCIAL":"JGM","PERIODISMO":"JGM",
    "PEDAGOGIA EN EDUCACION BASICA":"JGM","PEDAGOGIA EN EDUCACION ESPECIAL":"JGM",
    "PEDAGOGIA EN EDUCACION FISICA":"JGM",
    "PEDAGOGIA EN EDUCACION MEDIA EN ASIGNATURAS CIENTIFICO-HUMANISTAS":"JGM",
    "PEDAGOGIA EN EDUCACION MEDIA EN BIOLOGIA Y QUIMICA":"JGM",
    "PEDAGOGIA EN EDUCACION MEDIA EN MATEMATICAS Y FISICA":"JGM",
    "PEDAGOGIA EN EDUCACION PARVULARIA":"JGM",
    "LICENCIATURA EN CIENCIAS CON MENCION EN BIOLOGIA":"JGM",
    "LICENCIATURA EN CIENCIAS CON MENCION EN QUIMICA":"JGM",
    "MEDICINA":"ELISA","ENFERMERIA":"ELISA","FONOAUDIOLOGIA":"ELISA","KINESIOLOGIA":"ELISA",
    "NUTRICION Y DIETETICA":"ELISA","OBSTETRICIA Y PUERICULTURA":"ELISA",
    "TECNOLOGIA MEDICA":"ELISA","TERAPIA OCUPACIONAL":"ELISA","ODONTOLOGIA":"ELISA",
    "QUIMICA Y FARMACIA":"ELISA","BIOQUIMICA":"ELISA","INGENIERIA EN BIOTECNOLOGIA MOLECULAR":"ELISA",
    "QUIMICA":"ELISA","QUIMICA AMBIENTAL":"ELISA",
    "INGENIERIA AGRONOMICA":"SUR","MEDICINA VETERINARIA":"SUR","INGENIERIA FORESTAL":"SUR",
    "INGENIERIA EN RECURSOS NATURALES RENOVABLES":"SUR","INGENIERIA DE LA MADERA":"SUR",
    "INGENIERIA EN ALIMENTOS":"SUR","BIOLOGIA CON MENCION EN MEDIO AMBIENTE":"SUR",
}
KW = {
    "BEAUCHEF":["CIENCIAS DE LA INGENIERIA","CIENCIAS MENCION GEOLOG","CIENCIAS MENCION GEOFISICA",
                "CIENCIAS MENCION ASTRONOMIA","CIENCIAS MENCION MATEMATICAS","CIENCIAS MENCION COMPUTACION",
                "CIENCIAS CON MENCION EN FISICA","COMPUTACION","INGENIERIA CIVIL","INGENIERIA ELECTRICA",
                "INGENIERIA MECANICA","INGENIERIA DE MINAS","SISTEMAS DE INGENIERIA","MINERIA",
                "MATEMATICAS APLICADAS","METEOROLOGIA","INNOVACION Y EMPRENDIMIENTO"],
    "FEN":["ADMINISTRACION MBA","ANALISIS ECONOMICO","CONTROL DE GESTION",
           "FINANZAS","MARKETING","TRIBUTACION","CONTABILIDAD","GESTION Y DIRECCION",
           "GESTION DE OPERACIONES","GESTION DE PERSONAS","GESTION PARA LA GLOBALIZACION",
           "SISTEMAS DE INFORMACION","TECNOLOGIA DE LA INFORMACION","INGENIERIA DE NEGOCIOS",
           "CIENCIA DE DATOS","DOCTORADO EN ECONOMIA","DOCTORADO EN ADMINISTRACION","ESTRATEGIA INTERNACIONAL"],
    "DERECHO":["DERECHO AMBIENTAL","DERECHO PENAL","DERECHO TRIBUTARIO","MAGISTER EN DERECHO","DOCTORADO EN DERECHO"],
    "ELISA":["SALUD PUBLICA","BIOETICA","BIOQUIMICA","CIENCIAS BIOLOGICAS","FARMAC",
             "CIENCIAS ODONTO","EDUCACION EN CIENCIAS DE LA SALUD","ENVEJECIMIENTO",
             "GENETICA","INFORMATICA MEDICA","MICROBIOLOGIA","NEUROCIENCIAS","NUTRICION",
             "OCUPACION Y TERAPIA","PARASITOLOGIA","SALUD MENTAL","CIENCIAS MEDICAS",
             "CIENCIAS BIOMEDICAS","BIOTECNOLOGIA MOLECULAR","DOCTORADO EN BIOQUIMICA",
             "DOCTORADO EN FARMACOL","DOCTORADO EN QUIMICA","DOCTORADO EN SALUD",
             "DOCTORADO EN NUTRICION","CIENCIAS DE LA FONOAUD","ADMINISTRACION DE SALUD"],
    "SUR":["AGROPECUARIAS","ANIMALES Y VETERINARIAS","ACUICULTURA","ALIMENTOS MENCION",
           "SILVOAGROPECUARIAS","AREAS SILVESTRES","SUELOS Y AGUAS","ENOLOGIA",
           "ECOLOGIA Y BIOLOGIA EVOLUTIVA","AGROECOLOGIA","MANEJO DE SUELOS"],
    "JGM":["FILOSOFIA","HISTORIA","LITERATURA","PSICOLOGIA","SOCIOLOG","GEOGRAFIA",
           "ARQUEOLOGIA","LINGÜISTICA","ARTES","INTERPRETACION MUSICAL","COMPOSICION MUSICAL",
           "TEORIA E HISTORIA","ARTES MEDIALES","ESTUDIOS COGNITIVOS","ESTUDIOS DE GENERO",
           "ESTUDIOS INTERDISCIPLINARIOS","PRACTICAS COREOGRAFICAS","TRABAJO SOCIAL",
           "EDUCACION","DIDACTICA","INVESTIGACION EN EDUCACION","CIENCIAS SOCIALES",
           "ESTUDIOS LATINOAMERICANOS","GESTION CULTURAL","GESTION EDUCACIONAL",
           "DOCTORADO EN PSICOLOGIA","DOCTORADO EN FILOSOFIA","DOCTORADO EN HISTORIA",
           "DOCTORADO EN LITERATURA","DOCTORADO EN EDUCACION","DOCTORADO EN CIENCIAS SOCIALES",
           "DOCTORADO EN PSICOTERAPIA","CINE DOCUMENTAL","COMUNICACION"],
    "AB":["ARQUITECTURA","URBANISMO","HABITAT","INTERVENCION DEL PATRIMONIO","POLITICAS PUBLICAS",
          "GOBIERNO","GESTION Y POLITICAS","GESTION Y PLANIFICACION","CRIMINOLOGIA",
          "COMUNICACION POLITICA","CIENCIA POLITICA","DESARROLLO Y COOPERACION",
          "ANALISIS SISTEMICO","TERRITORIO","DOCTORADO EN ESTUDIOS INTERNACIONALES",
          "DOCTORADO EN ESTUDIOS LATINOAMERICANOS","GESTION TERRITORIAL","GESTION Y DESARROLLO"],
}
def asignar(c):
    if c in CAMPUS_MAP: return CAMPUS_MAP[c]
    if c.startswith("TITULO DE PROFESIONAL ESPECIALISTA") or \
       c.startswith("TITULO PROFESIONAL DE ESPECIALISTA"): return "ELISA"
    if "DIPLOMA DE POSTITULO" in c or "CURSO DE ESPECIALIZACION DE POSTITULO" in c: return "JGM"
    for campus, kws in KW.items():
        if any(k in c for k in kws): return campus
    return "AB"

uch['campus'] = uch['nomb_carrera'].apply(asignar)
dist = uch.groupby('campus').size().reset_index(name='mat').sort_values('mat',ascending=False)
print("\nDistribución matrícula:")
for _, r in dist.iterrows():
    print(f"  {r['campus']:10s}: {r['mat']:6,}")
print(f"  TOTAL: {dist['mat'].sum():,}")

# Guardar resultado para actualizar el CSV/GeoJSON
resultado = {}
for k,(nm,dir_,com,lat,lon,n) in campus_info.items():
    mat_total = (uch['campus']==k).sum()
    resultado[k] = dict(nomb_sede=nm, direccion=dir_, comuna_sede=com,
                        lat=lat, lon=lon, n_pts=n, matricula_total=mat_total)
    print(f"\n  {k}: {nm} → {mat_total} mat | coords ({lat},{lon})")

import json as js
with open('/home/claude/uch_campus_8.json','w') as f:
    js.dump(resultado, f, ensure_ascii=False, indent=2, default=int)
print("\n✓ Guardado")
