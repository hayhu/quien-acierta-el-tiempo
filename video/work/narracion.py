"""Genera la narración con el motor local de VozPropia (perfil «Narrador VozPropia»)."""
import json, sys, urllib.request, uuid, os
LINES = [
 ("n01", "Dieciocho de diciembre, la una y siete. Pausa del pincho de tortilla."),
 ("n02", "Y la pregunta de siempre entre aficionados: ¿qué modelo acierta más el tiempo?"),
 ("n03", "Un modelo es un programa que simula la atmósfera en un superordenador."),
 ("n04", "Divide el planeta en cuadrados de diez a veinticinco kilómetros y calcula qué pasará en cada uno."),
 ("n05", "Europa tiene el ECMWF, y una versión con inteligencia artificial. Estados Unidos, el GFS. Alemania, Reino Unido y Canadá, los suyos."),
 ("n06", "Pero nadie te dice cuál acertó de verdad en tu ciudad. Y a veces fallan mucho."),
 ("n07", "Siete días antes del nueve de abril, en Madrid, el europeo anunciaba diecisiete grados y lluvia. Hizo veinticinco y medio, y sol."),
 ("n08", "Así que, entre el pincho y el café, se lo encargué a Claude."),
 ("n09", "Primero investigó si ya existía algo así. No existía."),
 ("n10", "Luego encontró un archivo con lo que dijo cada modelo hasta siete días antes, y lo que pasó de verdad."),
 ("n11", "Con eso construyó la app: veintisiete ciudades, seis modelos y más de trescientas mil previsiones comparadas."),
 ("n12", "Una carrera para ver quién gana, un mapa con el ganador de cada ciudad, y una máquina del tiempo."),
 ("n13", "Resultado: a una semana vista, la inteligencia artificial europea falla dos grados de media, y gana en veintiuna de las veintisiete ciudades."),
 ("n14", "Decir que hará como hoy falla más de tres."),
 ("n15", "¿Lo que ha costado? Unas dos horas, y cero euros en datos, todos abiertos. Y yo, no he escrito ni una sola línea de código."),
 ("n16", "Se actualiza sola cada mañana. Próximo paso: compararla con las estaciones oficiales de medición."),
 ("n17", "¿Quién acierta el tiempo? Ahora, ya lo sabemos."),
]
PROFILE, SEED = "cb02e1c1", int(__import__("os").environ.get("SEED", 11))
out = sys.argv[1]; only = set(sys.argv[2:])
meta = {}
for lid, text in LINES:
    if only and lid not in only: continue
    b = uuid.uuid4().hex
    fields = {"text": text, "profile_id": PROFILE, "language": "Spanish", "seed": str(SEED)}
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items()) + f"--{b}--\r\n".encode()
    req = urllib.request.Request("http://127.0.0.1:3900/generate", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    r = urllib.request.urlopen(req, timeout=600)
    open(os.path.join(out, lid + ".wav"), "wb").write(r.read())
    meta[lid] = {"text": text, "dur": float(r.headers.get("X-Audio-Duration", 0)), "gen": r.headers.get("X-Gen-Time")}
    print(lid, meta[lid]["dur"], "s", flush=True)
p = os.path.join(out, "narration.json")
old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
old.update(meta); json.dump(old, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", round(sum(v["dur"] for v in old.values()), 1))
