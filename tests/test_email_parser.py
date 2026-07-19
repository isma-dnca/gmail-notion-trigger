from pathlib import Path

from gmail_notion_trigger.email_parser import parse_email_file, parse_eml_file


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


def test_parse_eml_preserves_transport_and_forwarded_message(tmp_path):
    eml_path = tmp_path / "forwarded.eml"
    eml_path.write_bytes(
        b"From: Alice Investor <alice@fund.example>\r\n"
        b"To: Analyst <analyst@example.com>\r\n"
        b"Date: Fri, 17 Jul 2026 10:00:00 +0200\r\n"
        b"Message-ID: <transport-123@example.com>\r\n"
        b"Subject: Fwd: ExampleCo fundraising\r\n"
        b"MIME-Version: 1.0\r\n"
        b"Content-Type: multipart/mixed; boundary=BOUNDARY\r\n"
        b"\r\n"
        b"--BOUNDARY\r\n"
        b"Content-Type: text/plain; charset=utf-8\r\n"
        b"\r\n"
        b"Please review this opportunity.\r\n"
        b"\r\n"
        b"---------- Forwarded message ---------\r\n"
        b"From: Founder Person <founder@example.co>\r\n"
        b"Date: Thu, 16 Jul 2026 09:00:00 +0200\r\n"
        b"Subject: ExampleCo seed round\r\n"
        b"To: Alice Investor <alice@fund.example>\r\n"
        b"\r\n"
        b"ExampleCo builds useful software.\r\n"
        b"--BOUNDARY\r\n"
        b"Content-Type: application/pdf; name=deck.pdf\r\n"
        b"Content-Disposition: attachment; filename=deck.pdf\r\n"
        b"Content-Transfer-Encoding: base64\r\n"
        b"\r\n"
        b"JVBERi0xLjQK\r\n"
        b"--BOUNDARY--\r\n"
    )

    parsed = parse_eml_file(eml_path)

    assert parsed.message_id == "<transport-123@example.com>"
    assert parsed.transport_message.sender.email == "alice@fund.example"
    assert parsed.is_forwarded is True
    assert len(parsed.embedded_messages) == 1
    assert parsed.embedded_messages[0].sender.email == "founder@example.co"
    assert parsed.embedded_messages[0].subject == "ExampleCo seed round"
    assert parsed.embedded_messages[0].body_text == "ExampleCo builds useful software."
    assert len(parsed.attachments) == 1
    assert parsed.attachments[0].filename == "deck.pdf"
    assert parsed.attachments[0].content_type == "application/pdf"


def test_parse_eml_does_not_depend_on_a_specific_forwarder(tmp_path):
    eml_path = tmp_path / "generic-forwarder.eml"
    eml_path.write_text(
        "From: Any Forwarder <person@anywhere.example>\n"
        "To: analyst@example.com\n"
        "Subject: Fwd: Generic opportunity\n"
        "Message-ID: <generic@example.com>\n"
        "Content-Type: text/plain; charset=utf-8\n"
        "\n"
        "---------- Message transfere ---------\n"
        "De : Original Sender <sender@advisor.example>\n"
        "Date : 17 juillet 2026\n"
        "Objet : Generic opportunity\n"
        "A : analyst@example.com\n"
        "\n"
        "A company is raising funds.\n",
        encoding="utf-8",
    )

    parsed = parse_eml_file(eml_path)

    assert parsed.transport_message.sender.email == "person@anywhere.example"
    assert parsed.embedded_messages[0].sender.email == "sender@advisor.example"


def test_parse_eml_detects_reply_intro_without_forwarded_separator(tmp_path):
    eml_path = tmp_path / "reply-style-forward.eml"
    eml_path.write_text(
        "From: Forwarder <forwarder@example.com>\n"
        "To: analyst@example.com\n"
        "Subject: Fwd: Opportunity\n"
        "Message-ID: <reply-style@example.com>\n"
        "Content-Type: text/plain; charset=utf-8\n"
        "\n"
        "Le lun. 2 fevrier 2026 a 10:39, Original Person "
        "<original@company.example> a écrit :\n"
        "\n"
        "The company builds useful software.\n",
        encoding="utf-8",
    )

    parsed = parse_eml_file(eml_path)

    assert parsed.is_forwarded is True
    assert parsed.embedded_messages[0].kind == "reply"
    assert parsed.embedded_messages[0].sender.name == "Original Person"
    assert parsed.embedded_messages[0].sender.email == "original@company.example"
    assert parsed.embedded_messages[0].body_text == "The company builds useful software."

