# Extraído de la bitácora de la sesión (2026-06-09T19:45:05.701Z)
import pandas as pd, json

mat = pd.read_csv("/mnt/user-data/uploads/matriculas_2025_RM.csv", low_memory=False)
uch = mat[mat['cod_inst']==70].copy()

# ══════════════════════════════════════════════════════════════════════════════
# MAPEO DEFINITIVO UCh — 8 campus verificados con GeoJSON
# ══════════════════════════════════════════════════════════════════════════════
#
# Campus Beauchef     → Blanco Encalada/Tupper/Beauchef/Domeyko, Santiago
#   FCFM: Ing. Civil y todas sus menciones, Matemáticas, Física, Astronomía,
#   Geofísica, Geología, Ing. Sonido, Ing. Recursos Hídricos
#
# Campus Andrés Bello → Diagonal Paraguay/Portugal, Santiago
#   Arquitectura, Programa Bachillerato, INAP (parcial)
#
# Casa Central        → Alameda 1058 + Teatro Nacional Morandé 25, Santiago
#   Rectoría (admin), Fac. Artes: Teatro, Cine, Danza, Artes Plásticas,
#   Música, Teatro Nacional, MAC
#
# Campus Derecho      → Pío Nono 1 / Santa María 76-200, Providencia
#   Derecho y sus posgrados
#
# Campus FEN          → Andrés Bello 2365, Providencia
#   Ing. Comercial, Contador Auditor, Ing. Control Gestión, posgrados FEN
#
# Campus Juan Gómez Millas → Carrera Pinto 1025, Ñuñoa
#   Filosofía/Humanidades, Cs. Sociales (Soc, Psico, Geo, Hist, Trab. Social),
#   Lic. Artes Visuales, Composición Musical, Interpretación Musical,
#   Teoría Música, Teoría e Historia del Arte, Diseño, Pedagogías, Ciencias
#   (Biología, Química), FACSO
#
# Campus Eloísa Díaz  → Independencia 1027, Independencia
#   Medicina, Odontología, QF, Bioquímica, Enfermería, Kine, TO, Fono,
#   Nutrición, Obstetricia, TM, especialidades médicas
#
# Campus Sur          → Santa Rosa 11315, La Pintana
#   Agronomía, Veterinaria, Forestal, Alimentos, RRNN

