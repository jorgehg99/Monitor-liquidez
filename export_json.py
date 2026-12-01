#!/usr/bin/env python3
"""Exportación completa del monitor en un solo JSON (se incrusta, cifrado con la web, en el botón «Descargar JSON»).
Uso: python3 -I export_json.py <carpeta_datos>  → escribe el JSON por la salida estándar."""
import json, sys, os, datetime
from zoneinfo import ZoneInfo
DATA = sys.argv[1]
DESC = {
 "ultimo": "Último dato de cada indicador: valor, fecha, dato anterior, fuente, URL y lectura para la mesa de liquidez.",
 "historico": "Histórico mensual por indicador desde 2023-10 (cierre o media mensual según 'basis' en ultimo).",
 "historico_diario": "Serie diaria de cada indicador registrada por el monitor (id -> [[fecha, valor], ...]).",
 "cambios": "Registro de cambios de datos (de -> a) con fecha y autor.",
 "eventos": "Decisiones de bancos centrales.",
 "probabilidades": "Probabilidades de mercado de las próximas reuniones del BCE, la Fed y el BoE.",
 "nota": "Nota diaria Daily Cash & Liquidity Intelligence.",
 "resumen": "Hoy en 30 segundos.",
 "analisis": "Patrones e ideas para la mesa.",
 "ideas_hist": "Historial de ideas y su resultado.",
 "seguimiento": "Seguimiento especial de episodios de tensión.",
 "riesgos": "Radar de riesgos de liquidez.",
 "noticias": "Top 10 noticias.",
 "noticias_regionales": "Noticias por país (España, Portugal, Francia, Países Bajos).",
 "notas_bc": "Notas de bancos centrales y Tesoros.",
 "eventos_caja": "Eventos de liquidez corporativa.",
 "empresas": "Radar de empresas del IBEX 35, PSI, CAC 40 y AEX.",
 "competencia": "Banco contra banco: depósitos, betas, LCR/NSFR.",
 "mmf": "Fondos monetarios frente a depósitos.",
 "regulacion": "Novedades regulatorias.",
 "agenda": "Agenda de los próximos 14 días.",
 "watchlist": "Watchlist del usuario.",
 "preferencias": "Preferencias aprendidas del feedback.",
 "noticias_meta": "Hora de la última selección de noticias.",
}
ds = {}
for name in DESC:
    p = os.path.join(DATA, name + ".json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            ds[name] = json.load(f)
out = {
 "titulo": "Monitor de liquidez y mercados · exportación completa",
 "generado": datetime.datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d %H:%M (hora de Madrid)"),
 "notas": "Todas las cifras proceden de fuentes publicadas citadas en cada registro (source/url). Números con punto decimal. 'mm' = miles de millones.",
 "descripcion_datasets": {k: v for k, v in DESC.items() if k in ds},
 "datasets": ds,
}
sys.stdout.write(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
