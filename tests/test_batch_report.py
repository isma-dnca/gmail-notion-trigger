from pathlib import Path

from gmail_notion_trigger.batch_report import build_batch_report, collect_email_paths


SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples" / "emails"


def test_collect_email_paths_from_single_file():
    sample = SAMPLES_DIR / "001-new-company.txt"

    paths = collect_email_paths(sample)

    assert paths == [sample]


def test_collect_email_paths_from_directory_ignores_non_txt(tmp_path):
    first = tmp_path / "b.txt"
    second = tmp_path / "a.txt"
    ignored = tmp_path / "notes.md"
    first.write_text("Subject: B\n\nBody", encoding="utf-8")
    second.write_text("Subject: A\n\nBody", encoding="utf-8")
    ignored.write_text("not an email sample", encoding="utf-8")

    paths = collect_email_paths(tmp_path)

    assert paths == [second, first]


def test_build_batch_report_summarizes_sample_operations():
    report = build_batch_report(SAMPLES_DIR)

    assert "# P1 Batch Dry-Run Report" in report
    assert "- Emails processed: 3" in report
    assert "- create: 1" in report
    assert "- update: 1" in report
    assert "- human_review: 1" in report
    assert "001-new-company.txt" in report
    assert "002-existing-company.txt" in report
    assert "003-ambiguous-duplicate.txt" in report
    assert "No Notion write is performed" in report


def test_build_batch_report_handles_empty_folder(tmp_path):
    report = build_batch_report(tmp_path)

    assert "No .txt email samples found" in report
