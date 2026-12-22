from __future__ import annotations
import re

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
LINKEDIN_PATTERN = re.compile(
    r"https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?",
)
EXCLUDED_PREFIXES = {"noreply", "no-reply", "donotreply", "privacy", "abuse"}

def extract_emails(text: str) -> set[str]:
    result = set()
    for email in EMAIL_PATTERN.findall(text):
        email = email.lower().strip()
        if email.split("@")[0] not in EXCLUDED_PREFIXES:
            result.add(email)
    return result

def extract_linkedin_urls(html: str) -> set[str]:
    return {url.rstrip("/") for url in LINKEDIN_PATTERN.findall(html)}
