from pathlib import Path

from gmail_notion_trigger.company_extractor import extract_company_candidate
from gmail_notion_trigger.duplicate_detector import detect_duplicate
from gmail_notion_trigger.email_parser import parse_email_file


SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples" / "emails"


def _candidate(sample_name: str):
    parsed = parse_email_file(SAMPLES_DIR / sample_name)
    return extract_company_candidate(parsed)


def test_detect_no_duplicate_for_new_company():
    candidate = _candidate("001-new-company.txt")

    existing_companies = [
        {
            "page_id": "page_docify",
            "company_name": "Docify",
            "url": "https://www.docify.com",
        }
    ]

    result = detect_duplicate(candidate, existing_companies)

    assert result.status == "no_match"
    assert result.recommended_action == "create"
    assert result.matches == []


def test_detect_strong_duplicate_by_domain():
    candidate = _candidate("002-existing-company.txt")

    existing_companies = [
        {
            "page_id": "page_docify",
            "company_name": "Docify",
            "url": "https://docify.com",
        }
    ]

    result = detect_duplicate(candidate, existing_companies)

    assert result.status == "strong_match"
    assert result.recommended_action == "update"
    assert len(result.matches) == 1
    assert result.matches[0].company_name == "Docify"
    assert result.matches[0].match_reason == "same_domain"


def test_detect_possible_duplicate_by_name_similarity():
    candidate = _candidate("003-ambiguous-duplicate.txt")

    existing_companies = [
        {
            "page_id": "page_acme",
            "company_name": "Acme",
            "url": "https://acme.com",
        }
    ]

    result = detect_duplicate(candidate, existing_companies)

    assert result.status == "possible_match"
    assert result.recommended_action == "human_review"
    assert len(result.matches) == 1
    assert result.matches[0].company_name == "Acme"
    assert result.matches[0].confidence == "medium"