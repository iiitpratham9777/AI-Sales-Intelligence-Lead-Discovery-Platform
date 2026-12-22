from __future__ import annotations
from urllib.parse import urlparse

POSITIVE_PATTERNS = [
    ("about", 10), ("company", 10), ("team", 10), ("leadership", 9),
    ("founder", 9), ("people", 8), ("contact", 8), ("pricing", 7),
    ("product", 6), ("solution", 6), ("platform", 5), ("customer", 5),
    ("industry", 4), ("career", 3),
]
NEGATIVE_PATTERNS = [
    ("blog", -8), ("docs", -7), ("legal", -8), ("privacy", -8),
    ("terms", -8), ("login", -8), ("signup", -8), ("sign-up", -8),
    ("register", -8), ("cookie", -8),
]
EXCLUDED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".pdf", ".zip",
    ".tar", ".gz", ".js", ".css", ".woff", ".woff2", ".ttf", ".mp4", ".mp3",
}

def score_url(url: str) -> int:
    parsed = urlparse(url)
    path = (parsed.path or "/").lower()
    combined = path + "?" + (parsed.query or "").lower()
    if any(path.endswith(ext) for ext in EXCLUDED_EXTENSIONS):
        return -100
    score = sum(weight for pattern, weight in POSITIVE_PATTERNS if pattern in combined)
    score += sum(weight for pattern, weight in NEGATIVE_PATTERNS if pattern in combined)
    return score

def rank_urls(urls: list[str], max_pages: int = 8) -> list[str]:
    homepage = []
    rest = []
    for url in urls:
        parsed = urlparse(url)
        if parsed.path in ("", "/") and not parsed.query:
            homepage.append(url)
        else:
            rest.append(url)
    rest.sort(key=lambda u: (-score_url(u), u))
    ordered = homepage[:1] + [u for u in rest if score_url(u) > -50]
    return ordered[:max_pages]
