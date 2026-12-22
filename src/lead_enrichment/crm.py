from __future__ import annotations
import os, httpx
from typing import Any

class CRMError(RuntimeError): pass

class CRMAdapter:
    async def preview(self, records:list[dict[str,Any]]) -> list[dict[str,Any]]: return records
    async def sync(self, records:list[dict[str,Any]]) -> dict[str,Any]: raise NotImplementedError

class HubSpotCRM(CRMAdapter):
    def __init__(self, token:str): self.token=token
    async def sync(self, records):
        url="https://api.hubapi.com/crm/v3/objects/companies/batch/create"
        payload={"inputs":[{"properties":{"name":r.get("company_name") or r.get("domain"),"domain":r.get("domain"),"description":r.get("overview",""),"lead_score":str(r.get("lead_to_revenue_score",0))}} for r in records]}
        async with httpx.AsyncClient(timeout=30) as c:
            resp=await c.post(url,headers={"Authorization":f"Bearer {self.token}","Content-Type":"application/json"},json=payload)
            if resp.status_code>=400: raise CRMError(f"HubSpot sync failed: {resp.status_code} {resp.text[:300]}")
            return {"provider":"hubspot","synced":len(records),"response":resp.json()}

class SalesforceCRM(CRMAdapter):
    def __init__(self, token:str, instance_url:str): self.token=token; self.instance_url=instance_url.rstrip("/")
    async def sync(self, records):
        results=[]
        async with httpx.AsyncClient(timeout=30) as c:
            for r in records:
                payload={"Name":r.get("company_name") or r.get("domain"),"Website":f"https://{r.get('domain')}","Description":r.get("overview","")}
                resp=await c.post(f"{self.instance_url}/services/data/v60.0/sobjects/Account",headers={"Authorization":f"Bearer {self.token}","Content-Type":"application/json"},json=payload)
                if resp.status_code>=400: raise CRMError(f"Salesforce sync failed: {resp.status_code} {resp.text[:300]}")
                results.append(resp.json())
        return {"provider":"salesforce","synced":len(results),"response":results}

def get_crm() -> CRMAdapter|None:
    provider=os.getenv("CRM_PROVIDER","").lower()
    if provider=="hubspot" and os.getenv("HUBSPOT_ACCESS_TOKEN"): return HubSpotCRM(os.getenv("HUBSPOT_ACCESS_TOKEN"))
    if provider=="salesforce" and os.getenv("SALESFORCE_ACCESS_TOKEN") and os.getenv("SALESFORCE_INSTANCE_URL"):
        return SalesforceCRM(os.getenv("SALESFORCE_ACCESS_TOKEN"),os.getenv("SALESFORCE_INSTANCE_URL"))
    return None
