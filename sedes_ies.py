"""Pipeline replicable: capa de sedes de educación superior con matrícula (SIES/Mineduc).

Etapas (cada una lee la anterior desde salidas/<region>/):
  1 matricula   Filtra la base SIES y agrega matrícula por sede (+ reasignación carrera->campus por reglas).
  2 candidatas  Propone un punto por sede desde la capa IDE (campus/institución). REQUIERE REVISIÓN MANUAL EN QGIS.
  3 aplicar     Aplica correcciones_manuales.csv (posición/dirección validadas) y exclusiones.csv.
  4 comunas     Asigna comuna por punto en polígono (SUBDERE).
  5 controles   Reconciliación y controles de calidad (informe CSV).
  6 exportar    Capa final: id, inst, sede, tipo, comuna, matricula, direccion.
Uso:  python sedes_ies.py config/RM.json [etapa ...]     (sin etapas = todas)
"""
import json, re, sys, unicodedata
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

BASE = Path(__file__).resolve().parent


def norm(s):
    s = unicodedata.normalize('NFD', str(s))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn' or c == '̃')  # conserva la tilde de la Ñ
    return unicodedata.normalize('NFC', s).upper().strip()


def cargar(cfg_path):
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    cfg['_dir'] = BASE / cfg['salidas']
    cfg['_dir'].mkdir(parents=True, exist_ok=True)
    return cfg


def p(cfg, clave):
    return BASE / cfg['archivos'][clave]


def sede_key(cod_inst, cod_sede, campus=''):
    return f"{int(cod_inst)}-{int(cod_sede)}" + (f"-{campus}" if campus else '')


# ───────────────────────── 1. matrícula por sede ─────────────────────────
def etapa_matricula(cfg):
    cols = ['cod_inst', 'nomb_inst', 'cod_sede', 'nomb_sede', 'comuna_sede', 'tipo_inst_1',
            'nomb_carrera', 'nivel_global', 'modalidad', 'region_sede']
    m = pd.read_csv(p(cfg, 'matricula'), usecols=cols, encoding='utf-8-sig', low_memory=False)
    n0 = len(m)
    m = m[(m.modalidad == 'Presencial') & (m.region_sede == cfg['nombre_region_sies'])]
    m = m[~m.cod_inst.isin(cfg['excluir_cod_inst'])]
    for t in cfg['excluir_nombre_contiene']:
        m = m[~m.nomb_inst.str.contains(t, na=False)]
    m = m.copy()
    m['campus'] = ''
    reglas = pd.read_csv(BASE / cfg['reglas'] / 'carrera_campus.csv', dtype=str).fillna('')
    for _, r in reglas.iterrows():          # reglas en orden: la última que calza prevalece
        sel = (m.cod_inst == int(r.cod_inst)) & m.nomb_carrera.str.contains(r.patron_carrera, regex=True, na=False)
        m.loc[sel, 'campus'] = r.campus
    m['sede_key'] = [sede_key(a, b, c) for a, b, c in zip(m.cod_inst, m.cod_sede, m.campus)]
    g = (m.groupby(['sede_key', 'cod_inst', 'nomb_inst', 'tipo_inst_1', 'cod_sede', 'nomb_sede', 'comuna_sede', 'campus'])
           .size().rename('matricula').reset_index())
    g.to_csv(cfg['_dir'] / '1_matricula_por_sede.csv', index=False, encoding='utf-8-sig')
    # instituciones con UNA sola sede SIES pero varios puntos IDE: riesgo de campus mezclados -> necesitan reglas
    ide = gpd.read_file(p(cfg, 'ide'))
    ide = ide[ide.COD_REGION == cfg['cod_region_ide']]
    puntos = ide.groupby('COD_INST').apply(lambda d: d[['LATITUD', 'LONGITUD']].round(3).drop_duplicates().shape[0])
    sedes = g.groupby('cod_inst').size()
    riesgo = []
    for ci, ns in sedes.items():
        npt = int(puntos.get(ci, 0))
        if ns == 1 and npt > 1:
            riesgo.append((ci, g[g.cod_inst == ci].nomb_inst.iloc[0], int(g[g.cod_inst == ci].matricula.sum()), npt,
                           (g[g.cod_inst == ci].campus != '').any()))
    pd.DataFrame(riesgo, columns=['cod_inst', 'nomb_inst', 'matricula', 'puntos_ide', 'tiene_reglas']) \
      .sort_values('matricula', ascending=False).to_csv(cfg['_dir'] / '1_instituciones_con_riesgo_multicampus.csv', index=False, encoding='utf-8-sig')
    print(f"[1] base {n0:,} -> {len(m):,} matriculados; {len(g)} sedes; {len(riesgo)} instituciones con riesgo multicampus")


