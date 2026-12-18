"""Genera una rejilla de relieve (m) de la Península, Baleares y Canarias con la API de elevación de Open-Meteo.
Salida: web/data/relief.json  {"pen":{lat0,lon0,step,nlat,nlon,z:[...]}, "can":{...}}  (0 = mar)"""
import json, urllib.request, time, sys, os
def box(lat0,lat1,lon0,lon1,step):
    lats=[round(lat0+i*step,3) for i in range(int(round((lat1-lat0)/step))+1)]
    lons=[round(lon0+j*step,3) for j in range(int(round((lon1-lon0)/step))+1)]
    pts=[(a,o) for a in lats for o in lons]; z=[]
    for k in range(0,len(pts),100):
        ch=pts[k:k+100]
        url="https://api.open-meteo.com/v1/elevation?latitude="+",".join(str(a) for a,_ in ch)+"&longitude="+",".join(str(o) for _,o in ch)
        for t in range(5):
            try: z+= [max(0,round(e)) for e in json.load(urllib.request.urlopen(url,timeout=60))["elevation"]]; break
            except Exception as e: print("retry",e,file=sys.stderr); time.sleep(10)
        else: raise SystemExit("fallo elevación")
        time.sleep(0.3)
    return dict(lat0=lat0,lon0=lon0,step=step,nlat=len(lats),nlon=len(lons),z=z)
out={"pen":box(35.9,43.9,-9.5,4.5,0.1),"can":box(27.6,29.45,-18.2,-13.3,0.05)}
json.dump(out,open(sys.argv[1],"w"),separators=(",",":"))
print("ok",os.path.getsize(sys.argv[1]))
