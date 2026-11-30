"""Paso 13: direcciones de Autónoma El Llano, U. Central (EDU-35) y CFT Santo Tomás Puente Alto. Entrada/salida: capa FINAL."""
import geopandas as gpd
P = '/mnt/user-data/outputs/educacion_superior_sedes_FINAL'
g = gpd.read_file(P + '.geojson')
IDE = 'Base IDE establecimientos ed. superior (Mineduc/SIES)'
CAMB = {
 'EDU-26': ('Los Castaños 3412, San Miguel', IDE, 'Dirección IDE (Campus San Miguel) a 54 m del punto'),
 'EDU-35': ('Avenida Santa Isabel 1278, Santiago', IDE, 'Dirección IDE (Campus Vicente Kovacevic II) a 74 m del punto; Kovacevic I (Santa Isabel 1186) a 76 m'),
 'EDU-59': ('Avenida Troncal San Francisco 331, Puente Alto', 'Sitio web CFT Santo Tomás + base IDE',
            'Dirección oficial (0331, ex Gabriela Oriente) queda a ~2.250 m del punto, que se mantuvo por validación en Google Maps/OSM: confirmar'),
}
for k, (d, f, n) in CAMB.items():
    i = g.index[g['id'] == k][0]
    g.at[i, 'direccion'], g.at[i, 'fuente_direccion'] = d, f
    g.at[i, 'revisar'] = n
g.to_file(P + '.geojson', driver='GeoJSON')
g.assign(lon=g.geometry.x.round(6), lat=g.geometry.y.round(6)).drop(columns='geometry').to_csv(P + '.csv', index=False, encoding='utf-8-sig')
print(len(g), int(g.matricula.sum()))
