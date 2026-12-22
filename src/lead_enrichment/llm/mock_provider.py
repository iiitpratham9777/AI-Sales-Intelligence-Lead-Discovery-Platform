from __future__ import annotations
import json
import re
from typing import Optional
from lead_enrichment.llm.base import LLMProvider, LLMResponse
from lead_enrichment.schemas.company import LeadEnrichment

class MockLLMProvider(LLMProvider):
    async def extract_lead(self, domain: str, evidence_text: str, schema_hint: str):
        company_name = self._guess_company_name(domain, evidence_text)
        overview = self._extract_snippet(evidence_text, 300)
        emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", evidence_text)
        contact_points = [
            {"email": e.lower(), "type": "general", "source_url": f"https://{domain}"}
            for e in list(dict.fromkeys(emails))[:5]
        ]
        leadership = []
        patterns = re.findall(
            r"([A-Z][a-z]+ [A-Z][a-z]+)[,\s\-–]+(CEO|CTO|CFO|Founder|VP|Director)",
            evidence_text,
        )
        for name, role in patterns[:5]:
            leadership.append({
                "name": name, "role": role, "source_url": f"https://{domain}"
            })

        data = {
            "domain": domain,
            "company_name": company_name,
            "overview": overview or f"{company_name} is a technology company.",
            "target_audience": "Businesses and developers",
            "industry": "Technology",
            "company_size": "unknown",
            "locations": [],
            "departments": [],
            "contact_points": contact_points,
            "leadership": leadership,
            "confidence_score": 0.75 if overview else 0.4,
            "confidence_reason": "Mock extraction based on available website text",
            "sources": [f"https://{domain}"],
        }
        try:
            parsed = LeadEnrichment.model_validate(data)
        except Exception:
            parsed = None

        raw = json.dumps(data)
        return (
            LLMResponse(
                content=raw,
                prompt_tokens=max(1, len(evidence_text) // 4),
                completion_tokens=max(1, len(raw) // 4),
                model="mock",
                estimated=True,
            ),
            parsed,
        )

    @staticmethod
    def _guess_company_name(domain: str, text: str) -> str:
        for line in text.splitlines()[:30]:
            line = line.strip("# ").strip()
            if 2 < len(line) < 60 and not line.startswith(("http", "www.")):
                return line
        return domain.split(".")[0].replace("-", " ").title()

    @staticmethod
    def _extract_snippet(text: str, max_len: int) -> str:
        cleaned = re.sub(r"\s+", " ", text).strip()
        return cleaned[:max_len] if len(cleaned) > 20 else ""
