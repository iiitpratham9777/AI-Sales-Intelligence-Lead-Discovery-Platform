from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from lead_enrichment.schemas.company import LeadEnrichment

@dataclass
class LLMResponse:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""
    estimated: bool = True

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

class LLMProvider(ABC):
    @abstractmethod
    async def extract_lead(
        self, domain: str, evidence_text: str, schema_hint: str
    ) -> tuple[LLMResponse, Optional[LeadEnrichment]]:
        ...
