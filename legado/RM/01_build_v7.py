# Extraído de la bitácora de la sesión (2026-06-09T15:13:32.759Z)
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
gdf['NOMBRE_INM']=gdf['NOMBRE_INM'].fillna('').astype(str)
gdf['COMUNA']=gdf['COMUNA'].fillna('').astype(str)
gdf['DIRECCION']=gdf['DIRECCION'].fillna('').astype(str)
gdf['NUMERO_DI']=gdf['NUMERO_DI'].fillna(0)

# ── Matrícula ──────────────────────────────────────────────────────────────────
mat = pd.read_csv(
    "/mnt/user-data/uploads/matriculas_2025_RM.csv",
    low_memory=False)
mat = mat[mat['cod_inst'] != 54]
mat = mat[~mat['nomb_inst'].str.contains('CONVENIO', na=False)]

# ══════════════════════════════════════════════════════════════════════════════
# MAPEO UNAB — carrera → (nomb_sede, direccion, comuna, lat, lon)
# Fuente: Plano UNAB República 2026 (oficial) + infraestructura.unab.cl
# ══════════════════════════════════════════════════════════════════════════════
#
# Campus República — plano 2026:
#   R3  República 239  → Medicina, Enfermería, Hospital Simulación, Servicio Estudiante
#   R4  República 220  → Ingeniería (FI)
#   R6  Sazié 2212     → Biblioteca, Cs. Exactas (Física, Astronomía, Química, Biología, Bioquímica, Geología)
#   R9  República 470  → Cs. de la Vida (Medicina Veterinaria, Biología Marina, Ecoturismo, Biología)
#   CV  Sazié 2119     → Clínica Veterinaria
#   R8  Echaurren 237  → Clínica Odontológica (Odontología)
#   R11 Abate Molina 140 → Labs Ingeniería + Labs Medicina
#   R1/R2/R5/R7/R10/R14 → Aulas, salas de clase, administración, DGDE
#   Derecho → República 330 (R1, Edificio Investigación)  [Derecho tiene edificio propio según sitio web]
#   Psicología, Trabajo Social, Sociología → Echaurren/Grajales (FACSO: Grajales 2245/2264)
#   Periodismo → Salvador Sanfuentes / Abdón Cifuentes
#   Cs. Sociales/Humanidades → Grajales / Abdón Cifuentes
#
# Campus Antonio Varas → Fac. Ingeniería (edificios adicionales a R4)
# Campus Los Leones    → FEN vespertino
# Campus Casona LC     → Salud (Kine, Fono, TO, Ed. Física), Educación, Turismo, Hotelería, Publicidad
# Campus Creativo      → Arquitectura, Diseño, Artes Visuales

# Coordenadas exactas desde GeoJSON por dirección
def geo_coord(cod, calle, numero):
    pts = gdf[(gdf['COD_INST']==cod) &
              (gdf['DIRECCION'].str.upper().str.contains(calle.upper())) &
              (abs(gdf['NUMERO_DI']-numero)<5)]
    if len(pts): return round(pts.iloc[0]['lat'],6), round(pts.iloc[0]['lon'],6)
    # fallback: cualquier punto del campus en esa calle
    pts2 = gdf[(gdf['COD_INST']==cod) & (gdf['DIRECCION'].str.upper().str.contains(calle.upper()))]
    if len(pts2): return round(pts2.iloc[0]['lat'],6), round(pts2.iloc[0]['lon'],6)
    return None, None

# Centroides por campus para fallback
def campus_centroid(cod, keyword):
    pts = gdf[(gdf['COD_INST']==cod) & (gdf['NOMBRE_INM'].str.upper().str.contains(keyword.upper()))]
    if len(pts): return round(pts['lat'].mean(),6), round(pts['lon'].mean(),6)
    return None, None

# Coordenadas verificadas desde GeoJSON
lat_r239, lon_r239 = geo_coord(20, 'REPUBLICA', 237)   # ~República 237-239
lat_r220, lon_r220 = geo_coord(20, 'REPUBLICA', 206)   # ~República 206 (más próximo a 220 disponible)
lat_r330, lon_r330 = geo_coord(20, 'REPUBLICA', 302)   # República 302-330
lat_r470, lon_r470 = geo_coord(20, 'REPUBLICA', 470)   # República 470
lat_saz,  lon_saz  = geo_coord(20, 'SAZIE', 2119)      # Sazié 2119/2212
lat_ech,  lon_ech  = geo_coord(20, 'ECHAURREN', 237)   # Echaurren 237 (odonto)
lat_graj, lon_graj = geo_coord(20, 'GRAJALES', 2245)   # Grajales (FACSO/Humanidades)
lat_salf, lon_salf = geo_coord(20, 'SALVADOR', 2355)   # Salvador Sanfuentes (Periodismo)
lat_abat, lon_abat = geo_coord(20, 'ABATE', 140)       # Abate Molina 140
lat_av,   lon_av   = campus_centroid(20, 'ANTONIO VARAS')
lat_ll,   lon_ll   = campus_centroid(20, 'LOS LEONES')
lat_cas,  lon_cas  = campus_centroid(20, 'CASONA')
lat_cre,  lon_cre  = campus_centroid(20, 'CREATIVO')