CAMPUS_MAP = {
    # ── BEAUCHEF ────────────────────────────────────────────────────────────────
    "INGENIERIA CIVIL":                     "BEAUCHEF",
    "INGENIERIA CIVIL DE MINAS":            "BEAUCHEF",
    "INGENIERIA CIVIL ELECTRICA":           "BEAUCHEF",
    "INGENIERIA CIVIL EN BIOTECNOLOGIA":    "BEAUCHEF",
    "INGENIERIA CIVIL EN COMPUTACION":      "BEAUCHEF",
    "INGENIERIA CIVIL INDUSTRIAL":          "BEAUCHEF",
    "INGENIERIA CIVIL MATEMATICA":          "BEAUCHEF",
    "INGENIERIA CIVIL MECANICA":            "BEAUCHEF",
    "INGENIERIA CIVIL QUIMICA":             "BEAUCHEF",
    "INGENIERIA Y CIENCIAS - PLAN COMUN":   "BEAUCHEF",
    "INGENIERIA EN RECURSOS HIDRICOS":      "BEAUCHEF",
    "INGENIERIA EN SONIDO":                 "BEAUCHEF",
    "GEOFISICA":                            "BEAUCHEF",
    "GEOLOGIA":                             "BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN MATEMATICAS":                          "BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN ASTRONOMIA O FISICA":                  "BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN ASTRONOMIA, GEOFISICA O FISICA":       "BEAUCHEF",
    "LICENCIATURA EN CIENCIAS CON MENCION EN FISICA":                               "BEAUCHEF",
    # ── ANDRÉS BELLO ────────────────────────────────────────────────────────────
    "ARQUITECTURA":                         "AB",
    "PROGRAMA ACADEMICO DE BACHILLERATO":   "AB",
    # ── CASA CENTRAL (Artes, Teatro, Cine, Danza, Música) ────────────────────────
    "ACTUACION TEATRAL":                    "CC",
    "DANZA":                                "CC",
    "CINE Y TELEVISION":                    "CC",
    "ARTES PLASTICAS":                      "CC",
    "DISEÑO TEATRAL":                       "CC",
    # ── DERECHO ─────────────────────────────────────────────────────────────────
    "DERECHO":                              "DERECHO",
    # ── FEN ─────────────────────────────────────────────────────────────────────
    "INGENIERIA COMERCIAL":                 "FEN",
    "CONTADOR AUDITOR":                     "FEN",
    "INGENIERIA EN INFORMACION Y CONTROL DE GESTION":       "FEN",
    "INGENIERIA EN INFORMACION Y CONTROL DE GESTION Y/O CONTADOR AUDITOR": "FEN",
    # ── JGM ──────────────────────────────────────────────────────────────────────
    "DISEÑO":                               "JGM",
    "LICENCIATURA EN ARTES CON MENCION EN ARTES VISUALES":  "JGM",
    "LICENCIATURA EN ARTES CON MENCION EN COMPOSICION":     "JGM",
    "ETAPA BASICA DE LA LICENCIATURA EN ARTES CON MENCION EN INTERPRETACION MUSICAL": "JGM",
    "INTERPRETACION MUSICAL":               "JGM",
    "TEORIA DE LA MUSICA":                  "JGM",
    "TEORIA E HISTORIA DEL ARTE":           "JGM",
    "LICENCIATURA EN FILOSOFIA":            "JGM",
    "LICENCIATURA EN HISTORIA":             "JGM",
    "LICENCIATURA EN LINGÜISTICA Y LITERATURA":             "JGM",
    "LICENCIATURA EN LINGÜISTICA Y LITERATURA INGLESAS":    "JGM",
    "ANTROPOLOGIA-ARQUEOLOGIA":             "JGM",
    "GEOGRAFIA":                            "JGM",
    "HISTORIA":                             "JGM",
    "SOCIOLOGIA":                           "JGM",
    "PSICOLOGIA":                           "JGM",
    "TRABAJO SOCIAL":                       "JGM",
    "PERIODISMO":                           "JGM",  # Fac. Comunicación → JGM
    "PEDAGOGIA EN EDUCACION BASICA":        "JGM",
    "PEDAGOGIA EN EDUCACION ESPECIAL":      "JGM",
    "PEDAGOGIA EN EDUCACION FISICA":        "JGM",
    "PEDAGOGIA EN EDUCACION MEDIA EN ASIGNATURAS CIENTIFICO-HUMANISTAS": "JGM",
    "PEDAGOGIA EN EDUCACION MEDIA EN BIOLOGIA Y QUIMICA":  "JGM",
    "PEDAGOGIA EN EDUCACION MEDIA EN MATEMATICAS Y FISICA": "JGM",
    "PEDAGOGIA EN EDUCACION PARVULARIA":    "JGM",
    "LICENCIATURA EN CIENCIAS CON MENCION EN BIOLOGIA":     "JGM",
    "LICENCIATURA EN CIENCIAS CON MENCION EN QUIMICA":      "JGM",  # Fac. Ciencias JGM
    # ── ELOÍSA DÍAZ ─────────────────────────────────────────────────────────────
    "MEDICINA":                             "ELISA",
    "ENFERMERIA":                           "ELISA",
    "FONOAUDIOLOGIA":                       "ELISA",
    "KINESIOLOGIA":                         "ELISA",
    "NUTRICION Y DIETETICA":                "ELISA",
    "OBSTETRICIA Y PUERICULTURA":           "ELISA",
    "TECNOLOGIA MEDICA":                    "ELISA",
    "TERAPIA OCUPACIONAL":                  "ELISA",
    "ODONTOLOGIA":                          "ELISA",
    "QUIMICA Y FARMACIA":                   "ELISA",
    "BIOQUIMICA":                           "ELISA",
    "INGENIERIA EN BIOTECNOLOGIA MOLECULAR": "ELISA",
    "QUIMICA":                              "ELISA",
    "QUIMICA AMBIENTAL":                    "ELISA",
    # ── SUR ──────────────────────────────────────────────────────────────────────
    "INGENIERIA AGRONOMICA":                "SUR",
    "MEDICINA VETERINARIA":                 "SUR",
    "INGENIERIA FORESTAL":                  "SUR",
    "INGENIERIA EN RECURSOS NATURALES RENOVABLES": "SUR",
    "INGENIERIA DE LA MADERA":              "SUR",
    "INGENIERIA EN ALIMENTOS":              "SUR",
    "BIOLOGIA CON MENCION EN MEDIO AMBIENTE": "SUR",
    # ── ESTUDIOS INTERNACIONALES → AB (INAP, Obispo Salas / Santa Lucía) ────────
    "ESTUDIOS INTERNACIONALES":             "AB",
    "ADMINISTRACION PUBLICA":               "AB",
    "CIENCIA POLITICA":                     "AB",
}

