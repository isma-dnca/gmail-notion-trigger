from dataclasses import dataclass, field
from typing import Literal


Confidence = Literal["high", "medium", "low", "none"]
DuplicateStatus = Literal["no_match", "strong_match", "possible_match"]
RecommendedAction = Literal["create", "update", "human_review", "skip"]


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