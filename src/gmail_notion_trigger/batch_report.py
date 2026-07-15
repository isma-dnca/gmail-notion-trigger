import argparse
from pathlib import Path

from gmail_notion_trigger.demo_summary import format_demo_summary
from gmail_notion_trigger.workflow import run_workflow


def collect_email_paths(input_path: str | Path) -> list[Path]:
    path = Path(input_path)

    if path.is_file():
        return [path]

    if path.is_dir():
        return sorted(p for p in path.glob("*.txt") if p.is_file())

    raise FileNotFoundError(f"Input path does not exist: {path}")


def build_batch_report(input_path: str | Path) -> str:
    email_paths = collect_email_paths(input_path)
    if not email_paths:
        return "# P1 Batch Dry-Run Report\n\nNo .txt email samples found.\n"

    results = [(path, run_workflow(path)) for path in email_paths]

    lines = [
        "# P1 Batch Dry-Run Report",
        "",
        "Scope: Gmail email samples -> Notion DB Societes dry-run.",
        "Write mode: disabled.",
        "",
        "## Summary",
        "",
        f"- Emails processed: {len(results)}",
    ]

    operation_counts = _operation_counts(result for _, result in results)
    for operation in ("create", "update", "human_review", "skip"):
        count = operation_counts.get(operation, 0)
        if count:
            lines.append(f"- {operation}: {count}")

    lines.extend(["", "## Email Results", ""])

    for path, result in results:
        parsed = result["parsed_email"]
        dry_run = result["dry_run"]
        duplicate = result["duplicate_check"]
        candidate = result["company_candidate"]

        lines.extend(
            [
                f"### {path.name}",
                "",
                f"- Subject: {parsed['subject']}",
                f"- Sender: {parsed['sender_email']}",
                f"- Extracted company: {_field_value(candidate['company_name'])}",
                f"- Domain: {_field_value(candidate['domain'])}",
                f"- Operation: {dry_run['operation']}",
                f"- Duplicate status: {duplicate['status']}",
                f"- Explanation: {duplicate['explanation']}",
                "",
                "<details>",
                "<summary>Full dry-run detail</summary>",
                "",
                "```text",
                format_demo_summary(result).strip(),
                "```",
                "",
                "</details>",
                "",
            ]
        )

    lines.extend(
        [
            "## Safety",
            "",
            "- No Notion write is performed.",
            "- Dealflow remains read-only for P1.",
            "- Human review is required for possible duplicates.",
            "",
        ]
    )

    return "\n".join(lines)


def _operation_counts(results: object) -> dict[str, int]:
    counts: dict[str, int] = {}
    for result in results:
        operation = result["dry_run"]["operation"]
        counts[operation] = counts.get(operation, 0) + 1
    return counts


def _field_value(field: dict) -> object:
    return field.get("value") or "not found"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a P1 batch dry-run report.")
    parser.add_argument("input_path", help="Email sample .txt file or folder")
    parser.add_argument(
        "--output",
        "-o",
        help="Optional markdown output file. Prints to stdout when omitted.",
    )
    args = parser.parse_args()

    report = build_batch_report(args.input_path)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report, encoding="utf-8")
    else:
        print(report)


if __name__ == "__main__":
    main()