# ───────────────────────── 2. candidatas desde IDE ─────────────────────────
def etapa_candidatas(cfg):
    g = pd.read_csv(cfg['_dir'] / '1_matricula_por_sede.csv')
    ide = gpd.read_file(p(cfg, 'ide'))
    ide = ide[ide.COD_REGION == cfg['cod_region_ide']].copy()
    ide = ide.set_crs(cfg['crs_ide'], allow_override=True).to_crs(4326)
    ide['com'] = ide.COMUNA.map(norm)
    ide['dir'] = (ide.DIRECCION.fillna('').str.title().str.strip() + ' ' + ide.NUMERO_DI.fillna(0).astype(int).astype(str).replace('0', '')).str.strip()
    filas = []
    for _, s in g.iterrows():
        pts = ide[ide.COD_INST == s.cod_inst]
        metodo = 'sin_punto_ide'
        if len(pts):
            pc = pts[pts.com == norm(s.comuna_sede)]
            if len(pc):
                pts, metodo = pc, 'ide_misma_comuna'
            else:
                metodo = 'ide_otra_comuna'
        if len(pts):
            x, y = pts.geometry.x.mean(), pts.geometry.y.mean()
            d = pts.dir.iloc[0] if len(pts) == 1 else f'{len(pts)} puntos IDE (centroide)'
            if len(pts) == 1: metodo += '_1pt'
            else: metodo += '_centroide'
        else:
            x = y = np.nan; d = ''
        filas.append({**s.to_dict(), 'lon': x, 'lat': y, 'direccion': d, 'metodo': metodo, 'n_puntos_ide': len(pts)})
    c = pd.DataFrame(filas)
    gpd.GeoDataFrame(c, geometry=gpd.points_from_xy(c.lon, c.lat), crs=4326) \
       .to_file(cfg['_dir'] / '2_sedes_candidatas.gpkg', driver='GPKG', layer='candidatas')
    c.to_csv(cfg['_dir'] / '2_sedes_candidatas.csv', index=False, encoding='utf-8-sig')
    print(f"[2] {len(c)} sedes; métodos: {c.metodo.value_counts().to_dict()}")
    print("    >> REVISIÓN MANUAL: abrir 2_sedes_candidatas.gpkg en QGIS (base OSM), corregir posiciones y volcar a reglas/<region>/correcciones_manuales.csv")


# ───────────────────────── 3. aplicar correcciones y exclusiones ─────────────────────────
def etapa_aplicar(cfg):
    c = pd.read_csv(cfg['_dir'] / '2_sedes_candidatas.csv')
    cor = pd.read_csv(BASE / cfg['reglas'] / 'correcciones_manuales.csv')
    exc = pd.read_csv(BASE / cfg['reglas'] / 'exclusiones.csv')
    c['verificada'] = False
    c['fuente'] = c.metodo
    sin_sede = []
    for _, r in cor.iterrows():
        i = c.index[c.sede_key == r.sede_key]
        if len(i) != 1:      # p. ej. campus de una sede SIES agrupada, mientras falten sus reglas en carrera_campus.csv
            sin_sede.append(r.sede_key)
            continue
        for col in ('lon', 'lat', 'direccion'):
            if pd.notna(r[col]): c.loc[i, col] = r[col]
        c.loc[i, 'fuente'] = r.fuente
        c.loc[i, 'verificada'] = True
    if sin_sede:
        pd.DataFrame({'sede_key': sin_sede}).to_csv(cfg['_dir'] / '3_correcciones_sin_sede.csv', index=False)
        print(f"[3] AVISO: {len(sin_sede)} correcciones no se aplicaron porque su sede_key no existe (¿faltan reglas de carrera_campus.csv?). Ver 3_correcciones_sin_sede.csv")
    quitar = c.sede_key.isin(exc.sede_key)
    assert set(exc.sede_key) <= set(c.sede_key), 'exclusion con sede_key inexistente'
    # propuesta de exclusión (criterio): ubicación no verificada Y matrícula < umbral. Solo se propone; decide la persona.
    prop = c[(~c.verificada) & (c.matricula < cfg['umbral_matricula_exclusion']) & (~quitar)]
    prop.to_csv(cfg['_dir'] / '3_exclusiones_propuestas.csv', index=False, encoding='utf-8-sig')
    c = c[~quitar].copy()
    c.to_csv(cfg['_dir'] / '3_sedes_corregidas.csv', index=False, encoding='utf-8-sig')
    print(f"[3] {len(c)} sedes tras exclusiones ({int(quitar.sum())}); verificadas {int(c.verificada.sum())}; propuestas de exclusión pendientes: {len(prop)}")


