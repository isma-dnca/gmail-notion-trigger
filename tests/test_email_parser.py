from pathlib import Path

from gmail_notion_trigger.email_parser import parse_email_file


SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples" / "emails"


def test_parse_new_company_email():
    parsed = parse_email_file(SAMPLES_DIR / "001-new-company.txt")

    assert parsed.sender_name == "Marie Dupont"
    assert parsed.sender_email == "marie@newco.ai"
    assert parsed.sender_domain == "newco.ai"
    assert parsed.recipients == ["deals@reflexion.capital"]
    assert parsed.date == "2026-07-03"
    assert parsed.subject == "Introduction - NewCo AI"
    assert "NewCo AI développe" in parsed.body_text
    assert parsed.links == ["https://newco.ai"]


def test_parse_existing_company_email():
    parsed = parse_email_file(SAMPLES_DIR / "002-existing-company.txt")

    assert parsed.sender_name == "Alex Martin"
    assert parsed.sender_email == "alex@docify.com"
    assert parsed.sender_domain == "docify.com"
    assert parsed.subject == "Docify - update and intro"
    assert parsed.links == ["https://www.docify.com"]


def test_parse_ambiguous_duplicate_email():
    parsed = parse_email_file(SAMPLES_DIR / "003-ambiguous-duplicate.txt")

    assert parsed.sender_name == "Samir Benali"
    assert parsed.sender_email == "samir@acmefinance.ai"
    assert parsed.sender_domain == "acmefinance.ai"
    assert parsed.subject == "Acme Finance - introduction"
    assert parsed.links == ["https://acmefinance.ai"]