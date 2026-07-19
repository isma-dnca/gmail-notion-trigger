import re
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses, parseaddr
from pathlib import Path

from gmail_notion_trigger.models import (
    ConversationMessage,
    EmailAttachment,
    EmailParticipant,
    MessageContent,
    MessageDestinations,
    MessageIdentity,
    MessageOrigin,
    ParsedEmail,
    ParsedEml,
    ParsingWarning,
    RawEmail,
    RawHeader,
)


HEADER_PATTERN = re.compile(r"^(From|De|To|Date|Subject)\s*:\s*(.*)$", re.IGNORECASE)
URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s<>)\"']+")
FORWARDED_SEPARATOR_PATTERN = re.compile(
    r"^\s*-{2,}\s*(?:Forwarded message|Message transf[eé]r[eé])\s*-{2,}\s*$",
    re.IGNORECASE | re.MULTILINE,
)
FORWARDED_HEADER_PATTERN = re.compile(
    r"^\s*\**\s*"
    r"(From|De|Sender|Reply-To|Sent|Envoyé|Date|To|À|A|Cc|Bcc|Cci|"
    r"Subject|Objet|Message-ID|In-Reply-To|References)"
    r"\s*:\s*\**\s*(.*?)\s*\**\s*$",
    re.IGNORECASE,
)

MESSAGE_ID_PATTERN = re.compile(r"<[^<>]+>")
REPLY_INTRO_PATTERN = re.compile(
    r"^\s*(?:Le|On)\s+(?P<date>.+?),\s*(?:(?P<name>[^<\n]+?)\s+)?<(?P<email>[^>\s]+)>\s+"
    r"(?:a écrit|wrote)\s*:\s*$",
    re.IGNORECASE | re.MULTILINE,
)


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