# ───────────────────────── 4. comuna por punto en polígono ─────────────────────────
def etapa_comunas(cfg):
    c = pd.read_csv(cfg['_dir'] / '3_sedes_corregidas.csv')
    com = gpd.read_file(p(cfg, 'comunas'))
    com = com[com.CUT_REG.astype(str).str.lstrip('0') == cfg['cut_region_comunas'].lstrip('0')].to_crs(4326)[['COMUNA', 'geometry']]
    pts = gpd.GeoDataFrame(c, geometry=gpd.points_from_xy(c.lon, c.lat), crs=4326)
    j = gpd.sjoin(pts, com, how='left', predicate='within').drop(columns='index_right')
    assert len(j) == len(c), 'un punto cae en más de un polígono'
    j['comuna'] = j.COMUNA.map(lambda s: norm(s) if isinstance(s, str) else None)
    utm = j.to_crs(32719 if j.geometry.x.mean() > -72 else 32718)
    bordes = com.to_crs(utm.crs).boundary.union_all()
    j['dist_borde_m'] = utm.geometry.distance(bordes).round(0)
    j.drop(columns=['geometry', 'COMUNA']).to_csv(cfg['_dir'] / '4_sedes_con_comuna.csv', index=False, encoding='utf-8-sig')
    print(f"[4] comunas asignadas; sin comuna: {int(j.comuna.isna().sum())}; a <{cfg['umbral_borde_comunal_m']} m del borde: {int((j.dist_borde_m < cfg['umbral_borde_comunal_m']).sum())}")


