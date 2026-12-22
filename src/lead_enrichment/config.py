from __future__ import annotations
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

@dataclass
class BrowserConfig:
    headless: bool = True
    timeout_ms: int = 30000
    viewport_width: int = 1280
    viewport_height: int = 800
    user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    max_pages_per_domain: int = 8
    max_domain_errors: int = 5
    rate_limit_delay_s: float = 0.5

@dataclass
class LLMConfig:
    provider: str = field(default_factory=lambda: os.getenv("LLM_PROVIDER", "mock").lower())
    openai_api_key: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_API_KEY"))
    openai_model: str = field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    openai_base_url: Optional[str] = field(default_factory=lambda: os.getenv("OPENAI_BASE_URL"))
    max_context_tokens: int = 12000
    max_output_tokens: int = 2000
    temperature: float = 0.1

@dataclass
class CostConfig:
    input_cost_per_1m: float = 0.15
    output_cost_per_1m: float = 0.60

@dataclass
class AppConfig:
    browser: BrowserConfig = field(default_factory=BrowserConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    cost: CostConfig = field(default_factory=CostConfig)
    max_concurrent_domains: int = 3
    freshness_days: int = 30
    crm_requires_approval: bool = True
    output_dir: Path = field(default_factory=lambda: Path("outputs"))
    mock_mode: bool = False
