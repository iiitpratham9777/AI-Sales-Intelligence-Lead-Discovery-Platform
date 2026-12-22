from lead_enrichment.extraction.contact_extractor import extract_emails

def test_extracts_valid_emails():
    text = "Contact sales@example.com or support@company.co.uk"
    emails = extract_emails(text)
    assert "sales@example.com" in emails
    assert "support@company.co.uk" in emails

def test_excludes_noreply():
    assert extract_emails("noreply@example.com is automated") == set()
