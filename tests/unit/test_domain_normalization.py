import pytest
from lead_enrichment.pipeline.enrichment import normalize_domain

@pytest.mark.parametrize("raw, expected", [
    ("example.com", "example.com"),
    ("https://example.com", "example.com"),
    ("http://www.example.com/", "example.com"),
    ("WWW.EXAMPLE.COM", "example.com"),
    ("https://example.com/about", "example.com"),
])
def test_normalize_domain(raw, expected):
    assert normalize_domain(raw) == expected

def test_invalid_domain():
    with pytest.raises(ValueError):
        normalize_domain("notadomain")
