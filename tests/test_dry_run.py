from pathlib import Path

from gmail_notion_trigger.company_extractor import extract_company_candidate
from gmail_notion_trigger.dry_run import build_dry_run
from gmail_notion_trigger.duplicate_detector import detect_duplicate
from gmail_notion_trigger.email_parser import parse_email_file


SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples" / "emails"


def _candidate(sample_name: str):
    parsed = parse_email_file(SAMPLES_DIR / sample_name)
    return extract_company_candidate(parsed)


def test_dry_run_for_new_company_create_candidate():
    candidate = _candidate("001-new-company.txt")
    duplicate_check = detect_duplicate(candidate, existing_companies=[])

    result = build_dry_run(candidate, duplicate_check)

    assert result.write_enabled is False
    assert result.operation == "create"
    assert result.target_database == "DB Sociétés"
    assert result.safe_to_write["Nom"] == "NewCo AI"
    assert result.safe_to_write["URL"] == "https://newco.ai"
    assert "Quick Update" in result.safe_to_write
    assert result.suggested_only["ARR (m€)"] == 2.4
    assert result.suggested_only["ARR Range (m€)"] == "2 - 5"
    assert result.suggested_only["Croissance YoY (%)"] == 85.0
    assert "Dealflow" in result.blocked_fields
    assert any("WRITE_ENABLED=false" in note for note in result.notes)


def test_dry_run_for_existing_company_update_candidate():
    candidate = _candidate("002-existing-company.txt")
    duplicate_check = detect_duplicate(
        candidate,
        existing_companies=[
            {
                "page_id": "page_docify",
                "company_name": "Docify",
                "url": "https://docify.com",
            }
        ],
    )

    result = build_dry_run(candidate, duplicate_check)

    assert result.operation == "update"
    assert result.duplicate_check.status == "strong_match"
    assert result.duplicate_check.matches[0].page_id == "page_docify"
    assert any("Strong duplicate" in note for note in result.notes)


def test_dry_run_for_ambiguous_duplicate_requires_human_review():
    candidate = _candidate("003-ambiguous-duplicate.txt")
    duplicate_check = detect_duplicate(
        candidate,
        existing_companies=[
            {
                "page_id": "page_acme",
                "company_name": "Acme",
                "url": "https://acme.com",
            }
        ],
    )

    result = build_dry_run(candidate, duplicate_check)

    assert result.operation == "human_review"
    assert result.duplicate_check.status == "possible_match"
    assert any("human review required" in note.lower() for note in result.notes)