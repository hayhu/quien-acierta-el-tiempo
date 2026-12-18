"""Descarga previsiones pasadas (Open-Meteo Previous Runs API) y la "realidad" (ERA5) y las guarda como valores diarios.

Uso:
  python fetch.py backfill        # histórico desde config.START (reanudable: salta puntos ya completos)
  python fetch.py update          # últimos 21 días + guarda la previsión de hoy a 10 días (para ejecutar a diario)

Cada punto se guarda en data/store/<id>.json:
  {"obs": {"AAAA-MM-DD": [tmax, tmin, lluvia]}, "fc": {"<modelo>": {"<plazo>": {"AAAA-MM-DD": [tmax, tmin, lluvia]}}}}
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.error
from collections import defaultdict
from config import POINTS, MODELS, LEADS, START, STORE, RUNS

PAUSE = 40  # segundos entre puntos en el histórico: el plan gratuito permite ~5.000 "llamadas ponderadas" por hora


def get(url, tries=6):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(url, timeout=300))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:200]
            if e.code == 429:
                if "Daily" in body:
                    raise SystemExit("Límite diario de Open-Meteo alcanzado; vuelve a ejecutar mañana (se reanuda solo).")
                wait = 70 if "Minutely" in body else 600
                print(f"  límite ({body.strip()}), espero {wait}s", flush=True)
                time.sleep(wait)
            else:
                print("  error", e.code, body, flush=True); time.sleep(20)
        except Exception as e:
            print("  reintento:", e, flush=True); time.sleep(20)
    raise SystemExit("No se pudo descargar: " + url[:120])


def to_daily(times, temps, precs):
    """Agrupa valores horarios (hora local) en [tmax, tmin, lluvia] por día; exige el día casi completo."""
    d = defaultdict(lambda: ([], []))
    for t, a, b in zip(times, temps, precs):
        if a is not None and b is not None:
            d[t[:10]][0].append(a); d[t[:10]][1].append(b)
    return {k: [round(max(a), 1), round(min(a), 1), round(sum(b), 1)] for k, (a, b) in d.items() if len(a) >= 23}


def load(pid):
    p = os.path.join(STORE, pid + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"obs": {}, "fc": {}}


def save(pid, s):
    os.makedirs(STORE, exist_ok=True)
    tmp = os.path.join(STORE, pid + ".tmp")
    json.dump(s, open(tmp, "w", encoding="utf-8"), separators=(",", ":"))
    os.replace(tmp, os.path.join(STORE, pid + ".json"))


def fetch_point(pt, start, end, s):
    pid, name, lat, lon, zone, tz = pt
    hv = ",".join(f"{v}_previous_day{d}" for v in ("temperature_2m", "precipitation") for d in LEADS)
    models = ",".join(m["id"] for m in MODELS)
    tzq = urllib.request.quote(tz, safe="")
    f = get(f"https://previous-runs-api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly={hv}"
            f"&start_date={start}&end_date={end}&models={models}&timezone={tzq}")["hourly"]
    for m in MODELS:
        for L in LEADS:
            kt, kp = f"temperature_2m_previous_day{L}_{m['id']}", f"precipitation_previous_day{L}_{m['id']}"
            if kt in f:
                s["fc"].setdefault(m["id"], {}).setdefault(str(L), {}).update(to_daily(f["time"], f[kt], f[kp]))
    o = get(f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&hourly=temperature_2m,precipitation"
            f"&start_date={start}&end_date={end}&models=era5&timezone={tzq}")["hourly"]
    s["obs"].update(to_daily(o["time"], o["temperature_2m"], o["precipitation"]))
    s["updated"] = end


def snapshot_today():
    """Guarda la previsión actual a 10 días de cada modelo y punto (servirá para verificar 8-10 días más adelante)."""
    today = dt.date.today().isoformat()
    lats = ",".join(str(p[2]) for p in POINTS); lons = ",".join(str(p[3]) for p in POINTS)
    models = ",".join(m["id"] for m in MODELS)
    r = get(f"https://api.open-meteo.com/v1/forecast?latitude={lats}&longitude={lons}"
            f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&models={models}&forecast_days=10&timezone=Europe%2FMadrid")
    r = r if isinstance(r, list) else [r]
    out = {"date": today, "points": {}}
    for p, loc in zip(POINTS, r):
        d = loc["daily"]
        out["points"][p[0]] = {"time": d["time"], **{m["id"]: [d.get(f"{v}_{m['id']}") for v in
                               ("temperature_2m_max", "temperature_2m_min", "precipitation_sum")] for m in MODELS}}
    os.makedirs(RUNS, exist_ok=True)
    json.dump(out, open(os.path.join(RUNS, today + ".json"), "w", encoding="utf-8"), separators=(",", ":"))
    print("previsión de hoy guardada", today, flush=True)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "update"
    today = dt.date.today()
    if mode == "backfill":
        end = (today - dt.timedelta(days=6)).isoformat()   # ERA5 llega con ~5 días de retraso
        for i, pt in enumerate(POINTS):
            s = load(pt[0])
            if s.get("backfill_done"):
                print("ya está", pt[1], flush=True); continue
            print(f"[{i+1}/{len(POINTS)}] {pt[1]} {START} → {end}", flush=True)
            fetch_point(pt, START, end, s); s["backfill_done"] = True; save(pt[0], s)
            print("   ok", len(s["obs"]), "días", flush=True)
            if i < len(POINTS) - 1: time.sleep(PAUSE)
    else:
        start = (today - dt.timedelta(days=21)).isoformat(); end = (today - dt.timedelta(days=1)).isoformat()
        for pt in POINTS:
            s = load(pt[0]); fetch_point(pt, start, end, s); save(pt[0], s)
            print("actualizado", pt[1], flush=True); time.sleep(3)
        snapshot_today()


if __name__ == "__main__":
    main()
