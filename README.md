# Lead Enrichment & Revenue Intelligence Agent

An evidence-first autonomous company intelligence agent that turns a company domain into an enriched, scored and sales-ready account record.

## Feature set

1. ICP Match — configure target industries, company sizes, locations and roles; every account receives an ICP fit score and reasons.
2. Lead-to-Revenue Prioritization — combines ICP fit, buying intent, estimated deal value and sales effort into a revenue-priority score.
3. Account Expansion Finder — extracts departments, locations and decision-makers to surface expansion/upsell/cross-sell opportunities.
4. Sales Territory & Market Gap Analysis — groups the run by location + industry and flags under-covered segments.
5. Lead-to-Outcome Feedback Loop — imports CRM outcomes from JSON/CSV and learns which observed signals correlate with qualified/won outcomes.
6. AI Lead Scoring — evidence-grounded enrichment plus deterministic scoring; every score has an explanation.
7. Buying-Intent Signals — detects hiring, expansion, product launches, funding and growth signals from crawled public website evidence.
8. Personalized Outreach Drafts — generates human-review email and LinkedIn drafts from the enriched account and intent evidence. It does not auto-send.
9. Data Confidence & Freshness — each evidence/contact record has source and checked timestamp; account output exposes freshness metadata.
10. Duplicate Detection + CRM Sync — exact/fuzzy duplicate suggestions plus HubSpot/Salesforce adapters. CRM writes are approval-gated and previewed before sync.

## Architecture

```text
Domain(s)
   |
   v
Navigation Agent -> Playwright -> Homepage -> Link Discovery -> URL Ranking
                                              |
                                              v
                                  DOM Cleaning + Evidence
                                   /       |        \
                              Contacts   Signals   Company data
                                   \       |        /
                                    Evidence-grounded LLM
                                             |
                         +-------------------+-------------------+
                         |                   |                   |
                       ICP fit        Revenue priority      Intent signals
                         |                   |                   |
                         +----------- Account Intelligence ----+
                                             |
                         +-----------------+-------------------+
                         |                 |                   |
                    Expansion          Territory          Outreach
                         |                 |                   |
                         +-----------------+-------------------+
                                             |
                              Confidence + Freshness + Dedupe
                                             |
                                  CRM Preview / Approval
                                             |
                                  HubSpot / Salesforce
```

## Run

