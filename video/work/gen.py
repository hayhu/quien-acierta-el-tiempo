"""Genera las composiciones del vídeo a partir de plantillas (work/scenes/*.html) y de los datos reales de la app.

Rellena @@FONTS@@, los mapas SVG (@@MAP_*@@), los subtítulos y el index.html raíz con voz, música y efectos.
Uso:  python work/gen.py   (desde video/)
"""
import json, math, re
from pathlib import Path
from matplotlib.path import Path as MPath

V = Path(__file__).resolve().parents[1]
APP = V.parent / "app" / "web" / "data"
GEO = json.load(open(APP / "geo.json", encoding="utf-8"))
SUM = json.load(open(APP / "summary.json", encoding="utf-8"))
T = json.load(open(V / "work" / "timing.json", encoding="utf-8"))

COL = {"ecmwf_aifs025_single": "#e0301e", "ecmwf_ifs025": "#1565c0", "gfs_global": "#c98200",
       "icon_global": "#0f8a7b", "ukmo_global_deterministic_10km": "#7046c4", "gem_global": "#5f6b7b"}

FONTS = "\n".join(
    f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;src:url('assets/fonts/{fam.replace(' ', '')}-{w}.woff2') format('woff2')}}"
    for fam, ws in (("Barlow Condensed", (600, 700, 800)), ("Barlow", (500, 600, 700))) for w in ws)

MAIN = dict(lon0=-9.6, lon1=4.5, lat0=35.85, lat1=43.9, c=math.cos(math.radians(40)))
CAN = dict(lon0=-18.3, lon1=-13.3, lat0=27.55, lat1=29.45, c=math.cos(math.radians(28.5)))


def projector(W):
    k = W / ((MAIN["lon1"] - MAIN["lon0"]) * MAIN["c"])
    H = (MAIN["lat1"] - MAIN["lat0"]) * k
    pm = lambda lon, lat: ((lon - MAIN["lon0"]) * MAIN["c"] * k, (MAIN["lat1"] - lat) * k)
    ks = k * 0.8
    iw, ih = (CAN["lon1"] - CAN["lon0"]) * CAN["c"] * ks, (CAN["lat1"] - CAN["lat0"]) * ks
    ix, iy = W - iw - 8, H - ih - 8
    pc = lambda lon, lat: (ix + (lon - CAN["lon0"]) * CAN["c"] * ks, iy + (CAN["lat1"] - lat) * ks)
    return dict(k=k, W=W, H=H, pm=pm, pc=pc, inset=(ix, iy, iw, ih))


def is_can(poly):
    return max(p[1] for p in poly) < 30.5 and min(p[0] for p in poly) < -12.5


def d_of(poly, f):
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in (f(*p) for p in poly)) + "Z"


def land_paths(P, inset=True, fill_es="#f6efe2", fill_o="#e4ddcf", stroke="#8ea8c6", sw=1.2, only_fill=False, only_stroke=False):
    out = []
    for g in GEO:
        can = is_can(g["p"])
        if can and not inset:
            continue
        f = P["pc"] if can else P["pm"]
        fill = "none" if only_stroke else (fill_es if g["c"] == "es" else fill_o)
        st = "none" if only_fill else stroke
        out.append(f'<path d="{d_of(g["p"], f)}" fill="{fill}" stroke="{st}" stroke-width="{sw if g["c"] == "es" else sw * .6}" stroke-linejoin="round"/>')
    return "".join(out)


def inset_box(P, fill="#dbe9f8", stroke="#8ea8c6"):
    ix, iy, iw, ih = P["inset"]
    return f'<rect x="{ix - 4:.1f}" y="{iy - 4:.1f}" width="{iw + 8:.1f}" height="{ih + 8:.1f}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


def pt_xy(P, p):
    return P["pc"](p["lon"], p["lat"]) if p["lat"] < 30 else P["pm"](p["lon"], p["lat"])


def winners():
    w = {}
    for p in SUM["points"]:
        sc = SUM["scores"][p["id"]]["7"]["tmax"]
        m = {k: v["mae"] for k, v in sc.items() if k != "persistencia"}
        w[p["id"]] = min(m, key=m.get)
    return w


