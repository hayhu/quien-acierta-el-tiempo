"""Coloca las frases de la narración en la línea de tiempo y define las escenas (work/timing.json)."""
import json
n = json.load(open("assets/voice/narration.json", encoding="utf-8"))
W = json.load(open("work/words.json", encoding="utf-8"))
SC = [("hook", ["n01", "n02"]), ("malla", ["n03", "n04", "n05"]), ("fallo", ["n06", "n07"]), ("claude", ["n08", "n09"]),
      ("como", ["n10", "n11"]), ("piezas", ["n12"]), ("payoff", ["n13", "n14"]), ("coste", ["n15", "n16"]), ("final", ["n17"])]
EXTRA = {"n05": 0.5, "n07": 0.9, "n09": 0.4, "n12": 3.6, "n13": 0.3, "n14": 0.6, "n16": 0.3}  # pausas extra tras la frase
t = 0.6
out = {"lines": {}, "scenes": []}
for i, (s, ls) in enumerate(SC):
    s0 = 0 if i == 0 else round(t - 0.45, 2)
    for l in ls:
        d = n[l]["dur"]
        out["lines"][l] = {"start": round(t, 2), "dur": d, "words": [{"w": w["w"], "s": round(t + w["s"], 2), "e": round(t + w["e"], 2)} for w in W[l]]}
        t += d + 0.35 + EXTRA.get(l, 0)
    t += 0.55
    out["scenes"].append({"id": s, "start": s0})
end = t + 3.6
for i, sc in enumerate(out["scenes"]):
    sc["dur"] = round((out["scenes"][i + 1]["start"] if i + 1 < len(out["scenes"]) else end) - sc["start"], 2)
out["total"] = round(end, 2)
json.dump(out, open("work/timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("total", out["total"])
