from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Optional
import re
from urllib.parse import urlparse

@dataclass
class ICPProfile:
    industries: list[str]
    company_sizes: list[str]
    locations: list[str]
    roles: list[str]
    min_score: float = 0.0

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "ICPProfile":
        return cls(
            industries=[str(x).lower() for x in d.get("industries", [])],
            company_sizes=[str(x).lower() for x in d.get("company_sizes", [])],
            locations=[str(x).lower() for x in d.get("locations", [])],
            roles=[str(x).lower() for x in d.get("roles", [])],
            min_score=float(d.get("min_score", 0.0)),
        )

def _contains_any(text: str, terms: list[str]) -> bool:
    t=text.lower()
    return any(term and term in t for term in terms)

def _size_match(text: str, sizes: list[str]) -> bool:
    if not sizes: return False
    t=text.lower()
    patterns={
        "startup": [r"\bstartup\b", r"\bstart-up\b"],
        "small": [r"\bsmall business\b", r"\b1[-– ]?50\b", r"\b11[-– ]?50\b"],
        "mid-market": [r"\bmid[- ]market\b", r"\b51[-– ]?200\b", r"\b201[-– ]?500\b"],
        "enterprise": [r"\benterprise\b", r"\b1000\+?\b", r"\b5001\+?\b"],
    }
    for s in sizes:
        if s in patterns and any(re.search(p,t) for p in patterns[s]): return True
        if s in t: return True
    return False

def compute_icp_match(profile: Optional[ICPProfile], company_text: str, leadership_roles: list[str]) -> tuple[float, list[str]]:
    if not profile: return 0.0, []
    dimensions=[bool(profile.industries and _contains_any(company_text, profile.industries)),
                bool(profile.company_sizes and _size_match(company_text, profile.company_sizes)),
                bool(profile.locations and _contains_any(company_text, profile.locations)),
                bool(profile.roles and _contains_any(" ".join(leadership_roles), profile.roles))]
    active=sum(bool(x) for x in [profile.industries,profile.company_sizes,profile.locations,profile.roles])
    if active == 0: return 0.0, []
    score=round(sum(dimensions)/active*100,2)
    reasons=[]
    labels=["industry","company_size","location","role"]
    for label,ok in zip(labels,dimensions):
        if ok: reasons.append(f"{label}=match")
    return score,reasons

def buying_signals(text: str) -> list[dict[str,str]]:
    patterns=[
        ("hiring","hiring|we are hiring|careers|open roles|join our team"),
        ("expansion","expanding|expansion|new office|new market|global expansion"),
        ("product_launch","launch|launched|new product|new platform|release"),
        ("funding","funding|raised|series a|series b|series c|investment"),
        ("growth","growth|growing|scale|scaling"),
    ]
    found=[]
    for kind,pat in patterns:
        m=re.search(pat,text,re.I)
        if m: found.append({"type":kind,"evidence":text[max(0,m.start()-120):m.end()+220].strip()})
    return found

def estimate_deal_value(text: str) -> float:
    # Conservative heuristic; returns 0 when no explicit pricing/contract signal exists.
    vals=[]
    for m in re.finditer(r"\$\s?([\d,.]+)\s?(k|m|million|thousand)?", text, re.I):
        n=float(m.group(1).replace(",",""))
        unit=(m.group(2) or "").lower()
        if unit in ("m","million"): n*=1_000_000
        elif unit in ("k","thousand"): n*=1_000
        vals.append(n)
    return max(vals) if vals else 0.0

def lead_to_revenue_score(icp_score: float, intent_count: int, deal_value: float, sales_effort: float=0.5) -> tuple[float,str]:
    value_component=min(deal_value/100000,1.0) if deal_value else 0.25
    intent_component=min(intent_count/3,1.0)
    effort=max(0.1,min(sales_effort,1.0))
    score=round(max(0,min(100,0.45*icp_score+0.35*intent_component*100+0.20*value_component*100))/effort,2)
    return min(score,100.0), f"ICP={icp_score:.1f}, intent={intent_count}, deal_value=${deal_value:,.0f}, effort_factor={effort:.2f}"

def territory_analysis(location: str|None, industry: str|None, counts: dict[str,int]) -> dict[str,Any]:
    key=f"{location or 'unknown'} | {industry or 'unknown'}"
    return {"segment":key,"lead_count":counts.get(key,1),"market_gap_signal":"high" if counts.get(key,1)<=2 else "normal"}

def personalized_outreach(company_name: str, contact_name: str|None, overview: str, signals: list[dict[str,str]]) -> dict[str,str]:
    contact_parts=(contact_name or "").split()
    first=contact_parts[0] if contact_parts else "there"
    hook=signals[0]["type"].replace("_"," ") if signals else "recent company activity"
    email=f"Hi {first},\n\nI came across {company_name} and noticed your {hook}. {overview[:220].strip()}\n\nI thought this may be relevant to your team. Would you be open to a short conversation to see if there is a fit?\n\nBest,\nSales Team"
    linkedin=f"Hi {first}, noticed {company_name}'s recent {hook}. Your work looks relevant to what we do. Open to connecting?"
    return {"email":email,"linkedin":linkedin}

def normalize_company_key(name: str|None, domain: str) -> str:
    return re.sub(r"[^a-z0-9]","",(name or domain).lower())
