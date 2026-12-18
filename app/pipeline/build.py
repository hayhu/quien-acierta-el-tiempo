"""Calcula las puntuaciones de cada modelo y prepara los ficheros que lee la web (web/data).

  summary.json      puntos, modelos, periodo, puntuaciones por plazo/variable/ámbito, meses y episodios
  series/<id>.json  serie diaria de cada punto (para la máquina del tiempo)
  today.json        última previsión guardada a 10 días
"""
import json, os, glob, datetime as dt
from collections import defaultdict
from config import POINTS, MODELS, LEADS, STORE, RUNS, WEB_DATA

MIDS = [m["id"] for m in MODELS]
PERSIST = "persistencia"
RAIN = 1.0  # mm: umbral de "día de lluvia"


def r1(x): return None if x is None else round(x, 2)


def score(rows, var):
    """rows: lista de (prev, obs). Temperatura: error medio, sesgo, % con error ≤2 °C. Lluvia: acierto sí/no, detección, falsas alarmas."""
    n = len(rows)
    if not n: return None
    if var == "rain":
        hit = sum((f >= RAIN) == (o >= RAIN) for f, o in rows) / n
        wet = [(f, o) for f, o in rows if o >= RAIN]; warn = [(f, o) for f, o in rows if f >= RAIN]
        return dict(n=n, acc=r1(100 * hit),
                    pod=r1(100 * sum(f >= RAIN for f, _ in wet) / len(wet)) if wet else None,
                    far=r1(100 * sum(o < RAIN for _, o in warn) / len(warn)) if warn else None)
    e = [f - o for f, o in rows]
    return dict(n=n, mae=r1(sum(abs(x) for x in e) / n), bias=r1(sum(e) / n), w2=r1(100 * sum(abs(x) <= 2 for x in e) / n))


VI = {"tmax": 0, "tmin": 1, "rain": 2}