def parse_eml_file(path: str | Path) -> ParsedEml:
    source_path = Path(path)

    with source_path.open("rb") as handle:
        message = BytesParser(policy=policy.default).parse(handle)

    plain_body, html_body = _extract_mime_bodies(message)

    transport_message = _conversation_from_mime_message(
        message=message,
        kind="transport",
        plain_body=plain_body,
        html_body=html_body,
    )

    fallback_subject = _strip_forward_prefix(transport_message.subject)

    embedded_messages = _parse_forwarded_messages(
        plain_body,
        fallback_subject=fallback_subject,
    )
    embedded_messages.extend(_extract_attached_messages(message))

    attachments = _extract_attachments(message)
    raw_headers = _raw_headers_from_message(message)

    warnings = list(transport_message.warnings)
    for embedded_message in embedded_messages:
        warnings.extend(embedded_message.warnings)

    return ParsedEml(
        source_file=str(source_path),
        transport_message=transport_message,
        embedded_messages=embedded_messages,
        attachments=attachments,
        raw_headers=raw_headers,
        warnings=warnings,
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


def _extract_mime_bodies(message) -> tuple[str, str | None]:
    plain_parts: list[str] = []
    html_parts: list[str] = []

    if not message.is_multipart():
        content = _safe_get_content(message)

        if message.get_content_type() == "text/html":
            return "", content

        return content, None

    for part in message.walk():
        if part.is_multipart():
            continue

        disposition = part.get_content_disposition()
        if disposition == "attachment":
            continue

        content_type = part.get_content_type()

        if content_type == "text/plain":
            plain_parts.append(_safe_get_content(part))
        elif content_type == "text/html":
            html_parts.append(_safe_get_content(part))

    plain_body = "\n".join(part for part in plain_parts if part).strip()
    html_body = "\n".join(part for part in html_parts if part).strip() or None

    return plain_body, html_body


def _safe_get_content(part) -> str:
    try:
        content = part.get_content()
        return content if isinstance(content, str) else ""
    except (LookupError, UnicodeDecodeError):
        payload = part.get_payload(decode=True) or b""
        return payload.decode("utf-8", errors="replace")


def _extract_attachments(message) -> list[EmailAttachment]:
    attachments: list[EmailAttachment] = []

    for part in message.walk():
        if part.is_multipart():
            continue

        filename = part.get_filename()
        disposition = part.get_content_disposition()
        content_id = part.get("Content-ID")
        content_location = part.get("Content-Location")

        is_attachment = disposition == "attachment"
        is_inline_resource = disposition == "inline" or content_id is not None

        if not filename and not is_attachment and not is_inline_resource:
            continue

        payload = part.get_payload(decode=True) or b""

        attachments.append(
            EmailAttachment(
                filename=filename,
                content_type=part.get_content_type(),
                size_bytes=len(payload),
                content_disposition=disposition,
                content_id=str(content_id).strip() if content_id else None,
                content_location=(
                    str(content_location).strip()
                    if content_location
                    else None
                ),
                inline=is_inline_resource and not is_attachment,
            )
        )

    return attachments

def _parse_forwarded_messages(
    body_text: str,
    fallback_subject: str = "",
) -> list[ConversationMessage]:
    separator_matches = list(FORWARDED_SEPARATOR_PATTERN.finditer(body_text))

    if not separator_matches:
        outlook_message = _parse_outlook_forwarded_block(
            body_text,
            fallback_subject=fallback_subject,
        )
        if outlook_message is not None:
            return [outlook_message]

        reply_message = _parse_reply_intro(
            body_text,
            fallback_subject=fallback_subject,
        )
        return [reply_message] if reply_message is not None else []

    messages: list[ConversationMessage] = []

    for index, match in enumerate(separator_matches):
        start = match.end()
        end = (
            separator_matches[index + 1].start()
            if index + 1 < len(separator_matches)
            else len(body_text)
        )

        block = body_text[start:end]
        forwarded_message = _parse_forwarded_block(
            block,
            fallback_subject=fallback_subject,
        )

        if forwarded_message is not None:
            messages.append(forwarded_message)

    return messages


def _parse_forwarded_block(
    block: str,
    fallback_subject: str,
) -> ConversationMessage | None:
    collected_headers, body = _collect_forwarded_headers(block)

    if not collected_headers:
        return None

    header_values: dict[str, list[str]] = {}

    for header in collected_headers:
        canonical_name = _normalize_forwarded_header(header.name)
        header_values.setdefault(canonical_name, []).append(header.decoded_value)

    authors = _participants_from_header_values(header_values.get("from", []))
    sender_values = _participants_from_header_values(
        header_values.get("sender", [])
    )
    reply_to = _participants_from_header_values(
        header_values.get("reply-to", [])
    )

    to = _participants_from_header_values(header_values.get("to", []))
    cc = _participants_from_header_values(header_values.get("cc", []))
    bcc = _participants_from_header_values(header_values.get("bcc", []))

    original_subject = _first_header_value(header_values, "subject")
    warnings: list[ParsingWarning] = []

    if original_subject:
        subject = original_subject
        subject_source = "original"
    elif fallback_subject:
        subject = fallback_subject
        subject_source = "transport_fallback"
        warnings.append(
            ParsingWarning(
                code="ORIGINAL_SUBJECT_MISSING",
                severity="low",
                location="forwarded",
                detail=(
                    "The embedded message had no Subject field. "
                    "The transport subject was used as fallback."
                ),
            )
        )
    else:
        subject = ""
        subject_source = "missing"
        warnings.append(
            ParsingWarning(
                code="SUBJECT_MISSING",
                severity="medium",
                location="forwarded",
                detail="No embedded or transport subject was available.",
            )
        )

    bcc_status = (
        "present"
        if bcc
        else "present_but_empty"
        if "bcc" in header_values
        else "not_present"
    )

    return ConversationMessage(
        kind="forwarded",
        identity=MessageIdentity(
            message_id=_clean_message_id(
                _first_header_value(header_values, "message-id")
            ),
            in_reply_to=_extract_message_ids(
                header_values.get("in-reply-to", [])
            ),
            references=_extract_message_ids(
                header_values.get("references", [])
            ),
        ),
        origin=MessageOrigin(
            authors=authors,
            sender=sender_values[0] if sender_values else None,
            reply_to=reply_to,
        ),
        destinations=MessageDestinations(
            to=to,
            cc=cc,
            bcc=bcc,
            bcc_status=bcc_status,
        ),
        content=MessageContent(
            subject=subject,
            subject_source=subject_source,
            date=_first_header_value(header_values, "date"),
            plain_body=body.strip(),
            html_body=None,
        ),
        raw_headers=collected_headers,
        warnings=warnings,
    )


def _collect_forwarded_headers(
    block: str,
) -> tuple[list[RawHeader], str]:
    lines = block.strip().splitlines()
    mutable_headers: list[dict[str, object]] = []

    body_start = len(lines)
    header_section_started = False

    for index, line in enumerate(lines):
        header_match = FORWARDED_HEADER_PATTERN.match(line)

        if header_match:
            header_section_started = True
            mutable_headers.append(
                {
                    "name": header_match.group(1).strip(),
                    "raw_lines": [line],
                    "decoded_parts": [header_match.group(2).strip()],
                }
            )
            continue

        if header_section_started and not line.strip():
            body_start = index + 1
            break

        if header_section_started and mutable_headers:
            # A non-empty line before the separating blank line is a
            # continuation of the preceding header, even when Gmail/Apple Mail
            # removed the RFC indentation during forwarding.
            mutable_headers[-1]["raw_lines"].append(line)
            mutable_headers[-1]["decoded_parts"].append(line.strip())

    headers: list[RawHeader] = []

    for position, item in enumerate(mutable_headers):
        raw_lines = item["raw_lines"]
        decoded_parts = item["decoded_parts"]

        headers.append(
            RawHeader(
                name=str(item["name"]),
                raw_value="\n".join(str(value) for value in raw_lines),
                decoded_value=" ".join(
                    str(value).strip()
                    for value in decoded_parts
                    if str(value).strip()
                ),
                position=position,
            )
        )

    body = "\n".join(lines[body_start:]).strip()
    return headers, body


def _first_header_value(
    header_values: dict[str, list[str]],
    name: str,
) -> str:
    values = header_values.get(name, [])
    return values[0].strip() if values else ""


def _parse_outlook_forwarded_block(
    body_text: str,
    fallback_subject: str,
) -> ConversationMessage | None:
    lines = body_text.splitlines()
    for index, line in enumerate(lines):
        if not re.match(r"^\s*-{5,}\s*$", line):
            continue

        candidate = _parse_forwarded_block(
            "\n".join(lines[index + 1 :]),
            fallback_subject=fallback_subject,
        )
        if candidate is not None:
            return candidate

    return None


def _parse_reply_intro(
    body_text: str,
    fallback_subject: str,
) -> ConversationMessage | None:
    match = REPLY_INTRO_PATTERN.search(body_text)
    if match is None:
        return None

    sender_name = (match.group("name") or "").strip()
    sender_address = match.group("email").strip()
    sender = EmailParticipant(
        name=sender_name.strip() or None,
        email=sender_address.strip(),
    )

    if not sender.email:
        return None

    body = body_text[match.end():].strip()

    warnings = [
        ParsingWarning(
            code="REPLY_INTRO_ONLY",
            severity="low",
            location="reply",
            detail=(
                "The embedded message was reconstructed from a textual reply "
                "intro and does not contain complete RFC headers."
            ),
        )
    ]

    if fallback_subject:
        subject = fallback_subject
        subject_source = "transport_fallback"
    else:
        subject = ""
        subject_source = "missing"
        warnings.append(
            ParsingWarning(
                code="SUBJECT_MISSING",
                severity="medium",
                location="reply",
                detail="No subject could be recovered for the reply.",
            )
        )

    return ConversationMessage(
        kind="reply",
        identity=MessageIdentity(message_id=None),
        origin=MessageOrigin(authors=[sender]),
        destinations=MessageDestinations(),
        content=MessageContent(
            subject=subject,
            subject_source=subject_source,
            date=match.group("date").strip(),
            plain_body=body,
            html_body=None,
        ),
        raw_headers=[],
        warnings=warnings,
    )


def _normalize_forwarded_header(name: str) -> str:
    normalized = name.casefold().strip()

    mappings = {
        "from": "from",
        "de": "from",
        "sender": "sender",
        "reply-to": "reply-to",
        "sent": "date",
        "envoyé": "date",
        "date": "date",
        "to": "to",
        "à": "to",
        "a": "to",
        "cc": "cc",
        "bcc": "bcc",
        "cci": "bcc",
        "subject": "subject",
        "objet": "subject",
        "message-id": "message-id",
        "in-reply-to": "in-reply-to",
        "references": "references",
    }

    return mappings.get(normalized, normalized)


def _strip_forward_prefix(subject: str) -> str:
    cleaned = subject.strip()

    while True:
        updated = re.sub(
            r"^\s*(?:fwd?|tr|transféré)\s*:\s*",
            "",
            cleaned,
            count=1,
            flags=re.IGNORECASE,
        ).strip()

        if updated == cleaned:
            return cleaned

        cleaned = updated


def _conversation_from_mime_message(
    message,
    kind: str,
    plain_body: str,
    html_body: str | None,
) -> ConversationMessage:
    authors = _participants_from_header_values(message.get_all("From", []))
    sender_values = _participants_from_header_values(message.get_all("Sender", []))
    reply_to = _participants_from_header_values(message.get_all("Reply-To", []))

    to = _participants_from_header_values(message.get_all("To", []))
    cc = _participants_from_header_values(message.get_all("Cc", []))
    bcc = _participants_from_header_values(message.get_all("Bcc", []))

    subject = str(message.get("Subject", "")).strip()
    warnings: list[ParsingWarning] = []

    if not subject:
        warnings.append(
            ParsingWarning(
                code="SUBJECT_MISSING",
                severity="medium",
                location=kind,
                detail="No Subject header was found.",
            )
        )

    message_id = _clean_message_id(message.get("Message-ID"))
    in_reply_to = _extract_message_ids(message.get_all("In-Reply-To", []))
    references = _extract_message_ids(message.get_all("References", []))

    if not message_id:
        warnings.append(
            ParsingWarning(
                code="MESSAGE_ID_MISSING",
                severity="low",
                location=kind,
                detail="No Message-ID header was found.",
            )
        )

    bcc_headers = message.get_all("Bcc")

    if bcc_headers is None:
        bcc_status = "not_present"
    elif bcc:
        bcc_status = "present"
    else:
        bcc_status = "present_but_empty"

    return ConversationMessage(
        kind=kind,
        identity=MessageIdentity(
            message_id=message_id,
            in_reply_to=in_reply_to,
            references=references,
        ),
        origin=MessageOrigin(
            authors=authors,
            sender=sender_values[0] if sender_values else None,
            reply_to=reply_to,
        ),
        destinations=MessageDestinations(
            to=to,
            cc=cc,
            bcc=bcc,
            bcc_status=bcc_status,
        ),
        content=MessageContent(
            subject=subject,
            subject_source="original" if subject else "missing",
            date=str(message.get("Date", "")).strip(),
            plain_body=plain_body.strip(),
            html_body=html_body,
        ),
        raw_headers=_raw_headers_from_message(message),
        warnings=warnings,
    )


def _participants_from_header_values(values) -> list[EmailParticipant]:
    text_values = [str(value) for value in values if value is not None]

    return [
        EmailParticipant(
            name=name.strip() or None,
            email=email_address.strip(),
        )
        for name, email_address in getaddresses(text_values)
        if email_address.strip()
    ]


def _clean_message_id(value) -> str | None:
    if value is None:
        return None

    match = MESSAGE_ID_PATTERN.search(str(value))
    if match:
        return match.group(0)

    cleaned = str(value).strip()
    return cleaned or None


def _extract_message_ids(values) -> list[str]:
    message_ids: list[str] = []

    for value in values:
        matches = MESSAGE_ID_PATTERN.findall(str(value))
        if matches:
            message_ids.extend(matches)
        elif str(value).strip():
            message_ids.append(str(value).strip())

    return message_ids


def _raw_headers_from_message(message) -> list[RawHeader]:
    headers: list[RawHeader] = []

    for position, (name, value) in enumerate(message.raw_items()):
        raw_value = str(value)
        decoded_value = " ".join(
            line.strip() for line in raw_value.splitlines() if line.strip()
        )

        headers.append(
            RawHeader(
                name=name,
                raw_value=raw_value,
                decoded_value=decoded_value,
                position=position,
            )
        )

    return headers

def _extract_attached_messages(message) -> list[ConversationMessage]:
    embedded_messages: list[ConversationMessage] = []

    for part in message.walk():
        if part.get_content_type() not in {"message/rfc822", "message/global"}:
            continue

        payload = part.get_payload()
        nested_messages = payload if isinstance(payload, list) else [payload]

        for nested_message in nested_messages:
            if nested_message is None or not hasattr(nested_message, "get_all"):
                continue

            plain_body, html_body = _extract_mime_bodies(nested_message)

            embedded_messages.append(
                _conversation_from_mime_message(
                    message=nested_message,
                    kind="forwarded",
                    plain_body=plain_body,
                    html_body=html_body,
                )
            )

    return embedded_messages