def map_dots(W, prefix, sea="#cfe3f7", colors=None, r=9):
    """Mapa con las 27 ciudades; cada punto con id prefix-d<i>."""
    P = projector(W)
    dots = []
    for i, p in enumerate(SUM["points"]):
        x, y = pt_xy(P, p)
        c = colors.get(p["id"], "#0b3f97") if colors else "#0b3f97"
        dots.append(f'<circle id="{prefix}-d{i}" class="{prefix}-dot" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="3"/>')
    return (f'<svg viewBox="0 0 {W} {P["H"]:.0f}" width="{W}" height="{P["H"]:.0f}">'
            f'<rect width="{W}" height="{P["H"]:.0f}" fill="{sea}" rx="22"/>{land_paths(P, sw=1.4)}{inset_box(P)}'
            f'{land_paths(P, sw=1.4) if False else ""}{"".join(dots)}</svg>'), P


def tcolor(t):
    stops = [(6, (59, 111, 214)), (12, (111, 195, 232)), (16, (170, 222, 170)), (20, (255, 227, 122)), (24, (255, 157, 61)), (29, (222, 60, 40))]
    t = max(stops[0][0], min(stops[-1][0], t))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            f = (t - a) / (b - a)
            return "#%02x%02x%02x" % tuple(round(ca[i] + (cb[i] - ca[i]) * f) for i in range(3))


