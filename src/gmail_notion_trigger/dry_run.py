from gmail_notion_trigger.models import (
    CompanyCandidate,
    DryRunResult,
    DuplicateCheckResult,
)


BLOCKED_FIELDS = [
    "Dealflow",
    "Investisseurs",
    "Tâches",
    "Operating Partners",
    "Data",
    "Box Key",
    "All Linked Boxes",
    "Dernière modification",
    "Last edited by",
]


def build_dry_run(
    candidate: CompanyCandidate,
    duplicate_check: DuplicateCheckResult,
    *,
    write_enabled: bool = False,
) -> DryRunResult:
    safe_to_write = _safe_to_write(candidate)
    suggested_only = _suggested_only(candidate)

    return DryRunResult(
        write_enabled=write_enabled,
        operation=duplicate_check.recommended_action,
        target_database="DB Sociétés",
        candidate=candidate,
        duplicate_check=duplicate_check,
        safe_to_write=safe_to_write,
        suggested_only=suggested_only,
        blocked_fields=BLOCKED_FIELDS,
        notes=_notes(write_enabled, duplicate_check),
    )


def _safe_to_write(candidate: CompanyCandidate) -> dict[str, object]:
    properties: dict[str, object] = {}

    if candidate.company_name.value:
        properties["Nom"] = candidate.company_name.value

    if candidate.website_url.value:
        properties["URL"] = candidate.website_url.value

    if candidate.activity.value:
        properties["Activité"] = candidate.activity.value

    properties["Quick Update"] = _quick_update(candidate)

    return properties


def _suggested_only(candidate: CompanyCandidate) -> dict[str, object]:
    suggestions: dict[str, object] = {}

    if candidate.arr_m_eur.value is not None:
        suggestions["ARR (m€)"] = candidate.arr_m_eur.value

    if candidate.arr_range_m_eur.value is not None:
        suggestions["ARR Range (m€)"] = candidate.arr_range_m_eur.value

    if candidate.growth_yoy_percent.value is not None:
        suggestions["Croissance YoY (%)"] = candidate.growth_yoy_percent.value

    if candidate.sector_suggestion.value is not None:
        suggestions["Sector"] = candidate.sector_suggestion.value

    if candidate.business_model_suggestion.value is not None:
        suggestions["Business Model"] = candidate.business_model_suggestion.value

    if candidate.country_suggestion.value is not None:
        suggestions["Pays"] = candidate.country_suggestion.value

    suggestions["Stage"] = "NEEDS_MANAGER_VALIDATION"
    suggestions["Responsable"] = "NEEDS_ASSIGNMENT_RULE"

    return suggestions


def _quick_update(candidate: CompanyCandidate) -> str:
    parts = ["Inbound email processed by Gmail -> Notion P1 dry-run."]

    if candidate.company_name.value:
        parts.append(f"Company: {candidate.company_name.value}.")

    if candidate.domain.value:
        parts.append(f"Domain: {candidate.domain.value}.")

    if candidate.activity.value:
        parts.append(f"Activity: {candidate.activity.value}")

    return " ".join(parts)


def _notes(write_enabled: bool, duplicate_check: DuplicateCheckResult) -> list[str]:
    notes = []

    if not write_enabled:
        notes.append("WRITE_ENABLED=false: no Notion write will be executed.")

    if duplicate_check.status == "possible_match":
        notes.append("Possible duplicate detected: human review required.")

    if duplicate_check.status == "strong_match":
        notes.append("Strong duplicate detected: update existing company instead of creating a new one.")

    if duplicate_check.status == "no_match":
        notes.append("No duplicate detected: create candidate can be prepared.")

    notes.append("Dealflow is read-only in P1.")

    return notes