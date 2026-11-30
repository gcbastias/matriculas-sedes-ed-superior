"""Paso 12: capa v2 -> capa final.
- Actualiza `direccion` de las sedes con dirección repetida (fuente 1: base IDE de establecimientos
  de educación superior Mineduc/SIES; fuente 2: sitio web institucional).
- Fusiona el duplicado de la PUCV (se conserva EDU-148, matrícula 47 = valor SIES presencial RM).
- Agrega `fuente_direccion` y retira de `revisar` la nota 'punto movido...' en filas ya validadas.
"""
import re, geopandas as gpd
OUT = '/mnt/user-data/outputs'
g = gpd.read_file(f'{OUT}/educacion_superior_sedes_v2.geojson')
g['fuente_direccion'] = ''

IDE = 'Base IDE establecimientos ed. superior (Mineduc/SIES)'
WEB = 'Sitio web institucional'
DIR = {  # id: (direccion, fuente, nota para revisar | None)
 'EDU-43':  ('Vergara 165, Santiago', IDE, None),
 'EDU-70':  ('Vergara 165, Santiago', IDE, None),
 'EDU-87':  ('Avenida Vicuña Mackenna 4835, San Joaquín', IDE, None),
 'EDU-52':  ('Avenida Vicuña Mackenna 4835, San Joaquín', IDE, None),
 'EDU-59':  ('Troncal San Francisco 331, Puente Alto', IDE,
             'Dirección IDE (2020) queda a ~2.250 m del punto validado: confirmar dirección actual de la sede'),
 'EDU-106': ('Huérfanos 1869, Santiago', IDE,
             'Base IDE tiene también Huérfanos 1886 a igual distancia (22 m): confirmar número'),
 'EDU-60':  ('Condell 343, Providencia', IDE, None),
 'EDU-37':  ('General Gana 1702, Santiago', IDE, None),
 'EDU-68':  ('Avenida Viel 1497, Santiago', IDE, None),
 'EDU-129': ('José Massoud Sarquis 482, Melipilla', WEB, None),   # no está en la base IDE
 'EDU-20':  ('Manuel Montt 948, Providencia', IDE, None),
 'EDU-24':  ('República 71, Santiago', IDE, None),
 'EDU-67':  ('Walker Martínez 1360, La Florida', IDE, None),
 'EDU-86':  ('5 de Abril 620, Maipú', IDE, None),
 'EDU-117': ('Fernando Manterola 789, Providencia', IDE + ' + sitio web', None),
 'EDU-139': ('Fernando Manterola 789, Providencia', IDE + ' + sitio web', None),
}
for k, (d, f, nota) in DIR.items():
    i = g.index[g['id'] == k][0]
    g.at[i, 'direccion'] = d
    g.at[i, 'fuente_direccion'] = f
    r = re.sub(r'(\s*\|\s*)?punto movido [^|]*', '', g.at[i, 'revisar']).strip(' |')
    g.at[i, 'revisar'] = (r + ' | ' if r and nota else r) + (nota or '')

# fusión PUCV: EDU-147 es duplicado exacto de EDU-148 (mismo SIES cod_sede=2, 47 estudiantes)
assert (g[g.id.isin(['EDU-147', 'EDU-148'])].matricula == 47).all()
g = g[g.id != 'EDU-147'].copy()
g.loc[g.id == 'EDU-148', 'revisar'] = 'Fusionado con EDU-147 (duplicado). Dirección sin fuente en base IDE; verificar.'

cols = ['id', 'inst', 'sede', 'tipo', 'comuna', 'matricula', 'direccion', 'fuente_direccion', 'kind', 'revisar']
g = g[cols + ['geometry']].reset_index(drop=True)
g.to_file(f'{OUT}/educacion_superior_sedes_FINAL.geojson', driver='GeoJSON')
g.assign(lon=g.geometry.x.round(6), lat=g.geometry.y.round(6)).drop(columns='geometry') \
 .to_csv(f'{OUT}/educacion_superior_sedes_FINAL.csv', index=False, encoding='utf-8-sig')
print(len(g), int(g.matricula.sum()), (g.revisar != '').sum())