def grid_map(W):
    """Mapa de la escena 'malla': capas base, celdas de temperatura y rejilla de ~25 km."""
    P = projector(W)
    H = P["H"]
    k = P["k"]
    sy = 0.225 * k                      # 25 km en latitud
    sx = 0.225 / MAIN["c"] * MAIN["c"] * k  # 25 km en longitud (proyección equidistante a 40ºN)
    land = [MPath([P["pm"](*q) for q in g["p"]]) for g in GEO if not is_can(g["p"]) and g["c"] in ("es", "pt")]
    africa = [MPath([P["pm"](*q) for q in g["p"]]) for g in GEO if g["c"] in ("ma", "dz", "eh")]
    france = [MPath([P["pm"](*q) for q in g["p"]]) for g in GEO if g["c"] in ("fr", "ad")]
    cells = []
    nx, ny = int(W // sx) + 1, int(H // sy) + 1
    for j in range(ny):
        for i in range(nx):
            cx, cy = (i + .5) * sx, (j + .5) * sy
            lon = MAIN["lon0"] + cx / (MAIN["c"] * k)
            lat = MAIN["lat1"] - cy / k
            if any(p.contains_point((cx, cy)) for p in land):
                t = 27.5 - 1.25 * (lat - 36.5) - 4.5 * math.exp(-((lon + 4.0) ** 2 / .25 + (lat - 40.8) ** 2 / .08)) \
                    - 5 * math.exp(-((lon + 0.5) ** 2 / .8 + (lat - 42.6) ** 2 / .06)) - 3.5 * math.exp(-((lat - 43.4) ** 2) / .12) \
                    - 2.5 * math.exp(-((lon + 3.2) ** 2 / .2 + (lat - 37.1) ** 2 / .05)) + 1.5 * math.exp(-((lon + 5.2) ** 2 / .6 + (lat - 37.7) ** 2 / .3))
            elif any(p.contains_point((cx, cy)) for p in africa):
                t = 29 - 0.4 * (lat - 34)
            elif any(p.contains_point((cx, cy)) for p in france):
                t = 15.5 - 0.6 * (lat - 43.5)
            else:
                t = 18.5 - 0.55 * (lat - 36.5)
            cells.append(f'<rect x="{i * sx:.1f}" y="{j * sy:.1f}" width="{sx + .3:.1f}" height="{sy + .3:.1f}" fill="{tcolor(t)}"/>')
    vx = "".join(f"M{i * sx:.1f},0V{H:.1f}" for i in range(1, nx))
    hy = "".join(f"M0,{j * sy:.1f}H{W}" for j in range(1, ny))
    mx, my = P["pm"](-3.7, 40.41)
    ci, cj = int(mx // sx), int(my // sy)
    return dict(P=P, H=H, sx=sx, sy=sy, cells="".join(cells), vx=vx, hy=hy, mad=(mx, my), cell=(ci * sx, cj * sy))


def build_maps():
    out = {}
    # escena malla: W=1000
    g = grid_map(1000)
    P, H = g["P"], g["H"]
    out["MALLA_H"] = f"{H:.0f}"
    out["MALLA_BASE"] = (f'<svg class="m-layer" viewBox="0 0 1000 {H:.0f}" width="1000" height="{H:.0f}"><rect width="1000" height="{H:.0f}" fill="#cfe3f7"/>'
                         f'{land_paths(P, inset=False, sw=0)}</svg>')
    out["MALLA_CELLS"] = f'<svg id="m-cells" class="m-layer" viewBox="0 0 1000 {H:.0f}" width="1000" height="{H:.0f}" style="opacity:.82">{g["cells"]}</svg>'
    out["MALLA_VX"] = f'<svg id="m-vx" class="m-layer" viewBox="0 0 1000 {H:.0f}" width="1000" height="{H:.0f}"><path d="{g["vx"]}" stroke="#0b3f97" stroke-opacity=".38" stroke-width="1"/></svg>'
    out["MALLA_HY"] = f'<svg id="m-hy" class="m-layer" viewBox="0 0 1000 {H:.0f}" width="1000" height="{H:.0f}"><path d="{g["hy"]}" stroke="#0b3f97" stroke-opacity=".38" stroke-width="1"/></svg>'
    cx, cy = g["cell"]
    sx, sy = g["sx"], g["sy"]
    out["MALLA_TOP"] = (f'<svg class="m-layer" viewBox="0 0 1000 {H:.0f}" width="1000" height="{H:.0f}">{land_paths(P, inset=False, only_stroke=True, stroke="#5f7fa6", sw=1.5)}'
                        f'<g id="m-hl" opacity="0"><rect x="{cx:.1f}" y="{cy:.1f}" width="{sx:.1f}" height="{sy:.1f}" fill="#ffffff" fill-opacity=".35" stroke="#ff4a2b" stroke-width="2.2"/>'
                        f'<path d="M{cx:.1f},{cy - 5:.1f}H{cx + sx:.1f}M{cx:.1f},{cy - 7.5:.1f}V{cy - 2.5:.1f}M{cx + sx:.1f},{cy - 7.5:.1f}V{cy - 2.5:.1f}" stroke="#ff4a2b" stroke-width="1"/>'
                        f'<text x="{cx + sx / 2:.1f}" y="{cy - 8:.1f}" font-family="Barlow Condensed" font-weight="800" font-size="8" fill="#ff4a2b" text-anchor="middle">25 km</text></g>'
                        f'<g id="m-clouds" opacity=".9">'
                        + "".join(f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="46" ry="20" fill="#fff"/><ellipse cx="-22" cy="-10" rx="24" ry="18" fill="#fff"/><ellipse cx="16" cy="-16" rx="28" ry="22" fill="#fff"/></g>'
                                  for x, y, s in ((120, 90, 1.1), (430, 60, .8), (760, 150, 1.0), (300, 560, .9), (640, 430, .7), (-150, 320, 1.2)))
                        + "</g></svg>")
    out["MALLA_ORIGIN"] = f"{g['mad'][0]:.1f}px {g['mad'][1]:.1f}px"
    # escena como: puntos neutros
    svg, P2 = map_dots(780, "k", r=10)
    out["MAP_COMO"], out["MAP_COMO_H"] = svg, f"{P2['H']:.0f}"
    # escena piezas: puntos por ganador
    w = winners()
    svg, P3 = map_dots(860, "p", colors={k: COL[v] for k, v in w.items()}, r=12)
    out["MAP_PIEZAS"], out["MAP_PIEZAS_H"] = svg, f"{P3['H']:.0f}"
    # orden de aparición del ganador (AIFS primero) para la rejilla de 27 del resultado
    order = sorted(w.values(), key=lambda m: m != "ecmwf_aifs025_single")
    out["DOTS27"] = "".join(f'<i class="r-dot" id="r-d{i}" style="--c:{COL[m]}"></i>' for i, m in enumerate(order))
    return out


# ---------------------------------------------------------------- subtítulos
FIX = {"Cloud.": "Claude.", "súper": None}


def caption_words(lid):
    ws = [dict(w) for w in T["lines"][lid]["words"]]
    out = []
    for w in ws:
        txt = w["w"]
        if txt.startswith(".") and out:          # "300 .000" -> "300.000"
            out[-1]["w"] += txt
            out[-1]["e"] = w["e"]
            continue
        if out and out[-1]["w"] == "súper":       # "súper ordenador." -> "superordenador."
            out[-1]["w"] = "super" + txt
            out[-1]["e"] = w["e"]
            continue
        out.append(dict(w=txt, s=w["s"], e=w["e"]))
    if lid == "n01":                               # "la 1 y 7." -> "13:07."
        i = [x["w"] for x in out].index("la")
        out[i:i + 4] = [dict(w="13:07.", s=out[i]["s"], e=out[i + 3]["e"])]
    rep = {"Cloud.": "Claude.", "costado,": "costado?", "Lo": "¿Lo", "paso,": "paso:", "Resultado.": "Resultado:"}
    for x in out:
        x["w"] = rep.get(x["w"], x["w"])
    out[0]["w"] = out[0]["w"][0].upper() + out[0]["w"][1:]
    return out


def build_captions():
    groups = []
    lids = list(T["lines"])
    for li, lid in enumerate(lids):
        ws = caption_words(lid)
        nxt = T["lines"][lids[li + 1]]["start"] if li + 1 < len(lids) else T["total"]
        cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            gap = (ws[i + 1]["s"] - w["e"]) if i + 1 < len(ws) else 9
            if w["w"][-1] in ".,?:" and len(cur) >= 2 or len(cur) >= 5 or gap >= .3 or i == len(ws) - 1:
                groups.append(cur)
                cur = []
        # tiempos de cierre
        for gi in range(len(groups)):
            pass
    # cierre de cada grupo: inicio del siguiente o final de palabra + 0.5
    html, js = [], []
    for gi, g in enumerate(groups):
        start = round(g[0]["s"] - .08, 2)
        nexts = groups[gi + 1][0]["s"] - .08 if gi + 1 < len(groups) else T["total"]
        end = round(min(g[-1]["e"] + .55, nexts), 2)
        spans = "".join(f'<span class="cw" id="cw{gi}_{wi}">{w["w"]}</span> ' for wi, w in enumerate(g))
        html.append(f'<div class="cg" id="cg{gi}"><span class="cp">{spans.strip()}</span></div>')
        js.append(f"G({gi},{start},{end},[{','.join(str(round(w['s'], 2)) for w in g)}]);")
    return "\n".join(html), "\n".join(js)


def main():
    maps = build_maps()
    sc_dir = V / "work" / "scenes"
    (V / "compositions").mkdir(exist_ok=True)
    for f in sorted(sc_dir.glob("*.html")):
        s = f.read_text(encoding="utf-8").replace("@@FONTS@@", FONTS)
        for k, v in maps.items():
            s = s.replace(f"@@{k}@@", v)
        left = re.findall(r"@@\w+@@", s)
        assert not left, (f.name, left)
        (V / "compositions" / f.name).write_text(s, encoding="utf-8")
    ch, cj = build_captions()
    cap = (V / "work" / "captions.tpl.html").read_text(encoding="utf-8").replace("@@FONTS@@", FONTS).replace("@@GROUPS@@", ch).replace("@@JS@@", cj)
    (V / "compositions" / "captions.html").write_text(cap, encoding="utf-8")
    build_index()
    print("ok", [f.name for f in sc_dir.glob("*.html")])


# ---------------------------------------------------------------- índice raíz y audio
SFX = [  # (fichero, inicio absoluto, duración, volumen, media-start)
    ("sfx_001", 0.0, 2.7, .32, 0),       # reloj
    ("sfx_002", 2.0, 1.3, .38, 0),       # plato entra
    ("sfx_004", 5.86, .5, .3, 0), ("sfx_004", 6.02, .5, .3, 0), ("sfx_004", 6.18, .5, .3, 0),  # chips
    ("sfx_002", 8.25, 1.3, .42, 0),      # iris al mapa
    ("sfx_003", 12.75, 1.5, .26, 0),     # rejilla
    ("sfx_002", 14.45, 1.3, .3, 0),      # punch-in
    ("sfx_004", 20.05, .5, .3, 0), ("sfx_004", 21.63, .5, .3, 0), ("sfx_004", 23.45, .5, .3, 0),
    ("sfx_004", 24.39, .5, .3, 0), ("sfx_004", 24.97, .5, .3, 0), ("sfx_004", 25.47, .5, .3, 0),  # modelos
    ("sfx_002", 26.75, 1.3, .42, 0),     # whip a fallo
    ("sfx_007", 31.6, .9, .5, 0),        # MUCHO
    ("sfx_003", 32.85, 1.5, .26, 0),     # flecha calendario
    ("sfx_007", 39.5, .9, .5, 0),        # FALLÓ
    ("sfx_002", 40.4, 1.3, .38, 0),      # a claude
    ("sfx_006", 41.5, 2.9, .28, 3.0),    # teclado
    ("sfx_007", 47.0, .9, .5, 0),        # NO EXISTÍA
    ("sfx_002", 47.95, 1.3, .38, 0),     # a como
    ("sfx_004", 56.1, .5, .3, 0), ("sfx_004", 57.57, .5, .3, 0),
    ("sfx_002", 60.6, 1.3, .38, 0), ("sfx_002", 62.75, 1.3, .34, 0), ("sfx_002", 65.05, 1.3, .34, 0),  # piezas
    ("sfx_005", 72.45, 4.2, .42, 0),     # riser al 2,0 ºC
    ("sfx_002", 82.5, 1.3, .38, 0),
    ("sfx_004", 84.68, .5, .3, 0), ("sfx_004", 85.58, .5, .3, 0), ("sfx_004", 88.52, .5, .3, 0),
    ("sfx_002", 95.75, 1.3, .38, 0),
]
MUSIC_AT = 1.25


def build_index():
    sc = T["scenes"]
    total = T["total"]
    hosts = "\n".join(
        f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" data-start="{s["start"]}" '
        f'data-duration="{s["dur"]}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for s in sc)
    voice = "\n".join(
        f'      <audio id="v-{k}" class="clip" src="assets/voice/{k}.wav" data-start="{v["start"]}" data-duration="{v["dur"]}" data-track-index="3" data-volume="1"></audio>'
        for k, v in T["lines"].items())
    # música: sube en los huecos sin voz, baja bajo la voz
    pts = [(0, .55)]
    for k, v in T["lines"].items():
        a, b = v["start"] - MUSIC_AT, v["start"] + v["dur"] - MUSIC_AT
        if a - pts[-1][0] > 1.0:
            pts.append((round(a - .3, 2), pts[-1][1] if pts[-1][1] < .5 else 1.0))
        pts += [(round(max(a - .05, 0), 2), .3), (round(b, 2), .3)]
        pts.append((round(b + .35, 2), 1.0))
    end = total - MUSIC_AT
    pts = [p for p in pts if p[0] < end - 3]
    pts += [(round(end - 3, 2), 1.0), (round(end, 2), 0.0)]
    pts.sort()
    lane = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": t, "v": v} for t, v in pts]}]})
    music = (f'      <audio id="music" class="clip" src="assets/music/track.wav" data-start="{MUSIC_AT}" data-duration="{round(end, 2)}" '
             f"data-track-index=\"2\" data-volume=\"0.5\" data-automation='{lane}'></audio>")
    fx = "\n".join(
        f'      <audio id="fx{i:02d}" class="clip" src="assets/sfx/{f}.mp3" data-start="{s}" data-duration="{d}" data-track-index="{5 + i % 4}" data-volume="{v}"'
        + (f' data-media-start="{m}"' if m else "") + "></audio>" for i, (f, s, d, v, m) in enumerate(SFX))
    html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b3f97; }}
      #root {{ position: relative; width: 1920px; height: 1080px; overflow: hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1920" data-height="1080" data-motion-blur="on">
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{total}" data-track-index="4" data-track-kind="captions" data-width="1920" data-height="1080"></div>
{music}
{voice}
{fx}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    (V / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
