from pathlib import Path

from gmail_notion_trigger.company_extractor import extract_company_candidate
from gmail_notion_trigger.email_parser import parse_email_file


SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples" / "emails"


def test_extract_new_company_candidate():
    parsed = parse_email_file(SAMPLES_DIR / "001-new-company.txt")
    candidate = extract_company_candidate(parsed)

    assert candidate.company_name.value == "NewCo AI"
    assert candidate.company_name.confidence == "high"
    assert candidate.website_url.value == "https://newco.ai"
    assert candidate.domain.value == "newco.ai"
    assert candidate.activity.value is not None
    assert "plateforme SaaS" in candidate.activity.value
    assert candidate.arr_m_eur.value == 2.4
    assert candidate.arr_range_m_eur.value == "2 - 5"
    assert candidate.growth_yoy_percent.value == 85.0


def test_extract_existing_company_candidate():
    parsed = parse_email_file(SAMPLES_DIR / "002-existing-company.txt")
    candidate = extract_company_candidate(parsed)

    assert candidate.company_name.value == "Docify"
    assert candidate.website_url.value == "https://www.docify.com"
    assert candidate.domain.value == "docify.com"
    assert candidate.activity.value is not None
    assert "documents" in candidate.activity.value.lower()
    assert candidate.arr_m_eur.value is None
    assert candidate.growth_yoy_percent.value is None


def test_extract_ambiguous_company_candidate():
    parsed = parse_email_file(SAMPLES_DIR / "003-ambiguous-duplicate.txt")
    candidate = extract_company_candidate(parsed)

    assert candidate.company_name.value == "Acme Finance"
    assert candidate.website_url.value == "https://acmefinance.ai"
    assert candidate.domain.value == "acmefinance.ai"
    assert candidate.activity.value is not None
    assert "analyse financière" in candidate.activity.value