#!/usr/bin/env python3
"""Salidas compactas para la actualización ligera (ahorra tokens).

Uso (desde la carpeta del repositorio, con STATICRYPT_PASSWORD en el entorno):
  python3 -I ligero.py preparar <dir>   descifra datos.enc en <dir> (sustituye a descargar los datasets)
  python3 -I ligero.py check <dir>      filas atrasadas: solo las CLAVE, las demás se cuentan
  python3 -I ligero.py nota <dir>       líneas del correo + 6 cambios principales de 24 h
  python3 -I ligero.py alerts <dir> [--marcar]   solo los textos de las alertas nuevas
  python3 -I ligero.py signals <dir>    solo los avisos automáticos
  python3 -I ligero.py cambiados <dir>  datasets que han cambiado respecto a datos.enc (para subir al dashboard)
"""
import json, os, subprocess, sys, tarfile, io, hashlib, pathlib

HERE = pathlib.Path(__file__).resolve().parent
# Indicadores que se buscan a mano si están atrasados; el resto solo se actualiza si lo trae mercado/auto.json.
CLAVE = {
    "estr", "euribor_1w", "euribor_1m", "euribor_3m", "euribor_6m", "euribor_12m",
    "sofr", "term_sofr_1m", "term_sofr_3m", "sonia",
    "y10_de", "y10_es", "y10_fr", "y10_pt", "y10_nl", "y10_it", "y10_us",
    "spread_es_de_10y", "spread_fr_de_10y", "spread_pt_de_10y", "spread_nl_de_10y", "spread_it_de_10y",
    "eurusd", "gbpeur", "brent", "ttf",
}
DATASETS = ["ultimo", "historico", "eventos", "probabilidades", "noticias", "noticias_meta", "notas_bc",
            "noticias_regionales", "resumen", "agenda", "watchlist", "analisis", "preferencias", "seguimiento",
            "empresas", "competencia", "ideas_hist", "nota", "eventos_caja", "mmf", "riesgos", "regulacion"]


def run(mode, d, *extra):
    out = subprocess.run([sys.executable, "-I", str(HERE / "build_site.py"), mode, d, *extra],
                         capture_output=True, text=True, cwd=HERE)
    try:
        return json.loads(out.stdout)
    except Exception:
        print(out.stdout[-2000:], out.stderr[-2000:])
        sys.exit(1)


def enc_files():
    raw = subprocess.run(["openssl", "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-iter", "200000",
                          "-pass", "env:STATICRYPT_PASSWORD", "-in", str(HERE / "datos.enc")],
                         capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as t:
        return {pathlib.Path(m.name).name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}


def main():
    mode, d = sys.argv[1], sys.argv[2]
    if mode == "preparar":
        os.makedirs(d, exist_ok=True)
        files = enc_files()
        for n, b in files.items():
            (pathlib.Path(d) / n).write_bytes(b)
        falta = [x for x in DATASETS if f"{x}.json" not in files]
        print(f"{len(files)} archivos en {d}" + (f"; faltan: {', '.join(falta)}" if falta else ""))
    elif mode == "check":
        r = run("--check", d)
        st = r.get("stale", [])
        clave = [s for s in st if s["id"] in CLAVE]
        print(f"{r['now_madrid']} · al día {r['up_to_date']}/{r['daily_rows']} · atrasadas clave {len(clave)} · secundarias {len(st) - len(clave)} (solo automáticas)")
        for s in clave:
            print(f"  {s['id']}: {s['date']} → esperado {s['expected']} · {s.get('source_url', '')}")
    elif mode == "nota":
        r = run("--nota", d)
        print("\n".join(r.get("lineas_correo", [])))
        print("CAMBIOS 24H:")
        for c in r.get("cambios_24h", [])[:6]:
            print(f"  {c['indicador']}: {c['de'][1]} ({c['de'][0]}) → {c['a'][1]} ({c['a'][0]}) {c['cambio']}")
    elif mode == "alerts":
        r = run("--alerts", d, *sys.argv[3:])
        nuevas = r.get("nuevas", [])
        print(f"nuevas {len(nuevas)} · ya avisadas {len(r.get('ya_avisadas', []))}")
        for a in sorted(nuevas, key=lambda a: a.get("nivel") != "alta"):
            print(f"  [{a.get('nivel')}] {a.get('texto')}")
    elif mode == "signals":
        r = run("--signals", d)
        for f in r.get("flags", []):
            print(f"  [{f.get('level')}] {f.get('text')}")
    elif mode == "cambiados":
        old = enc_files()
        ch = [x for x in DATASETS
              if (pathlib.Path(d) / f"{x}.json").exists()
              and hashlib.sha256((pathlib.Path(d) / f"{x}.json").read_bytes()).hexdigest()
              != hashlib.sha256(old.get(f"{x}.json", b"")).hexdigest()]
        print(" ".join(ch) if ch else "(ninguno)")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
