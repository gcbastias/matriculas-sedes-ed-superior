# Extraído de la bitácora de la sesión (2026-06-09T15:26:11.163Z)
import pandas as pd, json

df = pd.read_csv('/home/claude/sedes_final.csv')

# ══════════════════════════════════════════════════════════════════════════════
# DICCIONARIO DE CORRECCIONES VERIFICADAS
# Formato: (cod_inst, cod_sede o nomb_sede) → (direccion_correcta, lat, lon)
# Fuentes: sitios web oficiales de cada institución
# ══════════════════════════════════════════════════════════════════════════════

FIXES = []

def fix(cod, sede_kw, dir_, lat, lon):
    """Corrección por keyword en nomb_sede."""
    FIXES.append(('kw', cod, sede_kw, dir_, lat, lon))

def fix_cs(cod, cod_sede, dir_, lat, lon):
    """Corrección por cod_sede exacto."""
    FIXES.append(('cs', cod, cod_sede, dir_, lat, lon))

# ── DUOC UC (111) — 12 sedes, fuente: duoc.cl/nosotros/donde-estamos/sedes ────
fix(111, 'MAIPU',              'Av. Esquina Blanca 501, Maipú',                   -33.511750, -70.752147)
fix(111, 'SAN BERNARDO',       'Freire 857, San Bernardo',                         -33.598774, -70.705272)
fix(111, 'PUENTE ALTO',        'Av. Concha y Toro 1340, Puente Alto',              -33.598534, -70.579015)
fix(111, 'ANTONIO VARAS',      'Antonio Varas 666, Providencia',                   -33.433000, -70.614888)
fix(111, 'SAN JOAQUIN',        'Av. Vicuña Mackenna 4917, San Joaquín',            -33.499950, -70.616428)
fix(111, 'PADRE ALONSO',       'Padre Alonso de Ovalle 1586, Santiago',            -33.447257, -70.657323)
fix(111, 'PLAZA VESPUCIO',     'Froilán Roa 7107, La Florida',                     -33.516009, -70.598207)
fix(111, 'PLAZA NORTE',        'Calle Nueva 1660, Huechuraba',                     -33.363242, -70.678037)
fix(111, 'SAN CARLOS',         'Camino El Alba 12881, Las Condes',                 -33.400140, -70.506591)
fix(111, 'ALAMEDA',            'Av. España 8, Santiago',                           -33.448879, -70.669951)
fix(111, 'MELIPILLA',          'Serrano 1105, Melipilla',                           -33.693976, -71.214432)
fix(111, 'PLAZA OESTE',        'Av. Américo Vespucio 1501, Cerrillos',             -33.515181, -70.718433)

# ── IP INACAP (100) — fuente: portal.inacap.cl/sedes ─────────────────────────
fix(100, 'SEDE MAIPU',         'Av. Américo Vespucio 974, Maipú',                  -33.480339, -70.755898)
fix(100, 'SEDE RENCA',         'Bravo de Saravia 2980, Renca',                     -33.405349, -70.682658)
fix(100, 'SEDE SANTIAGO SUR',  'Av. Vicuña Mackenna 3864, Macul',                  -33.490369, -70.617041)
fix(100, 'SEDE APOQUINDO',     'Av. Apoquindo 7282, Las Condes',                   -33.407316, -70.552120)
fix(100, 'SEDE SANTIAGO CENT', 'Almirante Barroso 76, Santiago',                   -33.443675, -70.662459)
fix(100, 'SEDE PUENTE ALTO',   'Av. Concha y Toro 2730, Puente Alto',              -33.585495, -70.581263)
fix(100, 'SEDE LA GRANJA',     'Av. Américo Vespucio 315, La Granja',              -33.542100, -70.623900)
fix(100, 'SEDE ÑUÑOA',         'Brown Norte 290, Ñuñoa',                           -33.452566, -70.591924)

