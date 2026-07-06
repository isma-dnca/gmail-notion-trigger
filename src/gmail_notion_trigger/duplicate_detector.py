from difflib import SequenceMatcher

from gmail_notion_trigger.models import (
    CompanyCandidate,
    DuplicateCheckResult,
    DuplicateMatch,
)
from gmail_notion_trigger.normalizer import domain_from_url, normalize_company_name, normalize_domain


def detect_duplicate(
    candidate: CompanyCandidate,
    existing_companies: list[dict[str, str | None]],
) -> DuplicateCheckResult:
    candidate_domain = normalize_domain(
        candidate.domain.value if isinstance(candidate.domain.value, str) else None
    )
    candidate_name = normalize_company_name(
        candidate.company_name.value if isinstance(candidate.company_name.value, str) else None
    )

    strong_matches: list[DuplicateMatch] = []
    possible_matches: list[DuplicateMatch] = []

    for company in existing_companies:
        page_id = company.get("page_id") or ""
        company_name = company.get("company_name") or ""
        company_url = company.get("url")
        company_domain = domain_from_url(company_url) if company_url else None

        if candidate_domain and company_domain and candidate_domain == company_domain:
            strong_matches.append(
                DuplicateMatch(
                    page_id=page_id,
                    company_name=company_name,
                    url=company_url,
                    match_reason="same_domain",
                    confidence="high",
                )
            )
            continue

        similarity = _name_similarity(candidate_name, company_name)
        contains_name = _contains_name(candidate_name, company_name)

        if similarity >= 0.82 or contains_name:
            reason = "name_contains" if contains_name else f"name_similarity:{similarity:.2f}"

            possible_matches.append(
                DuplicateMatch(
                    page_id=page_id,
                    company_name=company_name,
                    url=company_url,
                    match_reason=reason,
                    confidence="medium",
                )
            )
        

    if strong_matches:
        return DuplicateCheckResult(
            status="strong_match",
            recommended_action="update",
            matches=strong_matches,
            explanation="Found existing company with same normalized domain.",
        )

    if possible_matches:
        return DuplicateCheckResult(
            status="possible_match",
            recommended_action="human_review",
            matches=possible_matches,
            explanation="Found similar company name; human review required.",
        )

    return DuplicateCheckResult(
        status="no_match",
        recommended_action="create",
        matches=[],
        explanation="No matching domain or similar company name found.",
    )


def _name_similarity(left: str | None, right: str | None) -> float:
    if not left or not right:
        return 0.0

    return SequenceMatcher(None, left.lower(), right.lower()).ratio()

def _contains_name(left: str | None, right: str | None) -> bool:
    if not left or not right:
        return False

    left_value = left.lower().strip()
    right_value = right.lower().strip()

    if len(left_value) < 4 or len(right_value) < 4:
        return False

    return left_value in right_value or right_value in left_value