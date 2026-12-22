"""Evidence-weighted "Why Now?" opportunity detector."""
DEFAULT_WEIGHTS={"funding":25,"hiring":20,"product_launch":20,"expansion":15,"leadership_change":10,"news":10}

def detect_why_now(signals: dict, weights: dict|None=None) -> dict:
    weights={**DEFAULT_WEIGHTS,**(weights or {})}; reasons=[]; score=0
    for key,w in weights.items():
        if signals.get(key):
            score += w; reasons.append({"signal":key,"weight":w,"evidence":signals[key] if isinstance(signals[key],str) else True})
    return {"why_now_score":min(score,100),"reasons":sorted(reasons,key=lambda x:x["weight"],reverse=True),"priority":"high" if score>=60 else "medium" if score>=30 else "low"}
