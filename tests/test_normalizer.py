from gmail_notion_trigger.normalizer import (
    domain_from_url,
    is_generic_email_domain,
    normalize_company_name,
    normalize_domain,
    normalize_url,
)


def test_normalize_url_adds_scheme():
    assert normalize_url("newco.ai") == "https://newco.ai"


def test_normalize_url_removes_trailing_slash():
    assert normalize_url("https://www.docify.com/") == "https://www.docify.com"


def test_domain_from_url_removes_www():
    assert domain_from_url("https://www.docify.com") == "docify.com"


def test_normalize_domain_removes_www_and_lowercases():
    assert normalize_domain("WWW.Docify.COM") == "docify.com"


def test_generic_email_domain_detection():
    assert is_generic_email_domain("gmail.com") is True
    assert is_generic_email_domain("newco.ai") is False


def test_normalize_company_name_collapses_spaces():
    assert normalize_company_name("  NewCo   AI  ") == "NewCo AI"