print("Coordenadas asignadas:")
for name, lat, lon in [
    ("R3 República 239 (Medicina/Enfermería)", lat_r239, lon_r239),
    ("R4 República 220 (Ingeniería)", lat_r220, lon_r220),
    ("R1 República 330 (Derecho)", lat_r330, lon_r330),
    ("R9 República 470 (Cs. Vida/MedVet)", lat_r470, lon_r470),
    ("Sazié (Cs. Exactas/Clínica Vet)", lat_saz, lon_saz),
    ("Echaurren 237 (Odontología)", lat_ech, lon_ech),
    ("Grajales (FACSO/Humanidades/Sociología)", lat_graj, lon_graj),
    ("Salvador Sanfuentes (Periodismo)", lat_salf, lon_salf),
    ("Abate Molina (Labs)", lat_abat, lon_abat),
    ("Antonio Varas (Ingeniería FI)", lat_av, lon_av),
    ("Los Leones (FEN vespertino)", lat_ll, lon_ll),
    ("Casona Las Condes", lat_cas, lon_cas),
    ("Campus Creativo", lat_cre, lon_cre),
]:
    print(f"  {name}: ({lat}, {lon})")

# ── Definición del mapeo carrera → sede ────────────────────────────────────────
# Agrupamos por destino físico principal donde el estudiante va a clases
UNAB_SEDES = {
    # ── Facultad de Medicina + Enfermería → R3 República 239 ──────────────
    "MEDICINA":                           ("Rep. 239 - Fac. Medicina/Enfermería", "República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    "ENFERMERIA":                         ("Rep. 239 - Fac. Medicina/Enfermería", "República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    "OBSTETRICIA":                        ("Rep. 239 - Fac. Medicina/Enfermería", "República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    "TECNOLOGIA MEDICA":                  ("Rep. 239 - Fac. Medicina/Enfermería", "República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    "NUTRICION Y DIETETICA":              ("Rep. 239 - Fac. Medicina/Enfermería", "República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    # ── Odontología → R8 Echaurren 237 ───────────────────────────────────
    "ODONTOLOGIA":                        ("Echaurren 237 - Clínica Odontológica", "Echaurren 237, Santiago", "SANTIAGO", lat_ech, lon_ech),
    "QUIMICA Y FARMACIA":                 ("Echaurren 237 - Clínica Odontológica", "Echaurren 237, Santiago", "SANTIAGO", lat_ech, lon_ech),
    # ── Cs. de la Vida / MedVet → R9 República 470 ───────────────────────
    "MEDICINA VETERINARIA":               ("Rep. 470 - Fac. Cs. de la Vida",      "República 470, Santiago", "SANTIAGO", lat_r470, lon_r470),
    "BIOLOGIA":                           ("Rep. 470 - Fac. Cs. de la Vida",      "República 470, Santiago", "SANTIAGO", lat_r470, lon_r470),
    "BIOLOGIA MARINA":                    ("Rep. 470 - Fac. Cs. de la Vida",      "República 470, Santiago", "SANTIAGO", lat_r470, lon_r470),
    "ADMINISTRACION DE ECOTURISMO":       ("Rep. 470 - Fac. Cs. de la Vida",      "República 470, Santiago", "SANTIAGO", lat_r470, lon_r470),
    # ── Cs. Exactas (Física, Astronomía, Química, Biología, Geología) → R6 Sazié 2212 ──
    "BIOQUIMICA":                         ("Sazié 2212 - Fac. Cs. Exactas",       "Sazié 2212, Santiago",    "SANTIAGO", lat_saz,  lon_saz),
    "QUIMICA":                            ("Sazié 2212 - Fac. Cs. Exactas",       "Sazié 2212, Santiago",    "SANTIAGO", lat_saz,  lon_saz),
    "GEOLOGIA":                           ("Sazié 2212 - Fac. Cs. Exactas",       "Sazié 2212, Santiago",    "SANTIAGO", lat_saz,  lon_saz),
    "LICENCIATURA EN ASTRONOMIA":         ("Sazié 2212 - Fac. Cs. Exactas",       "Sazié 2212, Santiago",    "SANTIAGO", lat_saz,  lon_saz),
    "LICENCIATURA EN FISICA":             ("Sazié 2212 - Fac. Cs. Exactas",       "Sazié 2212, Santiago",    "SANTIAGO", lat_saz,  lon_saz),
    # ── Ingeniería → R4 República 220 (diurno) + Antonio Varas (FI adicional) ──
    # Todas las ingenierías van a Antonio Varas (campus FI principal) excepto
    # las carreras de ciencias exactas ya asignadas arriba
    "INGENIERIA CIVIL":                   ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA CIVIL ELECTRICA":         ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA CIVIL EN METALURGIA":     ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA CIVIL EN MINAS":          ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA CIVIL INDUSTRIAL":        ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA CIVIL INFORMATICA":       ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA AMBIENTAL":               ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA EN AUTOMATIZACION Y ROBOTICA": ("Antonio Varas - Fac. Ingeniería", "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA EN BIOTECNOLOGIA":        ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA EN COMPUTACION E INFORMATICA": ("Antonio Varas - Fac. Ingeniería", "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA EN CONSTRUCCION":         ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA EN LOGISTICA Y TRANSPORTE":("Antonio Varas - Fac. Ingeniería",     "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA FISICA":                  ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA INDUSTRIAL":              ("Antonio Varas - Fac. Ingeniería",      "Antonio Varas 880, Providencia", "PROVIDENCIA", lat_av, lon_av),
    "INGENIERIA EN INFORMACION Y CONTROL DE GESTION": ("Antonio Varas - Fac. Ingeniería","Antonio Varas 880, Providencia","PROVIDENCIA",lat_av,lon_av),
    # ── Derecho → R1 República 330 ───────────────────────────────────────
    "DERECHO":                            ("Rep. 330 - Fac. Derecho",             "República 330, Santiago", "SANTIAGO", lat_r330, lon_r330),
    # ── FACSO / Humanidades → Grajales 2245 ──────────────────────────────
    "PSICOLOGIA":                         ("Grajales - FACSO/Humanidades",        "Grajales 2245, Santiago", "SANTIAGO", lat_graj, lon_graj),
    "SOCIOLOGIA":                         ("Grajales - FACSO/Humanidades",        "Grajales 2245, Santiago", "SANTIAGO", lat_graj, lon_graj),
    "TRABAJO SOCIAL":                     ("Grajales - FACSO/Humanidades",        "Grajales 2245, Santiago", "SANTIAGO", lat_graj, lon_graj),
    # ── Comunicación/Periodismo → Salvador Sanfuentes ────────────────────
    "PERIODISMO":                         ("Salvador Sanfuentes - Fac. Comunicación","Salvador Sanfuentes 2355, Santiago","SANTIAGO",lat_salf,lon_salf),
    # ── Bachilleratos/genéricos → R3 (principal) ─────────────────────────
    "BACHILLERATO EN CIENCIAS":           ("Rep. 239 - Fac. Medicina/Enfermería", "República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    "BACHILLERATO EN CIENCIAS DE LA SALUD":("Rep. 239 - Fac. Medicina/Enfermería","República 239, Santiago", "SANTIAGO", lat_r239, lon_r239),
    # ── FEN (Economía, Contador, Admin.) → Huechuraba ────────────────────
    "INGENIERIA COMERCIAL":               ("Huechuraba - Fac. Economía",          "Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    "CONTADOR AUDITOR":                   ("Huechuraba - Fac. Economía",          "Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    "INGENIERIA EN ADMINISTRACION DE EMPRESAS":("Huechuraba - Fac. Economía",     "Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    # ── Campus Casona Las Condes → Kine, Fono, TO, Ed. Física, Educación, Turismo ──
    "KINESIOLOGIA":                       ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "FONOAUDIOLOGIA":                     ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "TERAPIA OCUPACIONAL":                ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "ENTRENADOR DEPORTIVO":               ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "PEDAGOGIA EN EDUCACION FISICA":      ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "EDUCACION PARVULARIA":               ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "PSICOPEDAGOGIA":                     ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "PEDAGOGIA EN INGLES PARA LA ENSEÑANZA BASICA Y MEDIA":("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "EDUCACION GENERAL BASICA CON MENCION EN ORIENTACION Y CONVIVENCIA ESCOLAR":("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "EDUCACION MUSICAL PARA LA EDUCACION PREESCOLAR Y BASICA":("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "INGENIERIA EN ADMINISTRACION HOTELERA INTERNACIONAL":("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "INGENIERIA EN TURISMO Y HOTELERIA":  ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "INGENIERIA EN NEGOCIOS INTERNACIONALES":("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "PUBLICIDAD":                         ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "LICENCIATURA EN LETRAS MENCION LITERATURA":("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    "LICENCIATURA EN HISTORIA":           ("Casona Las Condes - Salud/Educación", "Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas),
    # ── Campus Creativo → Arquitectura, Diseño, Artes Visuales ───────────
    "ARQUITECTURA":                       ("Campus Creativo - Arq/Diseño/Artes",  "Ernesto Pinto Lagarrigue 230, Recoleta","RECOLETA",lat_cre,lon_cre),
    "ARTES VISUALES":                     ("Campus Creativo - Arq/Diseño/Artes",  "Ernesto Pinto Lagarrigue 230, Recoleta","RECOLETA",lat_cre,lon_cre),
    "DISEÑO GRAFICO":                     ("Campus Creativo - Arq/Diseño/Artes",  "Ernesto Pinto Lagarrigue 230, Recoleta","RECOLETA",lat_cre,lon_cre),
    "DISEÑO DE JUEGOS DIGITALES":         ("Campus Creativo - Arq/Diseño/Artes",  "Ernesto Pinto Lagarrigue 230, Recoleta","RECOLETA",lat_cre,lon_cre),
    "DISEÑO DE VESTUARIO Y TEXTIL":       ("Campus Creativo - Arq/Diseño/Artes",  "Ernesto Pinto Lagarrigue 230, Recoleta","RECOLETA",lat_cre,lon_cre),
    # ── Campus Los Leones → FEN advance/vespertino cod_sede=2 ────────────
    # (asignado más abajo por lógica de cod_sede)
}

UNAB_CASONA_KW = ["KINESIOLOG","REHABILITACION","TERAPIA MANUAL","RENDIMIENTO DEPORTIVO",
                  "CIENCIAS DE LA REHABILITACION"]
UNAB_DEFAULT_DIR = ("República 239, Santiago","SANTIAGO", lat_r239, lon_r239)

def unab_sede(row):
    c, s = row['nomb_carrera'], row['cod_sede']
    if c in UNAB_SEDES:
        return UNAB_SEDES[c]
    if any(k in c for k in UNAB_CASONA_KW):
        return ("Casona Las Condes - Salud/Educación","Fernández Concha 700, Las Condes","LAS CONDES",lat_cas,lon_cas)
    # cod_sede=2: carreras FEN advance → Los Leones
    if s == 2:
        if any(k in c for k in ["INGENIERIA COMERCIAL","ADMINISTRACION DE EMPRESAS","CONTADOR"]):
            return ("Los Leones - FEN Advance","Los Leones 767, Providencia","PROVIDENCIA",lat_ll,lon_ll)
    # Posgrados y diplomados de salud → R3
    if any(k in c for k in ["ESPECIALIZACION EN ENFERMERIA","PROGRAMA DE FORMACION DE ESPECIALISTA",
                             "PROGRAMA DE ESPECIALIZACION","MBA CON ESPECIALIZACION EN SALUD",
                             "ESPECIALIZACION EN ENFERMERIA"]):
        return ("Rep. 239 - Fac. Medicina/Enfermería","República 239, Santiago","SANTIAGO",lat_r239,lon_r239)
    # Posgrados FEN → Huechuraba
    if any(k in c for k in ["MAGISTER EN FINANZAS","MAGISTER EN TRIBUTACION","MAGISTER EN DIRECCION DE EMPRESAS",
                             "MAGISTER EN DIRECCION DE PERSONAS","MBA","MAGISTER EN ADMINISTRACION DE EMPRESAS"]):
        return ("Huechuraba - Fac. Economía","Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043)
    # Posgrados ingeniería → Antonio Varas
    if any(k in c for k in ["MAGISTER EN INGENIERIA","DOCTORADO EN INGENIERIA","MAGISTER EN CIENCIAS DE LA INGENIERIA",
                             "MAGISTER EN GESTION DE TECNOLOGIAS","MAGISTER EN INGENIERIA INFORMATICA"]):
        return ("Antonio Varas - Fac. Ingeniería","Antonio Varas 880, Providencia","PROVIDENCIA",lat_av,lon_av)
    # Posgrados cs. exactas/vida → Sazié/República 470
    if any(k in c for k in ["DOCTORADO EN BIOCIENCIAS","DOCTORADO EN BIOINFORMATICA","DOCTORADO EN BIOMEDICINA",
                             "DOCTORADO EN BIOTECNOLOGIA","DOCTORADO EN MEDICINA DE LA CONSERVACION",
                             "DOCTORADO EN FISICOQUIMICA","MAGISTER EN BIOTECNOLOGIA","MAGISTER EN RECURSOS NATURALES"]):
        return ("Sazié 2212 - Fac. Cs. Exactas","Sazié 2212, Santiago","SANTIAGO",lat_saz,lon_saz)
    # Posgrados salud pública, educación → R3
    if any(k in c for k in ["MAGISTER EN SALUD","MAGISTER EN GESTION PEDAGOGICA","MAGISTER EN DIRECCION Y LIDERAZGO",
                             "MAGISTER EN ENSEÑANZA","DOCTORADO EN CIENCIAS DE ENFERMERIA",
                             "DOCTORADO EN EDUCACION","MAGISTER EN GESTION DE RIESGOS"]):
        return ("Rep. 239 - Fac. Medicina/Enfermería","República 239, Santiago","SANTIAGO",lat_r239,lon_r239)
    # Doctorados cs. físicas/exactas
    if any(k in c for k in ["DOCTORADO EN CIENCIAS FISICAS","DOCTORADO EN ASTROFISICA"]):
        return ("Sazié 2212 - Fac. Cs. Exactas","Sazié 2212, Santiago","SANTIAGO",lat_saz,lon_saz)
    # Default: República 239 (edificio principal)
    ns,dir_,com,lat,lon = "Rep. 239 - Edificio Principal", UNAB_DEFAULT_DIR[0], UNAB_DEFAULT_DIR[1], UNAB_DEFAULT_DIR[2], UNAB_DEFAULT_DIR[3]
    return (ns, UNAB_DEFAULT_DIR[0], UNAB_DEFAULT_DIR[1], lat, lon)

# ══════════════════════════════════════════════════════════════════════════════
# UCH, USS, UST, UFT, UCSH, IPLL — sin cambios
# ══════════════════════════════════════════════════════════════════════════════
uch_salud = {"MEDICINA","ENFERMERIA","FONOAUDIOLOGIA","KINESIOLOGIA","NUTRICION Y DIETETICA",
             "OBSTETRICIA Y PUERICULTURA","TECNOLOGIA MEDICA","TERAPIA OCUPACIONAL",
             "ODONTOLOGIA","QUIMICA Y FARMACIA","BIOQUIMICA","INGENIERIA EN BIOTECNOLOGIA MOLECULAR",
             "QUIMICA","QUIMICA AMBIENTAL","LICENCIATURA EN CIENCIAS CON MENCION EN QUIMICA"}
uch_sur = {"INGENIERIA AGRONOMICA","MEDICINA VETERINARIA","INGENIERIA FORESTAL",
           "INGENIERIA EN RECURSOS NATURALES RENOVABLES","INGENIERIA DE LA MADERA",
           "INGENIERIA EN ALIMENTOS","BIOLOGIA CON MENCION EN MEDIO AMBIENTE",
           "LICENCIATURA EN CIENCIAS CON MENCION EN BIOLOGIA"}
uch_jgm = {"ACTUACION TEATRAL","DANZA","DISEÑO","DISEÑO TEATRAL","ARTES PLASTICAS",
           "INTERPRETACION MUSICAL","TEORIA DE LA MUSICA","TEORIA E HISTORIA DEL ARTE",
           "ETAPA BASICA DE LA LICENCIATURA EN ARTES CON MENCION EN INTERPRETACION MUSICAL",
           "LICENCIATURA EN ARTES CON MENCION EN ARTES VISUALES",
           "LICENCIATURA EN ARTES CON MENCION EN COMPOSICION","LICENCIATURA EN FILOSOFIA",
           "LICENCIATURA EN HISTORIA","LICENCIATURA EN LINGÜISTICA Y LITERATURA",
           "LICENCIATURA EN LINGÜISTICA Y LITERATURA INGLESAS","ANTROPOLOGIA-ARQUEOLOGIA",
           "GEOGRAFIA","HISTORIA","SOCIOLOGIA","PSICOLOGIA","TRABAJO SOCIAL",
           "PEDAGOGIA EN EDUCACION BASICA","PEDAGOGIA EN EDUCACION ESPECIAL","PEDAGOGIA EN EDUCACION FISICA",
           "PEDAGOGIA EN EDUCACION MEDIA EN ASIGNATURAS CIENTIFICO-HUMANISTAS",
           "PEDAGOGIA EN EDUCACION MEDIA EN BIOLOGIA Y QUIMICA",
           "PEDAGOGIA EN EDUCACION MEDIA EN MATEMATICAS Y FISICA","PEDAGOGIA EN EDUCACION PARVULARIA"}
def uch_key(c):
    if c in uch_sur: return "SUR"
    if c in uch_salud: return "SALUD"
    if c in uch_jgm: return "JGM"
    if c.startswith("TITULO DE PROFESIONAL ESPECIALISTA") or c.startswith("TITULO PROFESIONAL DE ESPECIALISTA"): return "SALUD"
    return "AB"
uch_info = {
    "AB":    ("Campus Andrés Bello",    "Av. Diagonal Paraguay 265, Santiago",           "SANTIAGO",       -33.4582,-70.6509),
    "JGM":   ("Campus Juan Gómez Millas","Av. Capitán Ignacio Carrera Pinto 1025, Ñuñoa","ÑUÑOA",          -33.4580,-70.6344),
    "SALUD": ("Campus Dra. Eloísa Díaz","Av. Santos Dumont 999, Independencia",          "INDEPENDENCIA",  -33.4000,-70.6480),
    "SUR":   ("Campus Sur",             "Av. Santa Rosa 11315, La Pintana",               "LA PINTANA",     -33.5770,-70.6291),
}
uss_ll = {"ENFERMERIA","FONOAUDIOLOGIA","KINESIOLOGIA","MEDICINA","NUTRICION Y DIETETICA",
          "OBSTETRICIA","TECNOLOGIA MEDICA","TERAPIA OCUPACIONAL","QUIMICA Y FARMACIA",
          "PSICOLOGIA","TRABAJO SOCIAL","BACHILLERATO EN CIENCIAS DE LA SALUD",
          "BACHILLERATO EN HUMANIDADES Y CIENCIAS SOCIALES","BIOQUIMICA","BIOTECNOLOGIA",
          "DOCTORADO EN BIOLOGIA CELULAR Y BIOMEDICINA","DOCTORADO EN BIOLOGIA COMPUTACIONAL",
          "DOCTORADO EN BIOTECNOLOGIA Y BIOEMPRENDIMIENTO","DOCTORADO EN ENFERMEDADES CRONICAS",
          "DOCTORADO EN INMUNOLOGIA Y MICROBIOLOGIA","DOCTORADO EN FILOSOFIA","DOCTORADO EN HISTORIA"}
def uss_key(c): return "LL" if c in uss_ll else "BEL"
uss_info = {"BEL":("Campus Bellavista","Bellavista 7, Recoleta","RECOLETA",-33.4278,-70.6358),
            "LL": ("Campus Los Leones","Lota 2465, Providencia","PROVIDENCIA",-33.4245,-70.6244)}
ust_sj = {"AGRONOMIA","AGRONOMIA (PLAN ESPECIAL)","AGRONOMIA PROGRAMA DE CONTINUIDAD DE ESTUDIOS",
          "MEDICINA VETERINARIA","BIOTECNOLOGIA","GEOLOGIA","INGENIERIA CIVIL EN MINAS",
          "CIENCIAS DEL DEPORTE Y ACTIVIDAD FISICA","BACHILLERATO EN CIENCIAS",
          "PEDAGOGIA EN EDUCACION FISICA","PEDAGOGIA EN EDUCACION FISICA, PLAN DE PROSECUCION DE ESTUDIOS",
          "DOCTORADO EN CONSERVACION Y GESTION DE LA BIODIVERSIDAD"}
def ust_key(c): return "SJ" if c in ust_sj else "EJ"
ust_info = {"EJ":("Campus Ejército","Av. Ejército 146, Santiago","SANTIAGO",-33.4590,-70.6610),
            "SJ":("Campus San Joaquín","Av. Vicuña Mackenna 4835, San Joaquín","SAN JOAQUIN",-33.4981,-70.6141)}
uft_cli = {"MEDICINA","ENFERMERIA","KINESIOLOGIA","ODONTOLOGIA","NUTRICION Y DIETETICA",
           "MAGISTER EN CIENCIAS DE LA SALUD Y EL DEPORTE (MCSD)","MAGISTER EN FISIOLOGIA CLINICA DEL EJERCICIO",
           "MAGISTER EN ARTES DE LA SALUD Y ARTE TERAPIA","MAGISTER EN ADMINISTRACION DE INSTITUCIONES DE SALUD",
           "DOCTORADO EN CIENCIAS DEL EJERCICIO"}
uft_cli_kw = ["ESPECIALISTA EN","FORMACION DE ESPECIALISTA","PERFECCIONAMIENTO","SUBESPECIALIDAD"]
def uft_key(c):
    if c in uft_cli: return "CLI"
    if any(k in c for k in uft_cli_kw): return "CLI"
    return "PV"
uft_info = {"PV": ("Campus Pedro de Valdivia","Av. Pedro de Valdivia 1509, Providencia","PROVIDENCIA",-33.4316,-70.6165),
            "CLI":("Campus Clínico Las Condes","Estoril 450, Las Condes","LAS CONDES",-33.4044,-70.5618)}
ucsh_lc = {"PEDAGOGIA EN CASTELLANO","PEDAGOGIA EN EDUCACION ARTISTICA","PEDAGOGIA EN EDUCACION BASICA",
           "PEDAGOGIA EN EDUCACION DIFERENCIAL","PEDAGOGIA EN EDUCACION FISICA",
           "PEDAGOGIA EN EDUCACION TECNICA Y FORMACION PROFESIONAL","PEDAGOGIA EN FILOSOFIA",
           "PEDAGOGIA EN HISTORIA Y GEOGRAFIA","PEDAGOGIA EN INGLES","PEDAGOGIA EN MATEMATICAS",
           "PEDAGOGIA EN MATEMATICAS E INFORMATICA EDUCATIVA","ENFERMERIA"}
def ucsh_key(c): return "LC" if c in ucsh_lc else "CC"
ucsh_info = {"CC":("Campus Central","General Jofré 462, Santiago","SANTIAGO",-33.4558,-70.6608),
             "LC":("Campus Lo Cañas","Lo Cañas 3636, La Florida","LA FLORIDA",-33.5228,-70.5960)}
ipll_maipu = {"TECNICO EN EDUCACION PARVULARIA","TECNICO EN ESTETICA INTEGRAL","TECNICO EN SERVICIO SOCIAL",
              "TECNICO EN FARMACIA","TECNICO EN NATUROPATIA Y TERAPIAS NATURALES","NATUROPATIA Y TERAPIAS NATURALES",
              "TECNICO EN NEGOCIOS Y GESTION COMERCIAL","TECNICO EN PREVENCION DE RIESGOS",
              "TECNICO EN ADMINISTRACION DE RRHH","TECNICO EN GESTION DE EMPRESAS",
              "TECNICO EN CIBER SEGURIDAD","TECNICO EN CONECTIVIDAD Y REDES"}
def ipll_key(c): return "MAI" if c in ipll_maipu else "LL"
ipll_info = {"LL": ("Sede Los Leones","Av. Los Leones 510, Providencia","PROVIDENCIA",-33.4290,-70.6140),
             "MAI":("Sede Maipú","Av. 5 de Abril 2140, Maipú","MAIPÚ",-33.5101,-70.7581)}

# UDP mapeo por facultad (igual que v6)
udp_map = {
    "DERECHO":("Fac. Derecho","República 105, Santiago","SANTIAGO",-33.450427,-70.668091),
    "ARQUITECTURA":("Fac. Arquitectura","República 180, Santiago","SANTIAGO",-33.450698,-70.667505),
    "ARTES VISUALES":("Fac. Arquitectura","República 180, Santiago","SANTIAGO",-33.450698,-70.667505),
    "DISEÑO":("Fac. Arquitectura","República 180, Santiago","SANTIAGO",-33.450698,-70.667505),
    "CINE Y REALIZACION AUDIOVISUAL":("Fac. Arquitectura","República 180, Santiago","SANTIAGO",-33.450698,-70.667505),
    "PSICOLOGIA":("Fac. Psicología","Vergara 275, Santiago","SANTIAGO",-33.450654,-70.662012),
    "PERIODISMO":("Fac. Comunicación","Vergara 240, Santiago","SANTIAGO",-33.450069,-70.661918),
    "LITERATURA CREATIVA":("Fac. Comunicación","Vergara 240, Santiago","SANTIAGO",-33.450069,-70.661918),
    "PUBLICIDAD":("Fac. Comunicación","Vergara 240, Santiago","SANTIAGO",-33.450069,-70.661918),
    "PEDAGOGIA EN EDUCACION DIFERENCIAL CON MENCION EN DESARROLLO COGNITIVO":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "PEDAGOGIA EN EDUCACION GENERAL BASICA":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "PEDAGOGIA EN EDUCACION PARVULARIA":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "PEDAGOGIA EN HISTORIA Y CIENCIAS SOCIALES":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "PEDAGOGIA EN INGLES":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "PEDAGOGIA EN LENGUA CASTELLANA Y COMUNICACION":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "PEDAGOGIA MEDIA EN MATEMATICA":("Fac. Educación","Vergara 210, Santiago","SANTIAGO",-33.449904,-70.661937),
    "ADMINISTRACION PUBLICA":("Fac. Cs. Sociales","Ejército 333, Santiago","SANTIAGO",-33.451121,-70.660819),
    "ANTROPOLOGIA":("Fac. Cs. Sociales","Ejército 333, Santiago","SANTIAGO",-33.451121,-70.660819),
    "CIENCIA POLITICA":("Fac. Cs. Sociales","Ejército 333, Santiago","SANTIAGO",-33.451121,-70.660819),
    "SOCIOLOGIA":("Fac. Cs. Sociales","Ejército 333, Santiago","SANTIAGO",-33.451121,-70.660819),
    "BACHILLERATO EN CIENCIAS SOCIALES Y HUMANIDADES":("Fac. Cs. Sociales","Ejército 333, Santiago","SANTIAGO",-33.451121,-70.660819),
    "LICENCIATURA EN HISTORIA":("Fac. Cs. Sociales","Ejército 333, Santiago","SANTIAGO",-33.451121,-70.660819),
    "INGENIERIA CIVIL EN INFORMATICA Y TELECOMUNICACIONES":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "INGENIERIA CIVIL EN OBRAS CIVILES":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "INGENIERIA CIVIL INDUSTRIAL":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "INGENIERIA CIVIL PLAN COMUN":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "INGENIERIA EN ADMINISTRACION DE EMPRESAS":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "INGENIERIA EN INDUSTRIA Y LOGISTICA":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "INGENIERIA EN INFORMATICA Y GESTION":("Fac. Ingeniería","Ejército 441, Santiago","SANTIAGO",-33.452612,-70.660961),
    "MEDICINA":("Fac. Medicina","Ejército 141, Santiago","SANTIAGO",-33.448870,-70.661497),
    "ENFERMERIA":("Fac. Salud","Manuel Rodríguez Sur 253, Santiago","SANTIAGO",-33.450136,-70.660018),
    "KINESIOLOGIA":("Fac. Salud","Manuel Rodríguez Sur 253, Santiago","SANTIAGO",-33.450136,-70.660018),
    "OBSTETRICIA Y NEONATOLOGIA":("Fac. Salud","Manuel Rodríguez Sur 253, Santiago","SANTIAGO",-33.450136,-70.660018),
    "ODONTOLOGIA":("Fac. Salud","Manuel Rodríguez Sur 253, Santiago","SANTIAGO",-33.450136,-70.660018),
    "TECNOLOGIA MEDICA":("Fac. Salud","Manuel Rodríguez Sur 253, Santiago","SANTIAGO",-33.450136,-70.660018),
    "INGENIERIA COMERCIAL":("Fac. Economía","Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    "CONTADOR AUDITOR":("Fac. Economía","Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    "CONTADOR AUDITOR-CONTADOR PUBLICO":("Fac. Economía","Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    "BACHILLERATO EN ADMINISTRACION Y ECONOMIA":("Fac. Economía","Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
    "INGENIERIA EN CONTROL DE GESTION":("Fac. Economía","Av. Santa Clara 797, Huechuraba","HUECHURABA",-33.393839,-70.613043),
}
UDP_DEFAULT = ("Casa Central / Aulario","Ejército 412, Santiago","SANTIAGO",-33.452073,-70.660169)

# ══════════════════════════════════════════════════════════════════════════════
# CONSTRUCCIÓN
# ══════════════════════════════════════════════════════════════════════════════
DESAGREGAR = {70,3,39,13,2,42,20,155}
filas = []

def make_row(cod_inst,nomb_inst,tipo,cod_sede,nomb_sede,comuna,dir_,lat,lon,mat_total,n_pts=0):
    return dict(cod_inst=cod_inst,nomb_inst=nomb_inst,tipo_inst_1=tipo,
                cod_sede=cod_sede,nomb_sede=nomb_sede,comuna_sede=comuna,
                direccion=dir_,lat=lat,lon=lon,matricula_total=mat_total,n_puntos_geo=n_pts)

# Sin desagregar
for cod_inst,grp_geo in gdf.groupby('COD_INST'):
    if cod_inst in DESAGREGAR: continue
    mat_inst = mat[mat['cod_inst']==cod_inst]
    if mat_inst.empty: continue
    for (cs,ns,com,tipo),gm in mat_inst.groupby(['cod_sede','nomb_sede','comuna_sede','tipo_inst_1']):
        lat_c=round(grp_geo['lat'].mean(),6); lon_c=round(grp_geo['lon'].mean(),6)
        dr=grp_geo.iloc[0]; num=str(int(dr['NUMERO_DI'])) if pd.notna(dr['NUMERO_DI']) else ''
        filas.append(make_row(int(cod_inst),gm['nomb_inst'].iloc[0],tipo,int(cs),ns,com,
                              f"{dr['DIRECCION'].title()} {num}".strip(),lat_c,lon_c,len(gm),len(grp_geo)))

# Sin GeoJSON
for row in [
    (912,1,"CFT DE LA REGION METROPOLITANA DE SANTIAGO","Centros de Formación Técnica","Casa Central","PEÑALOLEN","Av. Grecia 750, Peñalolén",-33.4745,-70.5785),
    (912,2,"CFT DE LA REGION METROPOLITANA DE SANTIAGO","Centros de Formación Técnica","Peñaflor","PEÑAFLOR","Av. Loreto 262, Peñaflor",-33.6067,-70.9009),
    (912,3,"CFT DE LA REGION METROPOLITANA DE SANTIAGO","Centros de Formación Técnica","Estación Central","ESTACION CENTRAL","Av. Libertador B. O'Higgins 4020",-33.4587,-70.6995),
    (912,4,"CFT DE LA REGION METROPOLITANA DE SANTIAGO","Centros de Formación Técnica","Lampa","LAMPA","Av. Nicanor Plaza 18, Lampa",-33.2598,-70.6782),
    (912,10,"CFT DE LA REGION METROPOLITANA DE SANTIAGO","Centros de Formación Técnica","Isla de Maipo","ISLA DE MAIPO","Av. Tte. Cruz 890, Isla de Maipo",-33.6310,-70.9100),
    (16,1,"UNIVERSIDAD LA REPUBLICA","Universidades","Sede Santiago","SANTIAGO","Av. República 513, Santiago",-33.4524,-70.6571),
    (89,2,"PONTIFICIA UNIVERSIDAD CATOLICA DE VALPARAISO","Universidades","Providencia","PROVIDENCIA","Av. Providencia 1681, Providencia",-33.4283,-70.6130),
]:
    cod,cs,ni,ti,ns,com,dir_,lat,lon = row
    mi = mat[(mat['cod_inst']==cod)&(mat['cod_sede']==cs)]
    if mi.empty: continue
    filas.append(make_row(cod,ni,ti,cs,ns,com,dir_,lat,lon,len(mi),0))

# UCh
df_uch=mat[mat['cod_inst']==70].copy(); df_uch['_k']=df_uch['nomb_carrera'].apply(uch_key)
geo_uch=gdf[gdf['COD_INST']==70].copy()
geo_uch['_k']=geo_uch.apply(lambda r:"SUR" if r['COMUNA'].upper()=='LA PINTANA' else "SALUD" if r['COMUNA'].upper()=='INDEPENDENCIA' else "JGM" if 'NUÑOA' in r['COMUNA'].upper() or 'ÑUÑOA' in r['COMUNA'].upper() else "AB",axis=1)
for k,(nm,dir_,com,lat,lon) in uch_info.items():
    pts=geo_uch[geo_uch['_k']==k]
    if len(pts): lat,lon=round(pts['lat'].mean(),6),round(pts['lon'].mean(),6)
    mt=(df_uch['_k']==k).sum()
    if mt>0: filas.append(make_row(70,'UNIVERSIDAD DE CHILE','Universidades',1,nm,com,dir_,lat,lon,mt,len(pts)))

# UDP
df_udp=mat[mat['cod_inst']==3].copy()
udp_grupos=defaultdict(list)
for _,r in df_udp.iterrows():
    c=r['nomb_carrera']
    if c in udp_map: ns,dir_,com,lat,lon=udp_map[c]
    else: ns,dir_,com,lat,lon=UDP_DEFAULT
    udp_grupos[(ns,dir_,com,lat,lon)].append(1)
for (ns,dir_,com,lat,lon),lst in udp_grupos.items():
    if lst: filas.append(make_row(3,'UNIVERSIDAD DIEGO PORTALES','Universidades',1,ns,com,dir_,lat,lon,len(lst),0))

# USS
df_uss=mat[mat['cod_inst']==39].copy(); df_uss['_k']=df_uss['nomb_carrera'].apply(uss_key)
geo_uss=gdf[gdf['COD_INST']==39].copy()
geo_uss['_k']=geo_uss.apply(lambda r:"LL" if 'PROVIDENCIA' in r['COMUNA'].upper() else "BEL",axis=1)
for k,(nm,dir_,com,lat,lon) in uss_info.items():
    pts=geo_uss[geo_uss['_k']==k]
    if len(pts): lat,lon=round(pts['lat'].mean(),6),round(pts['lon'].mean(),6)
    mt=(df_uss['_k']==k).sum()
    if mt>0: filas.append(make_row(39,'UNIVERSIDAD SAN SEBASTIAN','Universidades',6,nm,com,dir_,lat,lon,mt,len(pts)))

# UST
df_ust=mat[mat['cod_inst']==13].copy(); df_ust['_k']=df_ust['nomb_carrera'].apply(ust_key)
geo_ust=gdf[gdf['COD_INST']==13].copy()
geo_ust['_k']=geo_ust.apply(lambda r:"SJ" if 'SAN JOAQU' in r['COMUNA'].upper() else "EJ",axis=1)
for k,(nm,dir_,com,lat,lon) in ust_info.items():
    pts=geo_ust[geo_ust['_k']==k]
    if len(pts): lat,lon=round(pts['lat'].mean(),6),round(pts['lon'].mean(),6)
    mt=(df_ust['_k']==k).sum()
    if mt>0: filas.append(make_row(13,'UNIVERSIDAD SANTO TOMAS','Universidades',1,nm,com,dir_,lat,lon,mt,len(pts)))

# UFT
df_uft=mat[mat['cod_inst']==2].copy(); df_uft['_k']=df_uft['nomb_carrera'].apply(uft_key)
for k,(nm,dir_,com,lat,lon) in uft_info.items():
    mt=(df_uft['_k']==k).sum()
    if mt>0: filas.append(make_row(2,'UNIVERSIDAD FINIS TERRAE','Universidades',1,nm,com,dir_,lat,lon,mt,0))

# UCSH
df_ucsh=mat[mat['cod_inst']==42].copy(); df_ucsh['_k']=df_ucsh['nomb_carrera'].apply(ucsh_key)
for k,(nm,dir_,com,lat,lon) in ucsh_info.items():
    mt=(df_ucsh['_k']==k).sum()
    if mt>0: filas.append(make_row(42,'UNIVERSIDAD CATOLICA CARDENAL RAUL SILVA HENRIQUEZ','Universidades',1,nm,com,dir_,lat,lon,mt,0))

# UNAB
df_unab=mat[mat['cod_inst']==20].copy()
unab_grupos=defaultdict(list)
for _,r in df_unab.iterrows():
    res=unab_sede(r)
    ns,dir_,com,lat,lon=res[0],res[1],res[2],res[3],res[4]
    unab_grupos[(ns,dir_,com,lat,lon)].append(1)
for (ns,dir_,com,lat,lon),lst in unab_grupos.items():
    if lst: filas.append(make_row(20,'UNIVERSIDAD ANDRES BELLO','Universidades',1,ns,com,dir_,lat,lon,len(lst),0))

# IPLL
df_ipll=mat[mat['cod_inst']==155].copy(); df_ipll['_k']=df_ipll['nomb_carrera'].apply(ipll_key)
for k,(nm,dir_,com,lat,lon) in ipll_info.items():
    mt=(df_ipll['_k']==k).sum()
    if mt>0: filas.append(make_row(155,'IP LOS LEONES','Institutos Profesionales',2,nm,com,dir_,lat,lon,mt,0))

# ══════════════════════════════════════════════════════════════════════════════
result=(pd.DataFrame(filas).sort_values('matricula_total',ascending=False).reset_index(drop=True))
print(f"\nTotal sedes: {len(result)} | Sin coords: {result['lat'].isna().sum()} | Matrícula: {result['matricula_total'].sum():,}")

print("\n=== VERIFICACIÓN ===")
for cod,nom in [(70,'UCH'),(3,'UDP'),(39,'USS'),(13,'UST'),(2,'UFT'),(42,'UCSH'),(20,'UNAB'),(155,'IPLL')]:
    sub=result[result['cod_inst']==cod]
    orig=len(mat[mat['cod_inst']==cod])
    tot=sub['matricula_total'].sum()
    ok="✓" if tot==orig else f"✗ diff={tot-orig}"
    print(f"  [{cod}] {nom}: {tot:,}/{orig:,} {ok} — {len(sub)} sedes")
    print(sub[['nomb_sede','comuna_sede','matricula_total']].to_string(index=False))

result.to_csv('/home/claude/sedes_v7.csv',index=False)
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
with open('/home/claude/sedes_v7.geojson','w',encoding='utf-8') as f:
    json.dump({"type":"FeatureCollection","features":features},f,ensure_ascii=False,indent=2)
print(f"\n✓ GeoJSON: {len(features)} features")
