import argparse
import json
from dataclasses import asdict
from pathlib import Path

from gmail_notion_trigger.company_extractor import extract_company_candidate
from gmail_notion_trigger.dry_run import build_dry_run
from gmail_notion_trigger.duplicate_detector import detect_duplicate
from gmail_notion_trigger.email_parser import parse_email_file


FAKE_EXISTING_COMPANIES = [
    {
        "page_id": "page_docify",
        "company_name": "Docify",
        "url": "https://docify.com",
    },
    {
        "page_id": "page_acme",
        "company_name": "Acme",
        "url": "https://acme.com",
    },
]


def run_workflow(email_path: str | Path) -> dict:
    parsed_email = parse_email_file(email_path)
    candidate = extract_company_candidate(parsed_email)
    duplicate_check = detect_duplicate(candidate, FAKE_EXISTING_COMPANIES)
    dry_run = build_dry_run(candidate, duplicate_check, write_enabled=False)

    return {
        "parsed_email": asdict(parsed_email),
        "company_candidate": asdict(candidate),
        "duplicate_check": asdict(duplicate_check),
        "dry_run": asdict(dry_run),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Gmail -> Notion P1 dry-run workflow.")
    parser.add_argument("email_path", help="Path to a sample email .txt file")
    args = parser.parse_args()

    result = run_workflow(args.email_path)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()