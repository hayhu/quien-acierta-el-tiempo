import json, sys
from collections import defaultdict
raw = json.load(open(sys.argv[1]))
MODELS = ["ecmwf_ifs025","ecmwf_aifs025_single","gfs_global","icon_global","ukmo_global_deterministic_10km","gem_global"]
LEADS=[1,3,5,7]
def daily(times, vals, kind):
    d=defaultdict(list)
    for t,v in zip(times,vals): d[t[:10]].append(v)
    o={}
    for day,vs in d.items():
        if len(vs)==24 and all(v is not None for v in vs):
            o[day]= max(vs) if kind=="t" else sum(vs)
    return o
res={"cities":{}, "lead":{}, "monthly":{}, "case":None}
agg=defaultdict(lambda: defaultdict(list))  # (model,lead) -> list of (city,day,ft,ot,fp,op)
for city,r in raw.items():
    T=r["obs"]["time"]; ot=daily(T,r["obs"]["temperature_2m"],"t"); op=daily(T,r["obs"]["precipitation"],"p")
    ft=r["fc"]["time"]
    for m in MODELS:
        for L in LEADS:
            kt=f"temperature_2m_previous_day{L}_{m}"; kp=f"precipitation_previous_day{L}_{m}"
            if kt not in r["fc"]: continue
            dt=daily(ft,r["fc"][kt],"t"); dp=daily(ft,r["fc"][kp],"p")
            for day in dt:
                if day in ot and day in dp and day in op:
                    agg[(m,L)][city].append((day,dt[day],ot[day],dp[day],op[day]))
# common days per lead (all models present) for fair comparison
def stats(rows):
    if not rows: return None
    n=len(rows); e=[f-o for _,f,o,_,_ in rows]
    mae=sum(abs(x) for x in e)/n; bias=sum(e)/n; w2=sum(abs(x)<=2 for x in e)/n
    hit=sum((fp>=1)==(op>=1) for *_,fp,op in rows)/n
    pod_d=[r for r in rows if r[4]>=1]; pod=sum(r[3]>=1 for r in pod_d)/len(pod_d) if pod_d else None
    fa_d=[r for r in rows if r[3]>=1]; far=sum(r[4]<1 for r in fa_d)/len(fa_d) if fa_d else None
    return dict(n=n,mae=round(mae,2),bias=round(bias,2),w2=round(w2*100,1),rain=round(hit*100,1),pod=round(pod*100,1) if pod is not None else None,far=round(far*100,1) if far is not None else None)
cities=list(raw)
for L in LEADS:
    ms=[m for m in MODELS if any(agg[(m,L)][c] for c in cities)]
    res["lead"][L]={}
    for c in cities:
        common=None
        for m in ms:
            s={x[0] for x in agg[(m,L)][c]}; common=s if common is None else common&s
        for m in ms:
            rows=[x for x in agg[(m,L)][c] if x[0] in common]
            res["cities"].setdefault(c,{}).setdefault(str(L),{})[m]=stats(rows)
            res["lead"][L].setdefault(m,[]).extend(rows)
    for m in ms: res["lead"][L][m]=stats(res["lead"][L][m])
# monthly MAE at lead 5 (all models), common days
L=5; ms=[m for m in MODELS if res["lead"][L].get(m)]
for c in cities:
    common=None
    for m in ms:
        s={x[0] for x in agg[(m,L)][c]}; common=s if common is None else common&s
    for m in ms:
        for day,f,o,_,_ in agg[(m,L)][c]:
            if day in common: res["monthly"].setdefault(m,{}).setdefault(day[:7],[]).append(abs(f-o))
res["monthly"]={m:{k:round(sum(v)/len(v),2) for k,v in sorted(d.items())} for m,d in res["monthly"].items()}
# case: Madrid, a day with big error spread at lead 7
c="Madrid"; best=None
days={x[0]:x for x in agg[("ecmwf_ifs025",7)][c]}
for day in days:
    vals={m:{x[0]:x for x in agg[(m,7)][c]}.get(day) for m in ["ecmwf_ifs025","gfs_global","ecmwf_aifs025_single","gem_global"]}
    if all(vals.values()):
        spread=max(v[1] for v in vals.values())-min(v[1] for v in vals.values())
        if best is None or spread>best[0]: best=(spread,day,vals)
sp,day,vals=best
res["case"]={"city":c,"day":day,"obs":vals["ecmwf_ifs025"][2],"fc":{m:{"t":round(v[1],1),"p":round(v[3],1)} for m,v in vals.items()},"obs_p":round(vals["ecmwf_ifs025"][4],1)}
# first/last day
alld=sorted({x[0] for k in agg for c in agg[k] for x in agg[k][c]})
res["period"]=[alld[0],alld[-1]]
json.dump(res,open(sys.argv[2],"w"))
for L in LEADS:
    print("lead",L); [print("  ",m,v) for m,v in res["lead"][L].items()]
print(res["case"]); print(res["period"])
