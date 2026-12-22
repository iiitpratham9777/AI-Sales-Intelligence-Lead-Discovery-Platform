from __future__ import annotations
from dataclasses import dataclass, field

@dataclass
class NavigationAgent:
    domain: str
    max_pages: int = 8
    max_errors: int = 5
    visited: list[str] = field(default_factory=list)
    error_count: int = 0

    def record_visit(self, url: str) -> None:
        if url not in self.visited:
            self.visited.append(url)

    def record_error(self) -> None:
        self.error_count += 1

    def should_stop(self) -> bool:
        return self.error_count >= self.max_errors or len(self.visited) >= self.max_pages
