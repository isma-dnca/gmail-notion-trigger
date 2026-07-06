# Decisions

## D001 - DB Societes First

DB Societes is the canonical company database. The MVP creates or updates DB Societes first.

## D002 - No Automatic Dealflow Creation

The MVP does not create DB Dealflow pages automatically. Dealflow creation requires a clear business rule and validation.

## D003 - API Schema Beats Workflow Notes

Existing `.skill` files are workflow references, not schema truth. Exact schema must come from the Notion API.

## D004 - No Secrets In Git

Real tokens and credentials must not be committed. `.env.example` documents required configuration. `.env` is ignored.

## D005 - Boring Core Path

The first implementation should be explicit, deterministic, and testable. AI enrichment can be added later, but it must not be required for the core path.