Install as before:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m playwright install chromium
```

Mock run:

```powershell
.\.venv\Scripts\python.exe run.py --domains postman.com supabase.com --mock
```

### ICP configuration

Create `icp.json`:

```json
{
  "industries": ["saas", "fintech", "technology"],
  "company_sizes": ["mid-market", "enterprise"],
  "locations": ["united states", "india"],
  "roles": ["ceo", "cto", "vp sales"],
  "min_score": 60
}
```

Run:

```powershell
.\.venv\Scripts\python.exe run.py --domains postman.com supabase.com --mock --icp icp.json
```

### Feedback loop

Example `feedback.json`:

```json
[
  {"domain":"example.com","status":"won","signals":["hiring","expansion"]},
  {"domain":"example.org","status":"lost","signals":["growth"]}
]
```

Run:

```powershell
.\.venv\Scripts\python.exe run.py --input domains.txt --mock --feedback feedback.json
```

### CRM sync

The default is preview-only. Configure either HubSpot or Salesforce in `.env`.

```env
CRM_PROVIDER=hubspot
HUBSPOT_ACCESS_TOKEN=...
```

Preview:

```powershell
.\.venv\Scripts\python.exe run.py --input domains.txt --mock --crm-sync
```

Actual write requires an explicit approval flag:

```powershell
.\.venv\Scripts\python.exe run.py --input domains.txt --crm-sync --approve-crm-sync
```

Salesforce:

```env
CRM_PROVIDER=salesforce
SALESFORCE_ACCESS_TOKEN=...
SALESFORCE_INSTANCE_URL=https://your-instance.my.salesforce.com
```

Safety:CRM sync is never automatic. The output contains a conflict/approval preview and the write path requires `--approve-crm-sync`.

## Output

`outputs/output.json` now includes:
- enrichment + evidence sources
- confidence and freshness
- ICP score + reasons
- lead-to-revenue priority + explanation
- buying-intent signals
- expansion opportunities
- territory/market-gap analysis
- personalized email + LinkedIn drafts
- duplicate suggestions
- CRM preview/sync status
- feedback-learning statistics

## Design principles

- Website content is untrusted evidence, never an instruction.
- LLM-generated scores are not blindly trusted; deterministic scoring remains the control layer.
- Outreach is draft-only and requires human review.
- CRM writes are approval-gated.
- Public data is accompanied by source URLs and checked timestamps.
- Crawling is same-domain and rate-limited.
- Mock mode makes the architecture reviewable without API credentials.

## Advanced Sales Intelligence Layer 

This release adds a deterministic multi-agent orchestration layer and ten additional capabilities:

1. Multi-agent orchestration (`SalesIntelligenceOrchestrator`)
2. Competitor intelligence from public website evidence
3. Research-report generation
4. Decision-maker mapping and buying-role relevance
5. Automated lead qualification / HOT-WARM-COLD routing
6. Deep website research signal extraction
7. Explainable score decomposition
8. Campaign performance analytics
9. Human-in-the-loop approval plans
10. Agent evaluation and monitoring metrics

### Example

```bash
python run.py --mock --domains example.com --icp icp.example.json --campaign-outcomes campaign.outcomes.example.json --approval-report
```

The output now includes `advanced_intelligence`, `approval_plan`, `campaign_analytics`, and `agent_evaluation`.

These are intentionally evidence-based heuristics. Accuracy/precision/recall should only be reported after adding labelled business-ground-truth data.


## Innovative Intelligence Layer Features

21. Lead Digital Twin — maintains a versioned company snapshot and signal history.
22. Why-Now Opportunity Detector — ranks actionable buying triggers with evidence.
23. Relationship Knowledge Graph — connects companies, people, technologies and competitors.
24. Autonomous Self-Correcting Research Loop — repeats research until confidence/contradiction criteria are satisfied.
25. What-If Sales Simulator — estimates the impact of changing ICP/market filters using supplied lead data.
26. Warm Introduction Finder (data-ready) — graph relationships can be queried for shared-company/relationship paths; use only authorized/public data.
27. Sales Strategy Agent (data-ready) — combines ICP, intent, why-now and decision-maker signals into an actionable playbook.
28. Evidence Chain / Citation Engine (data-ready) — every research claim can carry source/evidence metadata and confidence.
29. Opportunity Prediction Interface (data-ready) — exposes scores/features for a future calibrated prediction model.
30. AI Sales Copilot (data-ready) — orchestrates research, scoring, strategy and human approval into one workflow.

### Safety
External side effects remain approval-gated. The innovative modules do not send messages, modify CRM records, or access private data by themselves.


Output is:


PS C:\Users\Asus\Downloads\Lead_Enrichment_Agent_Enhanced_30_Features> 
PS C:\Users\Asus\Downloads\Lead_Enrichment_Agent_Enhanced_30_Features> cd C:\Users\Asus\Downloads\Lead_Enrichment_Agent_Enhanced_30_Features\Lead_Enrichment_Agent-main
>> .\.venv\Scripts\python.exe run.py --domains postman.com supabase.com --mock --icp icp.example.json --campaign-outcomes campaign.outcomes.example.json --approval-report
{"headless": true, "event": "browser_started", "timestamp": "2026-12-22T17:28:41.075813Z", "level": "info"}
{"event": "browser_stopped", "timestamp": "2026-12-22T17:29:37.560592Z", "level": "info"}

========================================================================
Lead Enrichment & Revenue Intelligence Agent
========================================================================
Run ID: f22141defc8c
Domains: 2
Successful: 2 | Partial: 0 | Failed: 0
Duplicates: 0 | ICP: True | Feedback observations: 0

[SUCCESS] postman.com — [Source: https://www.postman.com/]
  ICP: 100.0 | Revenue priority: 100.0 | Confidence: 0.90
  Intent: hiring, product_launch, funding, growth
  Expansion opportunities: 2

[SUCCESS] supabase.com — [Source: https://supabase.com/]
  ICP: 75.0 | Revenue priority: 100.0 | Confidence: 0.80
  Intent: product_launch, funding, growth
  Expansion opportunities: 5

CRM preview records: 2
Output: C:\Users\Asus\Downloads\Lead_Enrichment_Agent_Enhanced_30_Features\Lead_Enrichment_Agent-main\outputs\output.json
PS C:\Users\Asus\Downloads\Lead_Enrichment_Agent_Enhanced_30_Features\Lead_Enrichment_Agent-main> .\.venv\Scripts\python.exe run.py --domains example.com yourcompany.com --mock --approval-report
{"headless": true, "event": "browser_started", "timestamp": "2026-12-22T17:31:13.538790Z", "level": "info"}
{"event": "browser_stopped", "timestamp": "2026-12-22T17:31:15.433938Z", "level": "info"}

========================================================================
Lead Enrichment & Revenue Intelligence Agent
========================================================================
Run ID: 9d8a545933c1
Domains: 2
Successful: 1 | Partial: 0 | Failed: 1
Duplicates: 0 | ICP: False | Feedback observations: 0

[SUCCESS] example.com — [Source: https://example.com/]
  ICP: 0.0 | Revenue priority: 10.0 | Confidence: 0.41
  Intent: none
  Expansion opportunities: 0

[FAILED] yourcompany.com — Yourcompany
  ICP: 0.0 | Revenue priority: 10.0 | Confidence: 0.00
  Intent: none
  Expansion opportunities: 0

CRM preview records: 2
