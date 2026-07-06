import argparse
from pathlib import Path

from gmail_notion_trigger.workflow import run_workflow


def main() -> None:
    parser = argparse.ArgumentParser(description="Run readable P1 dry-run demo.")
    parser.add_argument("email_path", help="Path to a sample email .txt file")
    args = parser.parse_args()

    result = run_workflow(Path(args.email_path))
    print(format_demo_summary(result))


def format_demo_summary(result: dict) -> str:
    parsed = result["parsed_email"]
    candidate = result["company_candidate"]
    duplicate = result["duplicate_check"]
    dry_run = result["dry_run"]

    safe_fields = ", ".join(dry_run["safe_to_write"].keys()) or "none"
    suggested_fields = ", ".join(dry_run["suggested_only"].keys()) or "none"
    blocked_fields = ", ".join(dry_run["blocked_fields"]) or "none"

    matches = duplicate["matches"]
    if matches:
        match_lines = "\n".join(
            f"  - {match['company_name']} ({match['match_reason']}, confidence={match['confidence']})"
            for match in matches
        )
    else:
        match_lines = "  - none"

    return f"""P1 DRY RUN - Gmail to Notion Societes

Input email:
- File: {parsed["source_file"]}
- Sender: {parsed["sender_email"]}
- Subject: {parsed["subject"]}
- Date: {parsed["date"]}

Extracted company:
- Name: {_value(candidate["company_name"])}
- Website: {_value(candidate["website_url"])}
- Domain: {_value(candidate["domain"])}
- Activity: {_value(candidate["activity"])}
- ARR mEUR: {_value(candidate["arr_m_eur"])}
- ARR range mEUR: {_value(candidate["arr_range_m_eur"])}
- Growth YoY percent: {_value(candidate["growth_yoy_percent"])}

Duplicate check:
- Status: {duplicate["status"]}
- Recommended action: {duplicate["recommended_action"]}
- Explanation: {duplicate["explanation"]}
- Matches:
{match_lines}

Planned Notion action:
- Target database: DB Societes
- Operation: {dry_run["operation"]}
- Write enabled: {str(dry_run["write_enabled"]).lower()}
- Safe-to-write fields: {safe_fields}
- Suggested-only fields: {suggested_fields}
- Blocked fields: {blocked_fields}

Safety notes:
{_format_notes(dry_run["notes"])}
"""


def _value(field: dict) -> object:
    value = field.get("value")
    if value is None:
        return "not found"
    return value


def _format_notes(notes: list[str]) -> str:
    return "\n".join(f"- {note}" for note in notes)


if __name__ == "__main__":
    main()