# MVP Scope

## Goal

Build the first working Gmail to Notion Company creation workflow.

## Core Path

1. Read or receive an email.
2. Extract minimal company information.
3. Deduplicate against existing Notion records.
4. Create or update a page in DB Societes.
5. Store Gmail metadata for traceability.
6. Log the action taken.

## In Scope

- Fake email data for early tests.
- Minimal deterministic parsing.
- Notion DB Societes create/update after schema discovery.
- Gmail metadata capture.
- Explicit logs.

## Out of Scope

- Factsheet generation.
- PDF extraction.
- Google Drive attachment processing.
- AI enrichment as a dependency.
- Scoring.
- Dashboards.
- Investor reporting.
- Full Dealflow automation.