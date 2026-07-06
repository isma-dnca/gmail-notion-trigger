# Test Plan

## First Tests

Use fake email payloads before calling external APIs.

Test:

- Email sender extraction.
- Subject extraction.
- Body extraction.
- Company name extraction when obvious.
- Domain extraction from email body or sender.
- Mapping parsed email data to DB Societes fields.
- Deduplication key generation.
- Dry-run workflow output.

## External API Tests

Only after schema discovery:

- Notion schema fetch.
- DB Societes query by company name.
- DB Societes query by domain or metadata field.
- Dry-run page payload validation.
- Controlled create/update in a test or approved Notion page.

## Do Not Test First

- Gmail live polling.
- Dealflow creation.
- PDF parsing.
- Google Drive attachments.
- AI enrichment.