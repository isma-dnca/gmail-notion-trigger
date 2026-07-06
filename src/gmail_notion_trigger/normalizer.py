from urllib.parse import urlparse


GENERIC_EMAIL_DOMAINS = {
    "gmail.com",
    "googlemail.com",
    "outlook.com",
    "hotmail.com",
    "yahoo.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
}


def normalize_url(url: str | None) -> str | None:
    if not url:
        return None

    value = url.strip()
    if not value:
        return None

    parsed = urlparse(value if "://" in value else f"https://{value}")
    if not parsed.netloc:
        return None

    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/")

    if path in ("", "/"):
        return f"{scheme}://{netloc}"

    return f"{scheme}://{netloc}{path}"


def domain_from_url(url: str | None) -> str | None:
    normalized = normalize_url(url)
    if not normalized:
        return None

    parsed = urlparse(normalized)
    domain = parsed.netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

    return domain or None


def normalize_domain(domain: str | None) -> str | None:
    if not domain:
        return None

    value = domain.strip().lower()
    if value.startswith("www."):
        value = value[4:]

    return value or None


def is_generic_email_domain(domain: str | None) -> bool:
    normalized = normalize_domain(domain)
    if not normalized:
        return True

    return normalized in GENERIC_EMAIL_DOMAINS


def normalize_company_name(name: str | None) -> str | None:
    if not name:
        return None

    value = " ".join(name.strip().split())
    return value or None