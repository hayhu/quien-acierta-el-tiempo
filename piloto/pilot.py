import json, urllib.request, sys, time
from collections import defaultdict
CITIES = {"Madrid":(40.41,-3.70),"Barcelona":(41.39,2.17),"Sevilla":(37.39,-5.98),
          "Bilbao":(43.26,-2.93),"Valencia":(39.47,-0.38),"A Coruña":(43.36,-8.41),
          "Zaragoza":(41.65,-0.88),"Valladolid":(41.65,-4.72),"Granada":(37.18,-3.60),"Murcia":(37.98,-1.13)}
# Con un 2º argumento: lista de ciudades separadas por comas (solo esas); fusiona con el JSON existente
import os
ONLY = sys.argv[2].split(",") if len(sys.argv)>2 else None
MODELS = ["ecmwf_ifs025","ecmwf_aifs025_single","gfs_global","icon_global","ukmo_global_deterministic_10km","gem_global"]
START, END = "2025-12-01", "2026-12-10"
LEADS = [1,3,5,7]
def get(url):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(url, timeout=120))
        except Exception as e: print("retry",e,file=sys.stderr); time.sleep(5)
out = json.load(open(sys.argv[1],encoding='utf-8')) if os.path.exists(sys.argv[1]) else {}
for city,(la,lo) in CITIES.items():
    if ONLY and city not in ONLY: continue
    hv = ",".join(f"{v}_previous_day{d}" for v in ("temperature_2m","precipitation") for d in LEADS)
    f = get(f"https://previous-runs-api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&hourly={hv}&start_date={START}&end_date={END}&models={','.join(MODELS)}")
    o = get(f"https://archive-api.open-meteo.com/v1/archive?latitude={la}&longitude={lo}&hourly=temperature_2m,precipitation&start_date={START}&end_date={END}&models=era5")
    out[city] = {"fc":f["hourly"],"obs":o["hourly"]}
    print(city, "ok", file=sys.stderr)
json.dump(out, open(sys.argv[1],"w"))
