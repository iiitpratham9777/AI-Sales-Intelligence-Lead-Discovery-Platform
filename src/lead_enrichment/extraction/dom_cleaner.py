from __future__ import annotations
from bs4 import BeautifulSoup

REMOVE_TAGS = {
    "script", "style", "svg", "noscript", "iframe",
    "nav", "footer", "header", "form",
}
REMOVE_CLASS_PATTERNS = [
    "cookie", "consent", "banner", "popup", "modal",
    "sidebar", "widget", "social", "share", "advert",
    "tracking", "analytics",
]

def clean_html(html: str) -> BeautifulSoup:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup.find_all(REMOVE_TAGS):
        tag.decompose()
    for element in soup.find_all(attrs={"class": True}):
        # Removing a matching parent also detaches its descendants. BeautifulSoup
        # clears their attrs, but they can still be present in this result list.
        if element.attrs is None:
            continue
        classes = " ".join(element.get("class") or []).lower()
        if any(pattern in classes for pattern in REMOVE_CLASS_PATTERNS):
            element.decompose()
    return soup

def extract_meaningful_text(soup: BeautifulSoup) -> str:
    lines: list[str] = []
    for element in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th"]):
        text = " ".join(element.get_text(" ", strip=True).split())
        if len(text) < 10:
            continue
        if element.name == "h1":
            lines.append(f"# {text}")
        elif element.name == "h2":
            lines.append(f"## {text}")
        elif element.name == "h3":
            lines.append(f"### {text}")
        elif element.name == "h4":
            lines.append(f"#### {text}")
        elif element.name == "li":
            lines.append(f"- {text}")
        else:
            lines.append(text)
    return "\n".join(lines)
