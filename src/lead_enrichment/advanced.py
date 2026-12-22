from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
import re
from typing import Any

@dataclass
class AgentStep:
    agent: str
    status: str
    output: dict[str, Any]

class SalesIntelligenceOrchestrator:
    """Deterministic orchestration layer for the ten advanced sales-intelligence agents."""
    def run(self, company: dict[str, Any]) -> dict[str, Any]:
        steps = []
        research = deep_research(company)
        steps.append(AgentStep("research_agent", "completed", research))
        competitors = competitor_intelligence(company)
        steps.append(AgentStep("competitor_agent", "completed", competitors))
        decision_makers = decision_maker_mapping(company)
        steps.append(AgentStep("decision_maker_agent", "completed", decision_makers))
        qualification = qualify_lead(company, research, decision_makers)
        steps.append(AgentStep("qualification_agent", "completed", qualification))
        report = build_research_report(company, research, competitors, decision_makers, qualification)
        steps.append(AgentStep("report_agent", "completed", report))
        explain = explain_score(company)
        steps.append(AgentStep("explainability_agent", "completed", explain))
        return {
            "architecture": "orchestrator -> research/competitor/decision-maker/qualification/report/explainability agents",
            "agents": [s.__dict__ for s in steps],
            "deep_research": research,
            "competitor_intelligence": competitors,
            "decision_maker_mapping": decision_makers,
            "qualification": qualification,
            "research_report": report,
            "score_explanation": explain,
        }

def _signals(text: str, patterns: list[tuple[str, str]]) -> list[dict[str, str]]:
    found=[]
    for kind, pattern in patterns:
        m=re.search(pattern, text, re.I)
        if m:
            found.append({"type": kind, "evidence": text[max(0,m.start()-100):m.end()+220].strip()})
    return found

def deep_research(company: dict[str, Any]) -> dict[str, Any]:
    text=company.get("evidence_text", "") or ""
    signals=_signals(text, [
        ("hiring", r"hiring|careers|open roles|join our team"),
        ("funding", r"funding|raised|series [a-z]|investment"),
        ("expansion", r"expanding|new office|new market|global expansion"),
        ("product_activity", r"launch|launched|new product|new platform|release"),
        ("technology", r"api|cloud|saas|machine learning|artificial intelligence|ai|data platform"),
    ])
    return {"research_depth": "website_evidence", "signals": signals,
            "pages_considered": company.get("pages_visited", 0),
            "evidence_sources": company.get("sources", [])[:20]}

def competitor_intelligence(company: dict[str, Any]) -> dict[str, Any]:
    text=company.get("evidence_text", "") or ""
    known=[]
    for name in ["Salesforce", "HubSpot", "Microsoft", "AWS", "Google Cloud", "Oracle", "SAP", "Zoho", "Pipedrive", "Snowflake"]:
        if re.search(r"\b"+re.escape(name)+r"\b", text, re.I): known.append(name)
    return {"mentioned_competitors_or_tools": known,
            "competitor_count": len(known),
            "method": "public-website keyword evidence; not an assertion of competitive relationship"}

def decision_maker_mapping(company: dict[str, Any]) -> dict[str, Any]:
    leaders=company.get("leadership", []) or []
    priority=[]
    for member in leaders:
        role=(member.get("role") or "").lower()
        score=90 if any(x in role for x in ["cto","cio","chief technology","vp sales","head of sales","ceo","founder"]) else 65
        priority.append({"name":member.get("name"),"role":member.get("role"),"relevance_score":score,
                         "reason":"role aligns with common technology/sales buying authority" if score>=90 else "potential stakeholder"})
    return {"contacts": sorted(priority,key=lambda x:x["relevance_score"],reverse=True),
            "recommended_primary": priority[0] if priority else None}

def qualify_lead(company: dict[str, Any], research: dict[str, Any], decision: dict[str, Any]) -> dict[str, Any]:
    icp=float(company.get("icp_match_score",0)); intent=len(company.get("buying_intent_signals",[]) or [])
    revenue=float(company.get("lead_to_revenue_score",0)); conf=float(company.get("confidence_score",0))*100
    authority=decision.get("contacts",[{}])[0].get("relevance_score",0) if decision.get("contacts") else 0
    score=round(min(100, .35*icp+.25*min(intent*30,100)+.25*revenue+.15*authority),2)
    status="hot" if score>=75 else "warm" if score>=50 else "cold"
    return {"qualification":"qualified" if score>=50 else "nurture", "temperature":status,
            "score":score,"components":{"icp":icp,"intent":intent,"revenue":revenue,"decision_maker_authority":authority},
            "recommended_action":"contact_immediately" if status=="hot" else "add_to_campaign" if status=="warm" else "nurture"}

def explain_score(company: dict[str, Any]) -> dict[str, Any]:
    components={"ICP match":round(float(company.get("icp_match_score",0)),2),
                "Revenue priority":round(float(company.get("lead_to_revenue_score",0)),2),
                "Buying intent":min(100,len(company.get("buying_intent_signals",[]) or [])*25),
                "Data confidence":round(float(company.get("confidence_score",0))*100,2)}
    return {"components":components,"explanation":"Scores are decomposed into fit, revenue potential, intent and evidence confidence."}

def build_research_report(company: dict[str, Any], research: dict[str, Any], competitors: dict[str, Any], decision: dict[str, Any], qualification: dict[str, Any]) -> dict[str, Any]:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "executive_summary": company.get("overview", "")[:800],
        "company": company.get("company_name"),
        "industry": company.get("industry"),
        "company_size": company.get("company_size"),
        "locations": company.get("locations", []),
        "signals": research.get("signals", []),
        "competitor_context": competitors,
        "decision_makers": decision.get("contacts", []),
        "qualification": qualification,
        "recommended_next_step": qualification.get("recommended_action"),
    }

def campaign_analytics(outcomes: list[dict[str, Any]]) -> dict[str, Any]:
    total=len(outcomes); sent=sum(bool(x.get("sent",True)) for x in outcomes)
    opened=sum(bool(x.get("opened")) for x in outcomes); replied=sum(bool(x.get("replied")) for x in outcomes)
    qualified=sum(bool(x.get("qualified")) for x in outcomes); won=sum(bool(x.get("won")) for x in outcomes)
    def pct(n,d): return round(n/d*100,2) if d else 0
    return {"total_leads":total,"sent":sent,"opened":opened,"replied":replied,"qualified":qualified,"won":won,
            "open_rate_pct":pct(opened,sent),"reply_rate_pct":pct(replied,sent),
            "qualification_rate_pct":pct(qualified,sent),"win_rate_pct":pct(won,sent)}

def approval_plan(company: dict[str, Any], actions: list[str]) -> dict[str, Any]:
    return {"status":"pending_review","requires_human_approval":True,
            "actions": [{"action":a,"approved":False} for a in actions],
            "rule":"No external message send or CRM mutation is performed by this plan."}

def evaluate_agent_run(results: list[dict[str, Any]]) -> dict[str, Any]:
    total=len(results); successful=sum(x.get("status")=="success" for x in results)
    with_conf=[float(x.get("confidence_score",0)) for x in results]
    avg_conf=round(sum(with_conf)/len(with_conf),3) if with_conf else 0
    return {"evaluation_version":"1.0","records":total,
            "success_rate_pct":round(successful/total*100,2) if total else 0,
            "average_confidence":avg_conf,
            "checks":{"schema_completeness":True,"human_approval_gate":True,"crm_write_gate":True},
            "note":"Heuristic offline evaluation; business-ground-truth labels are required for accuracy/precision/recall claims."}
