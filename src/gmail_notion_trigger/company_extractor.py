import re

from gmail_notion_trigger.models import CompanyCandidate, ExtractedField, ParsedEmail
from gmail_notion_trigger.normalizer import (
    domain_from_url,
    is_generic_email_domain,
    normalize_company_name,
    normalize_url,
)


ARR_PATTERN = re.compile(
    r"(?P<value>\d+(?:[.,]\d+)?)\s*(?:m€|m eur|m euros|million[s]?\s*d['’]?euros?)\s*d['’]?\s*arr|"
    r"(?P<value_before>\d+(?:[.,]\d+)?)\s*(?:m€|m eur|m euros)\s*(?:d['’]?\s*)?ARR",
    re.IGNORECASE,
)

GROWTH_PATTERN = re.compile(
    r"(?:croissance\s*(?:yoy)?|growth\s*(?:yoy)?|growing)\D{0,20}(?P<value>\d+(?:[.,]\d+)?)\s*%",
    re.IGNORECASE,
)

COMPANY_PATTERNS = [
    re.compile(r"(?:Je suis|I am)\s+[^,\n]+,\s+cofondatrice?\s+de\s+(?P<name>[A-Z][A-Za-z0-9 &.-]+)", re.IGNORECASE),
    re.compile(r"^(?:Update|Re|Fwd):?\s+(?P<name>[A-Z][A-Za-z0-9 &.-]+?)(?::| -| \||$)", re.IGNORECASE | re.MULTILINE),
    re.compile(r"(?:Levée de fonds|Levee de fonds)\s+(?P<name>[A-Z][A-Za-z0-9 &.-]+)", re.IGNORECASE),
    re.compile(r"(?:À propos de|A propos de|About)\s+(?P<name>[A-Z][A-Za-z0-9 &.-]+)", re.IGNORECASE),
    re.compile(r"(?:au sujet de|about)\s+(?P<name>[A-Z][A-Za-z0-9 &.-]+)", re.IGNORECASE),
    re.compile(r"(?P<name>[A-Z][A-Za-z0-9 &.-]+)\s+d[ée]veloppe", re.IGNORECASE),
    re.compile(r"(?P<name>[A-Z][A-Za-z0-9 &.-]+)\s+builds", re.IGNORECASE),
    re.compile(r"(?P<name>[A-Z][A-Za-z0-9 &.-]+)\s+helps", re.IGNORECASE),
]

IGNORED_WEBSITE_DOMAINS = {
    "calendly.com",
    "linkedin.com",
    "tiktok.com",
    "instagram.com",
    "medium.com",
    "theharbour.be",
}

def extract_company_candidate(parsed: ParsedEmail) -> CompanyCandidate:
    website_url = _extract_website(parsed)
    domain = domain_from_url(website_url) if website_url else _domain_from_sender(parsed)
    company_name = _extract_company_name(parsed, domain)
    activity = _extract_activity(parsed, company_name.value if isinstance(company_name.value, str) else None)
    arr = _extract_arr(parsed.body_text)
    growth = _extract_growth(parsed.body_text)

    return CompanyCandidate(
        company_name=company_name,
        website_url=ExtractedField(
            value=website_url,
            confidence="high" if website_url else "none",
            evidence="website link found in email body" if website_url else None,
        ),
        domain=ExtractedField(
            value=domain,
            confidence="high" if domain else "none",
            evidence="derived from website URL or sender email",
        ),
        activity=activity,
        arr_m_eur=arr,
        arr_range_m_eur=_arr_range(arr),
        growth_yoy_percent=growth,
        sector_suggestion=ExtractedField(None, "none", None),
        business_model_suggestion=ExtractedField(None, "none", None),
        country_suggestion=ExtractedField(None, "none", None),
        evidence=_build_evidence(parsed, website_url, domain),
    )


def _extract_website(parsed: ParsedEmail) -> str | None:
    for link in parsed.links:
        normalized = normalize_url(link)
        domain = domain_from_url(normalized)
        if domain and domain not in IGNORED_WEBSITE_DOMAINS:
            return normalized
    return None

def _domain_from_sender(parsed: ParsedEmail) -> str | None:
    if (
        parsed.sender_domain
        and not is_generic_email_domain(parsed.sender_domain)
        and parsed.sender_domain not in IGNORED_WEBSITE_DOMAINS
    ):
        return parsed.sender_domain
    return None

