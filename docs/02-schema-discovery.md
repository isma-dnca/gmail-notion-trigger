# Schema Discovery

The exact Notion schema must be discovered through the Notion API before implementation.

Screenshots, WhatsApp messages, and existing `.skill` files are context only. They are not source-of-truth schema.

## Candidate IDs From Existing Skills

These IDs were found in owner-provided workflow skills and must be validated through the Notion API.

- DB Societes: `2d932d8a-4e7c-806f-9e90-000b1e8e0441`
- DB Dealflow: `2d932d8a-4e7c-8043-862a-000ba7d26e94`
- DB Societes NewCo template: `2e032d8a-4e7c-80bd-9f48-e6b3b0059043`
- DB Dealflow NewDeal template: `2f032d8a-4e7c-8025-bc32-dda5ebe073ba`

## Required DB Societes Facts

- Database ID.
- Exact property names.
- Property types.
- Title property.
- Select and status options.
- Fields usable for deduplication.
- Fields suitable for Gmail metadata.
- Required fields for page creation.

## Required DB Dealflow Facts

DB Dealflow is read-only for MVP discovery.

- Database ID.
- Exact property names.
- Relation property to DB Societes.
- Stage/status options.
- Source fields.
- Any fields that imply a business rule for creating Dealflow.

## Known Risk

Notion select properties can be polluted if automation sends values that do not match existing options. The mapper must use only validated options and leave fields blank when no option matches.