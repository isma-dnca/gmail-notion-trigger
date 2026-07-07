import re
from email.utils import parseaddr
from pathlib import Path

from gmail_notion_trigger.models import ParsedEmail, RawEmail


HEADER_PATTERN = re.compile(r"^(From|De|To|Date|Subject)\s*:\s*(.*)$", re.IGNORECASE)
URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s<>)\"']+")


def parse_raw_email_file(path: str | Path) -> RawEmail:
    file_path = Path(path)
    text = file_path.read_text(encoding="utf-8")

    headers: dict[str, str] = {}
    body_lines: list[str] = []
    in_headers = True

    for line in text.splitlines():
        if in_headers:
            if not line.strip():
                in_headers = False
                continue

            match = HEADER_PATTERN.match(line)
            if match:
                key = match.group(1).lower()
                if key == "de":
                    key = "from"
                headers[key] = match.group(2).strip()
                continue

            in_headers = False

        body_lines.append(line)

    return RawEmail(
        source_file=str(file_path),
        sender=headers.get("from", ""),
        recipients=_split_recipients(headers.get("to", "")),
        date=headers.get("date", ""),
        subject=headers.get("subject", ""),
        body_text="\n".join(body_lines).strip(),
    )


def parse_email(raw_email: RawEmail) -> ParsedEmail:
    sender_name, sender_email = parseaddr(raw_email.sender)
    sender_email = sender_email.strip().lower()
    sender_domain = _domain_from_email(sender_email)

    return ParsedEmail(
        source_file=raw_email.source_file,
        sender_name=sender_name.strip() or None,
        sender_email=sender_email,
        sender_domain=sender_domain,
        recipients=raw_email.recipients,
        date=raw_email.date,
        subject=raw_email.subject,
        body_text=raw_email.body_text,
        links=_extract_links(raw_email.body_text),
    )


def parse_email_file(path: str | Path) -> ParsedEmail:
    return parse_email(parse_raw_email_file(path))


def _split_recipients(value: str) -> list[str]:
    if not value:
        return []

    return [part.strip() for part in value.split(",") if part.strip()]


def _domain_from_email(email: str) -> str | None:
    if "@" not in email:
        return None

    domain = email.rsplit("@", 1)[1].strip().lower()
    return domain or None


def _extract_links(text: str) -> list[str]:
    links = []
    for match in URL_PATTERN.findall(text):
        cleaned = match.rstrip(".,;:")
        if cleaned.startswith("www."):
            cleaned = f"https://{cleaned}"
        links.append(cleaned)
    return links