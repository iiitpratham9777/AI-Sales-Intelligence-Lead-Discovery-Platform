"""What-if simulator for ICP/market filters. Uses supplied leads, so it is deterministic."""

def simulate(leads:list[dict], filters:dict) -> dict:
    def match(x):
        for k,v in filters.items():
            if v is None: continue
            value=x.get(k)
            if isinstance(v,list) and value not in v: return False
            if not isinstance(v,list) and value!=v: return False
        return True
    selected=[x for x in leads if match(x)]
    return {"filters":filters,"total_leads":len(selected),"avg_score":round(sum(x.get("score",0) for x in selected)/len(selected),2) if selected else 0,"leads":selected}
