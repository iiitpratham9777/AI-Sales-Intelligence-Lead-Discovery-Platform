from __future__ import annotations
import csv, json
from pathlib import Path
from collections import defaultdict
from typing import Any

VALID={"contacted","qualified","won","lost","new"}

def load_feedback(path: str|None) -> list[dict[str,Any]]:
    if not path: return []
    p=Path(path)
    raw=p.read_text(encoding="utf-8")
    if p.suffix.lower()==".json":
        data=json.loads(raw); return data if isinstance(data,list) else data.get("leads",[])
    with p.open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))

def learn_signal_weights(records: list[dict[str,Any]]) -> dict[str,Any]:
    stats=defaultdict(lambda: {"total":0,"won":0,"qualified":0})
    for r in records:
        status=str(r.get("status","new")).lower()
        signals=r.get("signals",[])
        if isinstance(signals,str):
            signals=[x.strip() for x in signals.split(",") if x.strip()]
        for s in signals:
            stats[s]["total"]+=1
            stats[s]["won"]+=int(status=="won")
            stats[s]["qualified"]+=int(status=="qualified")
    weights={}
    for s,v in stats.items():
        weights[s]=round((v["won"]*2+v["qualified"])/(max(v["total"],1)*2),3)
    return {"signal_weights":weights,"observations":sum(v["total"] for v in stats.values())}
