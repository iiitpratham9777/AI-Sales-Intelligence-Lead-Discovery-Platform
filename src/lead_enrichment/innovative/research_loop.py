"""Self-correcting research loop with confidence and contradiction checks."""

def research_until_confident(research_fn, query, min_confidence=.85, max_rounds=3):
    rounds=[]
    for i in range(max_rounds):
        result=research_fn(query, rounds)
        rounds.append(result)
        if result.get("confidence",0)>=min_confidence and not result.get("contradictions"): break
    best=max(rounds,key=lambda x:x.get("confidence",0),default={})
    return {"query":query,"rounds":rounds,"final":best,"stopped_early":len(rounds)<max_rounds}