# ── CFT INACAP (430) — mismas sedes ──────────────────────────────────────────
fix(430, 'SEDE MAIPU',         'Av. Américo Vespucio 974, Maipú',                  -33.480339, -70.755898)
fix(430, 'SEDE RENCA',         'Bravo de Saravia 2980, Renca',                     -33.405349, -70.682658)
fix(430, 'SANTIAGO SUR',       'Av. Vicuña Mackenna 3864, Macul',                  -33.490369, -70.617041)
fix(430, 'SEDE APOQUINDO',     'Av. Apoquindo 7282, Las Condes',                   -33.407316, -70.552120)
fix(430, 'SANTIAGO CENTRO',    'Almirante Barroso 76, Santiago',                   -33.443675, -70.662459)
fix(430, 'SEDE PUENTE ALTO',   'Av. Concha y Toro 2730, Puente Alto',              -33.585495, -70.581263)
fix(430, 'SEDE LA GRANJA',     'Av. Américo Vespucio 315, La Granja',              -33.542100, -70.623900)
fix(430, 'SEDE ÑUÑOA',         'Brown Norte 290, Ñuñoa',                           -33.452566, -70.591924)

# ── IP AIEP (143) — fuente: aiep.cl/sedes ─────────────────────────────────────
fix(143, 'BELLAVISTA',         'Bellavista 0121, Providencia',                     -33.435038, -70.634433)
fix(143, 'BARRIO UNIVERSITARIO','Ejército 49, Santiago',                            -33.447514, -70.661697)
fix(143, 'SAN JOAQUIN',        'Av. Vicuña Mackenna 4685, San Joaquín',            -33.497032, -70.616718)
fix(143, 'MAIPU',              'Chacabuco 40, Maipú',                               -33.509126, -70.757820)
fix(143, 'SANTIAGO NORTE',     'Av. Américo Vespucio 1796, Conchalí',              -33.367832, -70.680638)
fix(143, 'SAN BERNARDO',       'San José 672, San Bernardo',                        -33.595759, -70.707540)
fix(143, 'PROVIDENCIA',        'Triana 820, Providencia',                           -33.433319, -70.624505)

# ── PUC (86) — fuente: uc.cl ──────────────────────────────────────────────────
fix(86, 'SAN JOAQUIN',         'Av. Vicuña Mackenna 4860, Macul',                  -33.499587, -70.615439)
fix(86, 'CASA CENTRAL',        'Av. Libertador B. O\'Higgins 340, Santiago',       -33.441255, -70.641291)
fix(86, 'LO CONTADOR',         'El Comendador 1916, Providencia',                  -33.419990, -70.618073)
fix(86, 'ORIENTE',             'Av. Jaime Guzmán Errázuriz 3300, Ñuñoa',           -33.445788, -70.593795)

# ── USM (88) ──────────────────────────────────────────────────────────────────
fix(88, 'SAN JOAQUIN',         'Av. Vicuña Mackenna 3919, San Joaquín',            -33.489961, -70.618667)
fix(88, 'VITACURA',            'Av. Santa María 6400, Vitacura',                   -33.377570, -70.577393)

# ── UAI (23) ──────────────────────────────────────────────────────────────────
fix(23, 'PEÑALOLEN',           'Diagonal Las Torres 2640, Peñalolén',              -33.484521, -70.518245)
fix(23, 'VITACURA',            'Av. Santa María 5870, Vitacura',                   -33.380148, -70.586067)
fix(23, 'ERRAZURIZ',           'Av. Presidente Errázuriz 3485, Las Condes',        -33.421084, -70.591853)

# ── UDD (45) ──────────────────────────────────────────────────────────────────
fix(45, 'S.C. APOQUINDO',      'Av. Plaza 680, Las Condes',                        -33.391302, -70.501203)
fix(45, 'LAS CONDES',          'Av. Las Condes 12438, Lo Barnechea',               -33.371624, -70.516360)

# ── U Mayor (10) — fuente: umayor.cl/firma ────────────────────────────────────
fix(10, 'HUECHURABA',          'Camino La Pirámide 5750, Huechuraba',              -33.377535, -70.613552)
fix(10, 'MANUEL MONTT',        'Manuel Montt 367, Providencia',                    -33.431927, -70.618752)
fix(10, 'DEL CLAUSTRO',        'Av. Portugal 351, Santiago',                       -33.446859, -70.636701)
fix(10, 'ORIENTE',             'Apoquindo 6949, Las Condes',                       -33.408149, -70.557905)
fix(10, 'ALAMEDA',             'Av. Libertador B. O\'Higgins 2027, Santiago',      -33.445958, -70.663719)
fix(10, 'SANTO DOMINGO',       'Santo Domingo 711, Santiago',                      -33.435356, -70.647680)
fix(10, 'ALONSO DE CORDOVA',   'Av. Alonso de Córdova 5495, Las Condes',           -33.419441, -70.591184)
fix(10, 'CONSERVATORIO',       'Apoquindo 5009, Las Condes',                       -33.411826, -70.576261)
fix(10, 'REPUBLICA',           'Av. Libertador B. O\'Higgins 2240, Santiago',      -33.448188, -70.667267)