def test_forwarded_multiline_headers_are_unfolded(tmp_path):
    eml_path = tmp_path / "multiline-forward.eml"
    eml_path.write_bytes(
        (
            "From: Jean Bertin <jean@reflexion.capital>\n"
            "To: Winter <aitlahssen@icloud.com>\n"
            "Subject: Fwd: ExampleCo\n"
            "Message-ID: <transport@example.com>\n"
            "MIME-Version: 1.0\n"
            'Content-Type: text/plain; charset="utf-8"\n'
            "\n"
            "---------- Forwarded message ---------\n"
            "From: Founder <founder@example.com>\n"
            "Date: Friday, 17 July 2026\n"
            "Subject: ExampleCo seed\n"
            "round July 2026\n"
            "To: Alice <alice@example.com>,\n"
            "Bob <bob@example.com>\n"
            "Cc: Reviewer <reviewer@example.com>\n"
            "\n"
            "Hello,\n"
            "Here is our investment deck.\n"
        ).encode("utf-8")
    )

    parsed = parse_eml_file(eml_path)
    forwarded = parsed.embedded_messages[0]

    assert forwarded.subject == "ExampleCo seed round July 2026"
    assert [participant.email for participant in forwarded.destinations.to] == [
        "alice@example.com",
        "bob@example.com",
    ]
    assert [participant.email for participant in forwarded.destinations.cc] == [
        "reviewer@example.com"
    ]
    assert forwarded.body_text.startswith("Hello,")
    assert "Bob <bob@example.com>" not in forwarded.body_text


def test_transport_preserves_routing_identity_and_raw_headers(tmp_path):
    eml_path = tmp_path / "routing.eml"
    eml_path.write_bytes(
        (
            "From: Author <author@example.com>\n"
            "Sender: Assistant <assistant@example.com>\n"
            "Reply-To: Replies <replies@example.com>\n"
            "To: Recipient <recipient@example.com>\n"
            "Cc: Reviewer <reviewer@example.com>\n"
            "Message-ID: <current@example.com>\n"
            "In-Reply-To: <previous@example.com>\n"
            "References: <first@example.com> <previous@example.com>\n"
            "Subject: Investment opportunity\n"
            "X-RC-Custom: preserved-value\n"
            "MIME-Version: 1.0\n"
            'Content-Type: text/plain; charset="utf-8"\n'
            "\n"
            "Hello.\n"
        ).encode("utf-8")
    )

    parsed = parse_eml_file(eml_path)
    transport = parsed.transport_message

    assert transport.origin.authors[0].email == "author@example.com"
    assert transport.origin.sender.email == "assistant@example.com"
    assert transport.origin.reply_to[0].email == "replies@example.com"
    assert transport.destinations.cc[0].email == "reviewer@example.com"
    assert transport.identity.message_id == "<current@example.com>"
    assert transport.identity.in_reply_to == ["<previous@example.com>"]
    assert transport.identity.references == [
        "<first@example.com>",
        "<previous@example.com>",
    ]
    assert any(
        header.name == "X-RC-Custom"
        and header.decoded_value == "preserved-value"
        for header in parsed.raw_headers
    )


def test_reply_intro_uses_transport_subject_as_fallback(tmp_path):
    eml_path = tmp_path / "reply.eml"
    eml_path.write_bytes(
        (
            "From: Jean Bertin <jean@reflexion.capital>\n"
            "To: Winter <aitlahssen@icloud.com>\n"
            "Subject: Fwd: SPASH investment opportunity\n"
            "MIME-Version: 1.0\n"
            'Content-Type: text/plain; charset="utf-8"\n'
            "\n"
            "Le ven. 10 juil. 2026 à 10:30, Founder "
            "<founder@spash.example> a écrit :\n"
            "Hello Jean,\n"
            "Please find our information below.\n"
        ).encode("utf-8")
    )

    parsed = parse_eml_file(eml_path)
    reply = parsed.embedded_messages[0]

    assert reply.kind == "reply"
    assert reply.subject == "SPASH investment opportunity"
    assert reply.content.subject_source == "transport_fallback"
    assert any(
        warning.code == "REPLY_INTRO_ONLY"
        for warning in reply.warnings
    )