# ───────────────────────── 5. controles ─────────────────────────
def etapa_controles(cfg):
    c = pd.read_csv(cfg['_dir'] / '4_sedes_con_comuna.csv')
    base = pd.read_csv(cfg['_dir'] / '1_matricula_por_sede.csv')
    exc = pd.read_csv(BASE / cfg['reglas'] / 'exclusiones.csv')
    out = []
    def add(control, n, detalle=''): out.append({'control': control, 'n_casos': n, 'detalle': detalle})
    # 1 reconciliación por institución: base - capa = matrícula de exclusiones declaradas
    a = base.groupby('cod_inst').matricula.sum()
    b = c.groupby('cod_inst').matricula.sum().reindex(a.index).fillna(0)
    excl = base[base.sede_key.isin(exc.sede_key)].groupby('cod_inst').matricula.sum().reindex(a.index).fillna(0)
    dif = (a - b - excl)
    add('reconciliacion_matricula_por_institucion', int((dif != 0).sum()), f'total base {int(a.sum()):,}; capa {int(c.matricula.sum()):,}; excluido {int(excl.sum()):,}')
    # 2 sin coordenadas / sin comuna / duplicados
    add('sin_coordenadas', int(c.lon.isna().sum()), ', '.join(c[c.lon.isna()].sede_key.astype(str)))
    add('sin_comuna', int(c.comuna.isna().sum()), ', '.join(c[c.comuna.isna()].sede_key.astype(str)))
    add('sede_key_duplicada', int(c.sede_key.duplicated().sum()))
    # 3 mismo inst + misma dirección en sedes distintas (error probable)
    d = c[c.direccion.fillna('').ne('') & c.duplicated(['cod_inst', 'direccion'], keep=False)]
    add('misma_institucion_misma_direccion', len(d), ', '.join(d.sede_key.astype(str)))
    # 4 puntos <100 m de otra institución distinta (esperable en recintos compartidos: revisar, no corregir)
    g = gpd.GeoDataFrame(c.dropna(subset=['lon']), geometry=gpd.points_from_xy(c.dropna(subset=['lon']).lon, c.dropna(subset=['lon']).lat), crs=4326).to_crs(32719)
    j = gpd.sjoin_nearest(g, g[['sede_key', 'cod_inst', 'geometry']], how='inner', max_distance=cfg['umbral_cercania_m'], distance_col='d', exclusive=True) if False else None
    cerca = []
    xy = np.c_[g.geometry.x, g.geometry.y]
    for i in range(len(g)):
        dd = np.hypot(*(xy - xy[i]).T)
        for k in np.where((dd < cfg['umbral_cercania_m']) & (g.cod_inst.values != g.cod_inst.values[i]))[0]:
            if k > i: cerca.append((g.sede_key.iloc[i], g.sede_key.iloc[k], round(float(dd[k]))))
    pd.DataFrame(cerca, columns=['sede_a', 'sede_b', 'dist_m']).to_csv(cfg['_dir'] / '5_pares_cercanos_otra_institucion.csv', index=False)
    add('pares_a_menos_de_100m_otra_institucion', len(cerca), 'ver 5_pares_cercanos_otra_institucion.csv (recintos compartidos son esperables)')
    # 5 comuna SIES vs comuna por polígono
    dist = c[c.comuna.notna() & (c.comuna_sede.map(norm) != c.comuna)]
    add('comuna_SIES_distinta_de_poligono', len(dist), 'esperable si la sede SIES no coincide con la ubicación real; revisar')
    add('puntos_cerca_borde_comunal', int((c.dist_borde_m < cfg['umbral_borde_comunal_m']).sum()))
    add('sedes_sin_verificar_manualmente', int((~c.verificada).sum()), 'ubicación solo por IDE')
    add('sedes_sin_verificar_y_matricula_menor_umbral', int(((~c.verificada) & (c.matricula < cfg['umbral_matricula_exclusion'])).sum()), 'candidatas a exclusión (ver 3_exclusiones_propuestas.csv)')
    r = pd.DataFrame(out)
    r.to_csv(cfg['_dir'] / '5_controles.csv', index=False, encoding='utf-8-sig')
    print(r.to_string(index=False))


# ───────────────────────── 6. exportar ─────────────────────────
def etapa_exportar(cfg):
    c = pd.read_csv(cfg['_dir'] / '4_sedes_con_comuna.csv').reset_index(drop=True)
    c['id'] = [f'EDU-{i}' for i in range(len(c))]
    o = c.rename(columns={'nomb_inst': 'inst', 'nomb_sede': 'sede', 'tipo_inst_1': 'tipo'})
    o.loc[o.campus.fillna('') != '', 'sede'] = o.campus
    o = o[['id', 'inst', 'sede', 'tipo', 'comuna', 'matricula', 'direccion', 'lon', 'lat']]
    g = gpd.GeoDataFrame(o.drop(columns=['lon', 'lat']), geometry=gpd.points_from_xy(o.lon, o.lat), crs=4326)
    g.to_file(cfg['_dir'] / f"sedes_educacion_superior_{cfg['region']}.geojson", driver='GeoJSON')
    print(f"[6] {len(g)} sedes, matrícula {int(g.matricula.sum()):,}")


ETAPAS = {'matricula': etapa_matricula, 'candidatas': etapa_candidatas, 'aplicar': etapa_aplicar,
          'comunas': etapa_comunas, 'controles': etapa_controles, 'exportar': etapa_exportar}

if __name__ == '__main__':
    cfg = cargar(sys.argv[1])
    for e in (sys.argv[2:] or list(ETAPAS)):
        ETAPAS[e](cfg)
