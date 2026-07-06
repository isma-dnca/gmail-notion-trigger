# Gmail Notion Trigger

MVP for Reflexion Capital: process relevant Gmail company emails and create or update company records in Notion DB Societes.

## Current Scope

The first working path is:

1. Receive or read a relevant Gmail email.
2. Extract minimal company information.
3. Create or update a page in Notion DB Societes.
4. Store Gmail metadata for deduplication and traceability.
5. Log what happened.

## Business Rules

- DB Societes is the canonical company database.
- A company must exist in DB Societes before any Dealflow record.
- DB Dealflow is not created automatically in the MVP.
- Dealflow creation requires a clear business rule and validation.
- Existing `.skill` workflows are useful context, not source-of-truth schema.
- Exact Notion schema must be discovered through the Notion API before implementation.

## Non Goals

- No factsheet generation.
- No PDF extraction.
- No Google Drive attachment processing.
- No AI enrichment as a dependency for the core path.
- No scoring.
- No dashboard.
- No investor reporting.
- No full Dealflow automation.

## Development Status

Phase 0 and Phase 1 repository skeleton are started.
Next step: validate Notion schemas for DB Societes and DB Dealflow.