def asignar(c):
    if c in CAMPUS_MAP:
        return CAMPUS_MAP[c]
    # Especialidades médicas → Eloísa Díaz
    if c.startswith("TITULO DE PROFESIONAL ESPECIALISTA") or \
       c.startswith("TITULO PROFESIONAL DE ESPECIALISTA"):
        return "ELISA"
    # Posgrados por keyword
    kw_beauchef = ["CIENCIAS DE LA INGENIERIA","CIENCIAS MENCION GEOLOG","CIENCIAS MENCION GEOFISICA",
                   "CIENCIAS MENCION ASTRONOMIA","CIENCIAS MENCION MATEMATICAS","CIENCIAS MENCION COMPUTACION",
                   "CIENCIAS CON MENCION EN FISICA","COMPUTACION","INGENIERIA CIVIL","INGENIERIA ELECTRICA",
                   "INGENIERIA MECANICA","INGENIERIA DE MINAS","SISTEMAS DE INGENIERIA","MINERIA",
                   "MATEMATICAS APLICADAS","METEOROLOGIA","INNOVACION Y EMPRENDIMIENTO"]
    kw_fen   = ["ADMINISTRACION MBA","ANALISIS ECONOMICO","CONTROL DE GESTION","ECONOMIA",
                "FINANZAS","MARKETING","TRIBUTACION","CONTABILIDAD","GESTION Y DIRECCION",
                "GESTION DE OPERACIONES","GESTION DE PERSONAS","GESTION PARA LA GLOBALIZACION",
                "SISTEMAS DE INFORMACION","TECNOLOGIA DE LA INFORMACION","INGENIERIA DE NEGOCIOS",
                "CIENCIA DE DATOS","DOCTORADO EN ECONOMIA","DOCTORADO EN ADMINISTRACION"]
    kw_derecho = ["DERECHO AMBIENTAL","DERECHO PENAL","DERECHO TRIBUTARIO","MAGISTER EN DERECHO",
                  "DOCTORADO EN DERECHO"]
    kw_elisa = ["SALUD PUBLICA","BIOETICA","BIOQUIMICA","CIENCIAS BIOLOGICAS","FARMAC",
                "CIENCIAS ODONTO","EDUCACION EN CIENCIAS DE LA SALUD","ENVEJECIMIENTO",
                "GENETICA","INFORMATICA MEDICA","MICROBIOLOGIA","NEUROCIENCIAS","NUTRICION",
                "OCUPACION Y TERAPIA","PARASITOLOGIA","SALUD MENTAL","QUIMICA","BIOESTADISTICA",
                "CIENCIAS MEDICAS","CIENCIAS BIOMEDICAS","BIOTECNOLOGIA MOLECULAR",
                "DOCTORADO EN BIOQUIMICA","DOCTORADO EN FARMACOL","DOCTORADO EN QUIMICA",
                "DOCTORADO EN SALUD","DOCTORADO EN NUTRICION","CIENCIAS DE LA FONOAUD"]
    kw_jgm   = ["FILOSOFIA","HISTORIA","LITERATURA","PSICOLOGIA","SOCIOLOG","GEOGRAFIA",
                "ARQUEOLOGIA","LINGÜISTICA","ARTES","INTERPRETACION MUSICAL","COMPOSICION MUSICAL",
                "TEORIA E HISTORIA","ARTES MEDIALES","ESTUDIOS COGNITIVOS","ESTUDIOS DE GENERO",
                "ESTUDIOS INTERDISCIPLINARIOS","PRACTICAS COREOGRAFICAS","TRABAJO SOCIAL",
                "EDUCACION","DIDACTICA","INVESTIGACION EN EDUCACION","CIENCIAS SOCIALES",
                "ESTUDIOS LATINOAMERICANOS","GESTION CULTURAL","GESTION EDUCACIONAL",
                "DOCTORADO EN PSICOLOGIA","DOCTORADO EN FILOSOFIA","DOCTORADO EN HISTORIA",
                "DOCTORADO EN LITERATURA","DOCTORADO EN EDUCACION","DOCTORADO EN CIENCIAS SOCIALES",
                "DOCTORADO EN PSICOTERAPIA","CINE DOCUMENTAL","COMUNICACION"]
    kw_ab    = ["ARQUITECTURA","URBANISMO","HABITAT","INTERVENCION DEL PATRIMONIO",
                "POLITICAS PUBLICAS","GOBIERNO","GESTION Y POLITICAS","GESTION Y PLANIFICACION",
                "CRIMINOLOGIA","COMUNICACION POLITICA","COMUNICACION SOCIAL",
                "CIENCIA POLITICA","DESARROLLO Y COOPERACION","ESTUDIOS INTERNACIONALES",
                "GESTION Y DESARROLLO REGIONAL","ANALISIS SISTEMICO","TERRITORIO",
                "DOCTORADO EN ESTUDIOS INTERNACIONALES","DOCTORADO EN ESTUDIOS LATINOAMERICANOS"]
    kw_sur   = ["AGROPECUARIAS","ANIMALES Y VETERINARIAS","ACUICULTURA","ALIMENTOS MENCION",
                "SILVOAGROPECUARIAS","AREAS SILVESTRES","SUELOS Y AGUAS","ENOLOGIA",
                "ECOLOGIA Y BIOLOGIA EVOLUTIVA","GESTION TERRITORIAL","AGROECOLOGIA","MANEJO"]
    for kw in kw_beauchef:
        if kw in c: return "BEAUCHEF"
    for kw in kw_fen:
        if kw in c: return "FEN"
    for kw in kw_derecho:
        if kw in c: return "DERECHO"
    for kw in kw_elisa:
        if kw in c: return "ELISA"
    for kw in kw_sur:
        if kw in c: return "SUR"
    for kw in kw_jgm:
        if kw in c: return "JGM"
    for kw in kw_ab:
        if kw in c: return "AB"
    # Diplomas de postitulo psicología → JGM
    if "DIPLOMA DE POSTITULO" in c or "CURSO DE ESPECIALIZACION DE POSTITULO" in c:
        return "JGM"
    return "AB"  # default

uch['campus'] = uch['nomb_carrera'].apply(asignar)
dist = uch.groupby('campus').size().reset_index(name='mat').sort_values('mat',ascending=False)
total = dist['mat'].sum()
print("Distribución matrícula UCh por campus:")
for _, r in dist.iterrows():
    print(f"  {r['campus']:10s}: {r['mat']:6,}  ({r['mat']/total*100:.1f}%)")
print(f"  {'TOTAL':10s}: {total:6,}")

# Verificar qué quedó en AB para detectar algo que debería ir a otro campus
print("\nCarreras asignadas a AB (revisar):")
for c in sorted(uch[uch['campus']=='AB']['nomb_carrera'].unique()):
    n = len(uch[(uch['campus']=='AB') & (uch['nomb_carrera']==c)])
    print(f"  {n:>4}  {c}")
