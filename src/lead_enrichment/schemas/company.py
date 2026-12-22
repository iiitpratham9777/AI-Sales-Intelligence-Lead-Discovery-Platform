from __future__ import annotations
from typing import Literal, Optional, Any
from pydantic import BaseModel, Field, field_validator

class ContactPoint(BaseModel):
    email: str
    type: Literal["sales","support","contact","general","other"]
    source_url: str
    checked_at: Optional[str]=None
    confidence: float=Field(default=0.8,ge=0,le=1)
    @field_validator("email")
    @classmethod
    def validate_email(cls,v:str)->str:
        v=v.lower().strip()
        if "@" not in v or "." not in v.split("@")[-1]: raise ValueError(f"Invalid email: {v}")
        return v

class TeamMember(BaseModel):
    name: str
    role: Optional[str]=None
    linkedin_url: Optional[str]=None
    source_url: str
    checked_at: Optional[str]=None
    confidence: float=Field(default=0.8,ge=0,le=1)

class Evidence(BaseModel):
    source_url: str
    page_title: str=""
    section: str=""
    text: str
    evidence_type: str="page_content"
    checked_at: Optional[str]=None

class LeadEnrichment(BaseModel):
    domain: str
    company_name: Optional[str]=None
    overview: str=""
    target_audience: Optional[str]=None
    contact_points: list[ContactPoint]=Field(default_factory=list)
    leadership: list[TeamMember]=Field(default_factory=list)
    confidence_score: float=Field(ge=0,le=1,default=0)
    confidence_reason: str=""
    sources: list[str]=Field(default_factory=list)
    evidence: list[Evidence]=Field(default_factory=list)
    industry: Optional[str]=None
    company_size: Optional[str]=None
    locations: list[str]=Field(default_factory=list)
    departments: list[str]=Field(default_factory=list)

class CompanyResult(BaseModel):
    domain: str
    status: Literal["success","partial","failed"]
    company_name: Optional[str]=None
    overview: str=""
    target_audience: Optional[str]=None
    contact_points: list[ContactPoint]=Field(default_factory=list)
    leadership: list[TeamMember]=Field(default_factory=list)
    confidence_score: float=Field(ge=0,le=1,default=0)
    confidence_reason: str=""
    sources: list[str]=Field(default_factory=list)
    metrics: dict[str,Any]=Field(default_factory=dict)
    errors: list[str]=Field(default_factory=list)
    industry: Optional[str]=None
    company_size: Optional[str]=None
    locations: list[str]=Field(default_factory=list)
    departments: list[str]=Field(default_factory=list)
    icp_match_score: float=0
    icp_reasons: list[str]=Field(default_factory=list)
    lead_to_revenue_score: float=0
    lead_to_revenue_reason: str=""
    buying_intent_signals: list[dict[str,str]]=Field(default_factory=list)
    account_expansion: dict[str,Any]=Field(default_factory=dict)
    territory: dict[str,Any]=Field(default_factory=dict)
    outreach_drafts: dict[str,str]=Field(default_factory=dict)
    data_freshness: dict[str,Any]=Field(default_factory=dict)
    duplicate_of: Optional[str]=None
    advanced_intelligence: dict[str,Any]=Field(default_factory=dict)
    approval_plan: dict[str,Any]=Field(default_factory=dict)

class RunOutput(BaseModel):
    run_id: str
    timestamp: str
    summary: dict
    companies: list[CompanyResult]
    crm_preview: list[dict[str,Any]]=Field(default_factory=list)
    crm_sync: Optional[dict[str,Any]]=None
    feedback_learning: dict[str,Any]=Field(default_factory=dict)
    campaign_analytics: dict[str,Any]=Field(default_factory=dict)
    agent_evaluation: dict[str,Any]=Field(default_factory=dict)
