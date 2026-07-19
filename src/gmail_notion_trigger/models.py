from dataclasses import dataclass, field
from typing import Literal


Confidence = Literal["high", "medium", "low", "none"]
DuplicateStatus = Literal["no_match", "strong_match", "possible_match"]
RecommendedAction = Literal["create", "update", "human_review", "skip"]
MessageKind = Literal["transport", "forwarded", "reply"]
WarningSeverity = Literal["low", "medium", "high"]
BccStatus = Literal["present", "present_but_empty", "not_present"]
SubjectSource = Literal["original", "transport_fallback", "missing"]


@dataclass(frozen=True)
class EmailParticipant:
    name: str | None
    email: str


@dataclass(frozen=True)
class RawHeader:
    name: str
    raw_value: str
    decoded_value: str
    position: int


@dataclass(frozen=True)
class ParsingWarning:
    code: str
    severity: WarningSeverity
    location: str
    detail: str


@dataclass(frozen=True)
class MessageIdentity:
    message_id: str | None
    in_reply_to: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MessageOrigin:
    authors: list[EmailParticipant] = field(default_factory=list)
    sender: EmailParticipant | None = None
    reply_to: list[EmailParticipant] = field(default_factory=list)


@dataclass(frozen=True)
class MessageDestinations:
    to: list[EmailParticipant] = field(default_factory=list)
    cc: list[EmailParticipant] = field(default_factory=list)
    bcc: list[EmailParticipant] = field(default_factory=list)
    bcc_status: BccStatus = "not_present"


@dataclass(frozen=True)
class MessageContent:
    subject: str
    subject_source: SubjectSource
    date: str
    plain_body: str
    html_body: str | None = None


@dataclass(frozen=True)
class EmailAttachment:
    filename: str | None
    content_type: str
    size_bytes: int
    content_disposition: str | None = None
    content_id: str | None = None
    content_location: str | None = None
    inline: bool = False


@dataclass(frozen=True)
class ConversationMessage:
    kind: MessageKind
    identity: MessageIdentity
    origin: MessageOrigin
    destinations: MessageDestinations
    content: MessageContent
    raw_headers: list[RawHeader] = field(default_factory=list)
    warnings: list[ParsingWarning] = field(default_factory=list)

    # Compatibility with the current parser/tests.
    @property
    def sender(self) -> EmailParticipant:
        if self.origin.authors:
            return self.origin.authors[0]
        if self.origin.sender is not None:
            return self.origin.sender
        return EmailParticipant(name=None, email="")

    @property
    def recipients(self) -> list[EmailParticipant]:
        return self.destinations.to

    @property
    def date(self) -> str:
        return self.content.date

    @property
    def subject(self) -> str:
        return self.content.subject

    @property
    def body_text(self) -> str:
        return self.content.plain_body


@dataclass(frozen=True)
class ParsedEml:
    source_file: str
    transport_message: ConversationMessage
    embedded_messages: list[ConversationMessage]
    attachments: list[EmailAttachment]
    raw_headers: list[RawHeader] = field(default_factory=list)
    warnings: list[ParsingWarning] = field(default_factory=list)

    @property
    def message_id(self) -> str | None:
        return self.transport_message.identity.message_id

    @property
    def is_forwarded(self) -> bool:
        return bool(self.embedded_messages)


@dataclass(frozen=True)
class RawEmail:
    source_file: str
    sender: str
    recipients: list[str]
    date: str
    subject: str
    body_text: str


@dataclass(frozen=True)
class ParsedEmail:
    source_file: str
    sender_name: str | None
    sender_email: str
    sender_domain: str | None
    recipients: list[str]
    date: str
    subject: str
    body_text: str
    links: list[str]


@dataclass(frozen=True)
class ExtractedField:
    value: str | float | None
    confidence: Confidence
    evidence: str | None = None


@dataclass(frozen=True)
class CompanyCandidate:
    company_name: ExtractedField
    website_url: ExtractedField
    domain: ExtractedField
    activity: ExtractedField
    arr_m_eur: ExtractedField
    arr_range_m_eur: ExtractedField
    growth_yoy_percent: ExtractedField
    sector_suggestion: ExtractedField
    business_model_suggestion: ExtractedField
    country_suggestion: ExtractedField
    evidence: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class DuplicateMatch:
    page_id: str
    company_name: str
    url: str | None
    match_reason: str
    confidence: Confidence


@dataclass(frozen=True)
class DuplicateCheckResult:
    status: DuplicateStatus
    recommended_action: RecommendedAction
    matches: list[DuplicateMatch] = field(default_factory=list)
    explanation: str = ""


@dataclass(frozen=True)
class DryRunResult:
    write_enabled: bool
    operation: RecommendedAction
    target_database: str
    candidate: CompanyCandidate
    duplicate_check: DuplicateCheckResult
    safe_to_write: dict[str, object]
    suggested_only: dict[str, object]
    blocked_fields: list[str]
    notes: list[str]