# ── UTEM (85) ────────────────────────────────────────────────────────────────
fix(85, 'CASA CENTRAL',        'Dieciocho 161, Santiago',                          -33.449348, -70.657434)
fix(85, 'SEDE MACUL',          'José Pedro Alessandri 1242, Ñuñoa',               -33.467530, -70.597418)
fix(85, 'SEDE PROVIDENCIA',    'Dr. Hernán Alessandri 644, Providencia',           -33.434595, -70.625450)

# ── U SEK (17) — fuente: wikipedia + mercantil ───────────────────────────────
# Sede Santiago Centro = Campus Providencia (Fernando Manterola 789)
# Sede Providencia = también en Providencia (mismo campus, edificio diferente)
# Sede Parque Arrieta = INACTIVA acadámicamente → fusionar con Providencia
fix(17, 'SANTIAGO CENTRO',     'Fernando Manterola 789, Providencia',              -33.434475, -70.643837)
fix(17, 'SEDE PROVIDENCIA',    'Fernando Manterola 789, Providencia',              -33.434475, -70.643837)
fix(17, 'PARQUE ARRIETA',      'Fernando Manterola 789, Providencia',              -33.434475, -70.643837)

# ── UNAB (20) — Casona Las Condes: Fernández Concha 700 ──────────────────────
# Coordenada GeoJSON: -33.376307, -70.504599 corresponde a "Camino de la Posada 13455"
# que es la dirección real del predio (sector San Carlos de Apoquindo)
# Coordenada correcta para Fernández Concha 700, Las Condes
fix(20, 'CASONA LAS CONDES',   'Fernández Concha 700, Las Condes',                 -33.407800, -70.579500)

# ── USACH (71) — campus Estación Central ─────────────────────────────────────
# Coordenada actual: centroide de 22 pts en Estación Central → correcto
# Dirección en tabla: "Avenida Portales 3510" (sector 7) — no es la principal
# Dirección oficial: Av. Libertador B. O'Higgins 3363
fix(71, 'CASA CENTRAL',        'Av. Libertador B. O\'Higgins 3363, Estación Central', -33.449609, -70.680901)

# ══════════════════════════════════════════════════════════════════════════════
# APLICAR CORRECCIONES
# ══════════════════════════════════════════════════════════════════════════════
applied = 0
for fix_item in FIXES:
    tipo = fix_item[0]
    cod  = fix_item[1]
    if tipo == 'kw':
        _, _, kw, dir_, lat, lon = fix_item
        mask = (df['cod_inst']==cod) & (df['nomb_sede'].str.upper().str.contains(kw.upper()))
    else:
        _, _, cs, dir_, lat, lon = fix_item
        mask = (df['cod_inst']==cod) & (df['cod_sede']==cs)
    n = mask.sum()
    if n > 0:
        df.loc[mask,'direccion'] = dir_
        df.loc[mask,'lat'] = lat
        df.loc[mask,'lon'] = lon
        applied += n

print(f"Correcciones aplicadas: {applied}")

# ── Verificación final ────────────────────────────────────────────────────────
print(f"\nTotal sedes: {len(df)} | Matrícula: {df['matricula_total'].sum():,}")

# Bbox RM
fuera = df[(df['lat']<-34.4)|(df['lat']>-32.9)|(df['lon']<-71.7)|(df['lon']>-70.0)]
if len(fuera):
    print("⚠ FUERA DE RM:"); print(fuera[['nomb_inst','nomb_sede','lat','lon']].to_string())
else:
    print("✓ Todos dentro de RM")

# Muestra instituciones clave
for cod in [111, 100, 430, 143, 86, 10, 23, 88, 85, 17, 45, 71, 20]:
    sub = df[df['cod_inst']==cod]
    nomb = sub['nomb_inst'].iloc[0] if len(sub) else '?'
    print(f"\n[{cod}] {nomb}")
    print(sub[['nomb_sede','direccion','lat','lon']].to_string(index=False))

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
print(f"\n✓ GeoJSON: {len(features)} features")
