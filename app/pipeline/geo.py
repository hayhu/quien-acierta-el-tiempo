"""Extrae de world-atlas (Natural Earth 1:50m, TopoJSON) los contornos de España y vecinos, recortados a la zona,
y los guarda como polígonos [lon,lat] redondeados en web/data/geo.json.  Uso: python geo.py <countries-50m.json> <salida>"""
import json, sys
t = json.load(open(sys.argv[1], encoding="utf-8"))
sc, tr = t["transform"]["scale"], t["transform"]["translate"]
arcs = []
for a in t["arcs"]:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)
def arc(i): return arcs[i] if i >= 0 else arcs[~i][::-1]
def ring(r):
    out = []
    for i in r:
        p = arc(i); out += p if not out else p[1:]
    return out
BOX = (-19, 27, 5.5, 44.5)
def inbox(rg): return any(BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3] for x, y in rg)
keep = {"Spain": "es", "Portugal": "pt", "France": "fr", "Morocco": "ma", "Andorra": "ad", "Algeria": "dz", "W. Sahara": "eh", "Gibraltar": "gi"}
out = []
for g in t["objects"]["countries"]["geometries"]:
    n = g.get("properties", {}).get("name")
    if n not in keep: continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    for poly in polys:
        rg = ring(poly[0])
        if inbox(rg):
            out.append({"c": keep[n], "p": [[round(x, 3), round(y, 3)] for x, y in rg]})
json.dump(out, open(sys.argv[2], "w"), separators=(",", ":"))
print(len(out), "polígonos", sum(len(o["p"]) for o in out), "puntos")