def main():
    stores = {}
    for p in POINTS:
        f = os.path.join(STORE, p[0] + ".json")
        if os.path.exists(f): stores[p[0]] = json.load(open(f, encoding="utf-8"))
    pts = [p for p in POINTS if p[0] in stores]
    # filas por (punto, plazo): fechas comunes a todos los modelos disponibles en ese plazo
    rows = {}  # (pid, L) -> list of (date, {model: [tx,tn,pr]}, obs, persist)
    all_dates = set()
    for p in pts:
        s = stores[p[0]]; obs = s["obs"]
        for L in LEADS:
            ms = [m for m in MIDS if str(L) in s["fc"].get(m, {}) and s["fc"][m][str(L)]]
            common = set(obs)
            for m in ms: common &= set(s["fc"][m][str(L)])
            out = []
            for d in sorted(common):
                prev = (dt.date.fromisoformat(d) - dt.timedelta(days=L)).isoformat()
                if prev not in obs: continue
                out.append((d, {m: s["fc"][m][str(L)][d] for m in ms}, obs[d], obs[prev]))
                all_dates.add(d)
            rows[(p[0], L)] = out
    zones = sorted({p[4] for p in pts}, key=[p[4] for p in POINTS].index)
    scopes = {"all": [p[0] for p in pts], **{z: [p[0] for p in pts if p[4] == z] for z in zones}, **{p[0]: [p[0]] for p in pts}}
    scores = {}
    for sc, ids in scopes.items():
        for L in LEADS:
            for var, vi in VI.items():
                acc = defaultdict(list)
                for pid in ids:
                    for d, fc, o, ps in rows[(pid, L)]:
                        for m, v in fc.items(): acc[m].append((v[vi], o[vi]))
                        acc[PERSIST].append((ps[vi], o[vi]))
                scores.setdefault(sc, {}).setdefault(str(L), {})[var] = {m: score(r, var) for m, r in acc.items() if r}
    # mes a mes (todas las ciudades y por punto): error de la máxima y acierto de lluvia
    monthly = {}
    for sc in ["all"] + [p[0] for p in pts]:
        for L in LEADS:
            acc = defaultdict(lambda: defaultdict(list))
            for pid in scopes[sc]:
                for d, fc, o, ps in rows[(pid, L)]:
                    for m, v in list(fc.items()) + [(PERSIST, ps)]:
                        acc[m][d[:7]].append((v, o))
            monthly.setdefault(sc, {})[str(L)] = {m: {k: [score([(a[0], b[0]) for a, b in r], "tmax")["mae"],
                                                         score([(a[2], b[2]) for a, b in r], "rain")["acc"]]
                                                     for k, r in sorted(mm.items())} for m, mm in acc.items()}
    # episodios
    events = []
    used = set()  # (tipo, punto): un episodio de cada tipo por ciudad, para que haya variedad
    def fc_at(pid, d):
        s = stores[pid]; return {m: {str(L): s["fc"].get(m, {}).get(str(L), {}).get(d) for L in LEADS} for m in MIDS}
    rainy = sorted(((o[2], pid, d) for pid in stores for d, o in stores[pid]["obs"].items()), reverse=True)
    seen = set()
    for v, pid, d in rainy:
        if d in seen or ("lluvia", pid) in used: continue
        seen.add(d); used.add(("lluvia", pid)); events.append(dict(kind="lluvia", pid=pid, date=d, obs=stores[pid]["obs"][d], fc=fc_at(pid, d)))
        if sum(e["kind"] == "lluvia" for e in events) == 5: break
    hot = sorted(((o[0], pid, d) for pid in stores for d, o in stores[pid]["obs"].items()), reverse=True)
    for v, pid, d in hot:
        if d in seen or ("calor", pid) in used: continue
        seen.add(d); used.add(("calor", pid)); events.append(dict(kind="calor", pid=pid, date=d, obs=stores[pid]["obs"][d], fc=fc_at(pid, d)))
        if sum(e["kind"] == "calor" for e in events) == 3: break
    cold = sorted(((o[1], pid, d) for pid in stores for d, o in stores[pid]["obs"].items()))
    for v, pid, d in cold:
        if d in seen or ("frío", pid) in used: continue
        seen.add(d); used.add(("frío", pid)); events.append(dict(kind="frío", pid=pid, date=d, obs=stores[pid]["obs"][d], fc=fc_at(pid, d)))
        if sum(e["kind"] == "frío" for e in events) == 2: break
    # sorpresas: días en que todos los modelos fallaron más la máxima a 3 días
    sur = []
    for pid in stores:
        for d, fc, o, ps in rows[(pid, 3)]:
            sur.append((min(abs(v[0] - o[0]) for v in fc.values()), pid, d))
    for v, pid, d in sorted(sur, reverse=True):
        if d in seen or ("sorpresa", pid) in used: continue
        seen.add(d); used.add(("sorpresa", pid)); events.append(dict(kind="sorpresa", pid=pid, date=d, obs=stores[pid]["obs"][d], fc=fc_at(pid, d)))
        if sum(e["kind"] == "sorpresa" for e in events) == 3: break
    period = [min(all_dates), max(all_dates)] if all_dates else [None, None]
    os.makedirs(os.path.join(WEB_DATA, "series"), exist_ok=True)
    summary = dict(
        generated=dt.date.today().isoformat(), period=period, leads=LEADS,
        models=MODELS, points=[dict(id=p[0], name=p[1], lat=p[2], lon=p[3], zone=p[4]) for p in pts],
        zones=zones, scores=scores, monthly=monthly, events=events)
    json.dump(summary, open(os.path.join(WEB_DATA, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    # series por punto
    for p in pts:
        s = stores[p[0]]
        days = sorted(set(s["obs"]) | {d for m in s["fc"].values() for L in m.values() for d in L})
        days = [d for d in days if d >= (period[0] or d)]
        ser = dict(days=days, obs=[s["obs"].get(d) for d in days],
                   fc={m: {L: [s["fc"][m][L].get(d) for d in days] for L in s["fc"][m]} for m in s["fc"]})
        json.dump(ser, open(os.path.join(WEB_DATA, "series", p[0] + ".json"), "w"), separators=(",", ":"))
    # previsión de hoy
    runs = sorted(glob.glob(os.path.join(RUNS, "*.json")))
    if runs:
        r = json.load(open(runs[-1], encoding="utf-8"))
        json.dump(r, open(os.path.join(WEB_DATA, "today.json"), "w"), separators=(",", ":"))
    print("ok", len(pts), "puntos", period)


if __name__ == "__main__":
    main()
