from __future__ import annotations
import argparse, asyncio, json, sys, traceback, uuid
from difflib import SequenceMatcher
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT=Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT=PROJECT_ROOT/"outputs"/"output.json"

def parse_args():
    p=argparse.ArgumentParser(description="Autonomous Lead Enrichment & Revenue Intelligence Agent")
    g=p.add_mutually_exclusive_group(required=True); g.add_argument("--domains",nargs="+"); g.add_argument("--input")
    p.add_argument("--mock",action="store_true"); p.add_argument("--debug",action="store_true")
    p.add_argument("--output",default=str(DEFAULT_OUTPUT))
    p.add_argument("--icp",help="JSON file defining industries, company_sizes, locations, roles")
    p.add_argument("--feedback",help="CRM outcome JSON/CSV with lead status and signals")
    p.add_argument("--crm-sync",action="store_true",help="Sync approved results to configured CRM")
    p.add_argument("--approve-crm-sync",action="store_true",help="Required with --crm-sync; otherwise preview only")
    p.add_argument("--campaign-outcomes",help="Optional JSON file for campaign performance analytics")
    p.add_argument("--approval-report",action="store_true",help="Include human-in-the-loop approval summary")
    return p.parse_args()

def load_domains(args):
    domains=list(args.domains or [])
    if args.input:
        path=Path(args.input)
        raw=path.read_text(encoding="utf-8")
        if path.suffix.lower()==".json":
            data=json.loads(raw); domains.extend(data if isinstance(data,list) else data.get("domains",[]))
        else: domains.extend(x.strip() for x in raw.splitlines() if x.strip())
    domains=list(dict.fromkeys(domains))
    if not domains: raise ValueError("No domains provided")
    return domains

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if path else None

async def run_async(args):
    from lead_enrichment.browser.browser_manager import BrowserManager
    from lead_enrichment.config import AppConfig
    from lead_enrichment.pipeline.enrichment import enrich_domain
    from lead_enrichment.scoring.intelligence import ICPProfile, normalize_company_key, territory_analysis
    from lead_enrichment.feedback import load_feedback, learn_signal_weights
    from lead_enrichment.crm import get_crm
    from lead_enrichment.schemas.company import RunOutput
    from lead_enrichment.advanced import campaign_analytics, evaluate_agent_run

    config=AppConfig(mock_mode=args.mock); domains=load_domains(args)
    icp=ICPProfile.from_dict(load_json(args.icp)) if args.icp else None
    feedback=load_feedback(args.feedback); learning=learn_signal_weights(feedback)
    browser=BrowserManager(config.browser); sem=asyncio.Semaphore(config.max_concurrent_domains)
    async def process(d):
        async with sem: return await enrich_domain(d,config,browser,icp)
    try: results=await asyncio.gather(*(process(d) for d in domains))
    finally: await browser.stop()

    # 10. Duplicate detection: same normalized company key or domain.
    seen={}; duplicate_count=0
    for r in results:
        key=normalize_company_key(r.company_name,r.domain)
        duplicate=None
        if key in seen:
            duplicate=seen[key]
        else:
            for prior_key, prior_domain in seen.items():
                if len(key) > 5 and SequenceMatcher(None,key,prior_key).ratio() >= 0.92:
                    duplicate=prior_domain; break
        if duplicate:
            r.duplicate_of=duplicate; duplicate_count+=1
        else: seen[key]=r.domain

    # 4. Territory/market gap analysis across this run.
    counts={}
    for r in results:
        loc=(r.locations[0] if r.locations else "unknown").lower()
        ind=(r.industry or "unknown").lower()
        k=f"{loc} | {ind}"; counts[k]=counts.get(k,0)+1
    for r in results:
        r.territory=territory_analysis(r.locations[0] if r.locations else None,r.industry,counts)

    crm_preview=[]
    for r in results:
        if r.duplicate_of: continue
        crm_preview.append({"domain":r.domain,"company_name":r.company_name,"icp_match_score":r.icp_match_score,
                            "lead_to_revenue_score":r.lead_to_revenue_score,"overview":r.overview,
                            "conflicts":{"existing_record_unknown":True},"requires_approval":True})
    crm_result=None
    if args.crm_sync:
        crm=get_crm()
        if not crm: raise RuntimeError("CRM not configured. Set CRM_PROVIDER plus provider credentials.")
        if not args.approve_crm_sync:
            crm_result={"status":"preview_only","message":"Approval required. Re-run with --approve-crm-sync.","records":len(crm_preview)}
        else:
            crm_result=await crm.sync(crm_preview)

    campaign=campaign_analytics(load_json(args.campaign_outcomes) or [])
    evaluation=evaluate_agent_run([r.model_dump() for r in results])
    approval_summary={"pending_records":sum(bool(r.approval_plan) for r in results),"external_actions_blocked_by_default":True} if args.approval_report else {}
    summary={"domains_requested":len(domains),
             "domains_completed":sum(r.status=="success" for r in results),
             "domains_partial":sum(r.status=="partial" for r in results),
             "domains_failed":sum(r.status=="failed" for r in results),
             "duplicates_detected":duplicate_count,
             "icp_enabled":bool(icp),"feedback_observations":learning["observations"],
             "crm_sync_requested":args.crm_sync}
    return RunOutput(run_id=uuid.uuid4().hex[:12],timestamp=datetime.now(timezone.utc).isoformat(),
                     summary=summary,companies=results,crm_preview=crm_preview,crm_sync=crm_result,feedback_learning=learning, campaign_analytics=campaign, agent_evaluation=evaluation)

def print_summary(output,path):
    print("\n"+"="*72+"\nLead Enrichment & Revenue Intelligence Agent\n"+"="*72)
    print(f"Run ID: {output.run_id}\nDomains: {output.summary['domains_requested']}")
    print(f"Successful: {output.summary['domains_completed']} | Partial: {output.summary['domains_partial']} | Failed: {output.summary['domains_failed']}")
    print(f"Duplicates: {output.summary['duplicates_detected']} | ICP: {output.summary['icp_enabled']} | Feedback observations: {output.summary['feedback_observations']}")
    for c in output.companies:
        print(f"\n[{c.status.upper()}] {c.domain} — {c.company_name}")
        print(f"  ICP: {c.icp_match_score:.1f} | Revenue priority: {c.lead_to_revenue_score:.1f} | Confidence: {c.confidence_score:.2f}")
        print(f"  Intent: {', '.join(x['type'] for x in c.buying_intent_signals) or 'none'}")
        print(f"  Expansion opportunities: {c.account_expansion.get('opportunities',0)}")
        if c.duplicate_of: print(f"  Duplicate of: {c.duplicate_of}")
    print(f"\nCRM preview records: {len(output.crm_preview)}")
    if output.crm_sync: print(f"CRM: {output.crm_sync.get('status',output.crm_sync.get('provider','done'))}")
    print(f"Output: {path}")

def main():
    args=parse_args()
    if args.approve_crm_sync and not args.crm_sync:
        print("ERROR: --approve-crm-sync requires --crm-sync",file=sys.stderr); sys.exit(2)
    try:
        output=asyncio.run(run_async(args)); path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(output.model_dump(),indent=2,default=str),encoding="utf-8"); print_summary(output,path)
    except KeyboardInterrupt: print("\nInterrupted."); sys.exit(130)
    except Exception as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        if args.debug: traceback.print_exc()
        sys.exit(1)