def _extract_company_name(parsed: ParsedEmail, domain: str | None) -> ExtractedField:
    text = f"{parsed.subject}\n{parsed.body_text}"

    for pattern in COMPANY_PATTERNS:
        match = pattern.search(text)
        if match:
            name = _clean_company_name(match.group("name"))
            if name:
                return ExtractedField(
                    value=name,
                    confidence="high",
                    evidence=f"matched pattern: {pattern.pattern}",
                )

    if domain:
        guessed = domain.split(".")[0]
        return ExtractedField(
            value=normalize_company_name(guessed.replace("-", " ").title()),
            confidence="medium",
            evidence="guessed from domain",
        )

    return ExtractedField(None, "none", None)


def _clean_company_name(value: str) -> str | None:
    cleaned = value.strip(" .,-")
    cleaned = re.sub(r"\s+", " ", cleaned)

    stop_words = ["développe", "developpe", "helps", "aide", "est"]
    for stop in stop_words:
        cleaned = re.split(rf"\b{stop}\b", cleaned, flags=re.IGNORECASE)[0].strip()

    return normalize_company_name(cleaned)


def _extract_activity(parsed: ParsedEmail, company_name: str | None) -> ExtractedField:
    if not company_name:
        return ExtractedField(None, "none", None)

    activity_keywords = [
        "développe",
        "developpe",
        "aide",
        "automatise",
        "automatiser",
        "builds",
        "helps",
        "software",
        "saas",
        "plateforme",
        "outils",
        "building",
        "engine",
        "cms",
        "robotic",
        "robotics",
        "recycling",
        "market position",
    ]

    fallback_line: str | None = None
    best_activity_line: str | None = None
    best_activity_score = 0

    for line in parsed.body_text.splitlines():
        stripped = line.strip()
        if not stripped or len(stripped) > 300:
            continue

        lower = stripped.lower()

        if stripped[0].islower():
            continue

        if "www." in lower or "http://" in lower or "https://" in lower:
            continue

        if lower.startswith(("since ", "given ", "if ", "thank ", "sharing ")):
            continue

        if lower.startswith(("what ", "why ", "next step", "kind regards")):
            continue

        if company_name.lower() in lower and fallback_line is None:
            fallback_line = stripped

        if any(keyword in lower for keyword in activity_keywords):
            score = 1

            if company_name.lower() in lower:
                score += 3

            if any(verb in lower for verb in ("builds", "develops", "développe", "developpe", "helps", "automates", "automating", "lance")):
                score += 3

            if len(stripped) >= 80:
                score += 1

            if score > best_activity_score:
                best_activity_score = score
                best_activity_line = stripped

    if best_activity_line:
        return ExtractedField(
            value=best_activity_line,
            confidence="medium",
            evidence="best scored activity line",
        )
    
    if fallback_line:
        return ExtractedField(
            value=fallback_line,
            confidence="low",
            evidence="fallback line containing company name",
    )

    return ExtractedField(None, "none", None)

def _extract_arr(text: str) -> ExtractedField:
    match = ARR_PATTERN.search(text)
    if not match:
        return ExtractedField(None, "none", None)

    raw_value = match.group("value") or match.group("value_before")
    value = float(raw_value.replace(",", "."))

    return ExtractedField(
        value=value,
        confidence="high",
        evidence=match.group(0),
    )


def _extract_growth(text: str) -> ExtractedField:
    match = GROWTH_PATTERN.search(text)
    if not match:
        return ExtractedField(None, "none", None)

    value = float(match.group("value").replace(",", "."))

    return ExtractedField(
        value=value,
        confidence="high",
        evidence=match.group(0),
    )


def _arr_range(arr: ExtractedField) -> ExtractedField:
    if arr.value is None:
        return ExtractedField(None, "none", None)

    value = float(arr.value)

    if value < 1:
        bucket = "0 - 1"
    elif value < 2:
        bucket = "1 - 2"
    elif value < 5:
        bucket = "2 - 5"
    elif value < 10:
        bucket = "5 - 10"
    else:
        bucket = ">10"

    return ExtractedField(
        value=bucket,
        confidence=arr.confidence,
        evidence=f"computed from ARR {value}",
    )


def _build_evidence(parsed: ParsedEmail, website_url: str | None, domain: str | None) -> list[str]:
    evidence = [
        f"sender={parsed.sender_email}",
        f"subject={parsed.subject}",
    ]

    if website_url:
        evidence.append(f"website_url={website_url}")

    if domain:
        evidence.append(f"domain={domain}")

    return evidence