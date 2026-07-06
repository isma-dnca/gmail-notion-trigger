# Gmail Notion Trigger

Reflexion Capital MVP for turning relevant company emails into structured Notion company records.

The current objective is simple: take a Gmail-style company email, extract minimal company information, detect whether the company may already exist, and produce a safe dry-run plan for creating or updating a page in Notion `DB Sociétés`.

This project is intentionally conservative. The first version does not write to Notion automatically. It focuses on understanding the existing Notion CRM, validating the schema through the Notion API, and building a small, testable automation core before touching production data.

## Current Status

The project has reached a first local P1 dry-run milestone.

What works today:

- sample company emails can be parsed locally
- sender, subject, date, body, and links are extracted
- company name, website, domain, activity, ARR, ARR range, and YoY growth can be extracted from controlled email examples
- company data is normalized before matching
- duplicate detection works on:
  - exact domain match
  - company name similarity
  - partial company name containment
- the workflow decides between:
  - `create`
  - `update`
  - `human_review`
- the planned Notion action is generated as a dry-run
- no write to Notion is performed
- tests cover the current parsing, extraction, normalization, duplicate detection, and dry-run behavior

Current test status:

```text
18 passed
```

## MVP Goal

The P1 MVP is:
Gmail / email input
→ parse email
→ extract minimal company information
→ normalize company data
→ detect duplicates
→ generate safe dry-run action
→ prepare create/update decision for DB Sociétés

The goal is not to automate everything immediately. The goal is to build the first reliable, explainable, and safe automation path that the RC team can understand and validate.

## Current Scope

The first working path is:
1. Read a relevant Gmail-style email.
2. Extract minimal company information.
3. Normalize website, domain, company name, and numeric values.
4. Detect whether the company already exists or may be a duplicate.
5. Produce a dry-run plan for Notion DB Sociétés.
6. Log and explain what would happen.
7. Keep all Notion writes disabled until validation.

## Current Non-Goals

The current MVP does not include:
- live Gmail connection
- automatic Notion writes
- automatic Dealflow creation
- PDF extraction
- Google Drive attachment processing
- pitch deck parsing
- factsheet generation
- AI enrichment as a required dependency
- scoring
- dashboards
- investor reporting
- production deployment
- n8n orchestration

These can come later, but only after the P1 path is validated.

## Business Rules

- `DB Sociétés` is the canonical company database.
- A company must exist in `DB Sociétés` before any `Dealflow` record.
- `DB Dealflow` represents an opportunity, funnel, or investment process linked to a company.
- `DB Dealflow` is not created automatically in P1.
- Dealflow creation requires a clear business rule and validation from the team.
- Existing `.skill` workflows are useful context, but they are not the source of truth.
- Screenshots, WhatsApp messages, and informal notes are context, not schema truth.
- The live Notion API schema is the technical source of truth.
- The Google Sheet is a business clarification tool, not a production database.

## Notion Work Completed

- A Personal Access Token was created for the Reflexion Capital Notion workspace.
- The following databases were discovered through the Notion API:
  - `DB Sociétés`
  - `DB Dealflow`
  - `DB Events Startups`
  - `DB Operating Partners`
  - `DB Investisseurs`
  - `DB M&A`
  - `DB Rapports et datas`
  - `DB Tâches`
  - `DB contacts M&A`

- The key confirmed relationship for P1 is:
  - `DB Dealflow.Société` → `DB Sociétés`
  - `DB Sociétés.Dealflow` → `DB Dealflow`

This confirms that `DB Sociétés` is the company pivot and that `DB Dealflow` links back to companies.

## P1 Fields Of Interest

For `DB Sociétés`, the first useful fields are:
- `Nom`
- `URL`
- `Activité`
- `Quick Update`
- `ARR (m€)`
- `ARR Range (m€)`
- `Croissance YoY (%)`
- `Stage`
- `Responsable`
- `Sector`
- `Business Model`
- `Pays`

### Current automation stance:

- **safe dry-run fields:** `Nom`, `URL`, `Activité`, `Quick Update`
- **suggested-only fields:** `ARR (m€)`, `ARR Range (m€)`, `Croissance YoY (%)`, `Stage`, `Responsable`, `Sector`, `Business Model`, `Pays`
- **blocked for P1:** relations, rollups, system fields, Dealflow links, investor links, task links, internal box keys

## Safety Rules

- This project must protect the production Notion workspace.
- Before any production write:
  - confirm the exact database ID
  - confirm the exact data source ID
  - confirm the exact property names and property IDs
  - confirm which fields are safe to write
  - confirm duplicate rules with the business owner
  - run in dry-run mode first
  - log every planned change
  - ask for human approval
  - test with fake data
  - test with known examples
- never commit secrets
- never commit `.env`
- never write to `DB Dealflow` without explicit validation

## Repository Structure

📦 gmail-notion-trigger
│
├── 📄 .env # 🔒 Local secrets (ignored by Git)
├── 📄 .env.example # ✅ Template for required environment variables
├── 📄 .gitignore # 🚫 Ignored files and folders
├── 📄 notion_schema_global_and_mvp_analysis.md # 📊 Schema discovery & MVP analysis
├── 📄 README.md # 📖 Project overview and instructions
├── 📄 requirements.txt # 📦 Python dependencies
│
├── 📁 docs # 📚 Documentation
│ ├── 📄 00-project-brief.md # Project vision & context
│ ├── 📄 01-mvp-scope.md # Scope of the Minimum Viable Product
│ ├── 📄 02-schema-discovery.md # Notion schema exploration notes
│ ├── 📄 03-decisions.md # Key architectural decisions
│ ├── 📄 04-test-plan.md # Test strategy & scenarios
│ ├── 📄 notion-api-discovery.md # API discovery details
│ │
│ └── 📁 diagrams
│ └── 📄 00-current-notion-architecture.md # Notion DB relationships
│
├── 📁 samples # 🧪 Sample data for testing
│ └── 📁 emails
│ ├── 📄 001-new-company.txt # New company email sample
│ ├── 📄 002-existing-company.txt # Existing company email sample
│ └── 📄 003-ambiguous-duplicate.txt # Ambiguous duplicate sample
│
├── 📁 scripts # 🛠️ Utility scripts
│ └── 📁 notion
│ ├── 📄 01-load-env.ps1 # Load environment variables
│ ├── 📄 02-test-token.ps1 # Test Notion API token
│ ├── 📄 03-find-databases.ps1 # Discover all databases
│ ├── 📄 04-get-schemas.ps1 # Fetch database schemas
│ ├── 📄 05-get-select-options.ps1 # Retrieve select field options
│ └── 📄 README.md # Scripts documentation
│
├── 📁 src # 🧠 Core application source code
│ └── 📁 gmail_notion_trigger
│ ├── 📄 init.py # Package initializer
│ ├── 📄 company_extractor.py # Extract company info from email
│ ├── 📄 demo_summary.py # 🚀 Main demo entry point
│ ├── 📄 dry_run.py # Dry-run logic & reporting
│ ├── 📄 duplicate_detector.py # Duplicate detection heuristics
│ ├── 📄 email_parser.py # Parse raw email content
│ ├── 📄 models.py # Data models (Pydantic)
│ ├── 📄 normalizer.py # Normalize extracted data
│ └── 📄 workflow.py # End-to-end workflow orchestration
│
└── 📁 tests # 🧪 Unit and integration tests
├── 📄 test_company_extractor.py
├── 📄 test_dry_run.py
├── 📄 test_duplicate_detector.py
├── 📄 test_email_parser.py
└── 📄 test_normalizer.py
## Local Demo

Run the workflow in dry-run mode:
$env:PYTHONPATH = "src"
python -m gmail_notion_trigger.demo_summary .\samples\emails\001-new-company.txt

## Expected behavior:

- parse the sample email
- extract company information
- detect duplicate status
- show the planned Notion action
- confirm `WRITE_ENABLED=false`

##  Run the tests:

$env:PYTHONPATH = "src"
python -m pytest .\tests

## Security

Secrets must never be committed.
The local `.env` file is ignored by Git and should contain private values such as:
- `NOTION_TOKEN`
- `NOTION_DATABASE_ID`
- `GMAIL_CREDENTIALS`
- `WRITE_ENABLED`
- `NOTION_TOKEN=`
- `NOTION_SOCIETES_DATABASE_ID=`
- `NOTION_DEALFLOW_DATABASE_ID=`

Only `.env.example` should be committed.

Before pushing, always check:
- `git check-ignore -v .env`
- `git ls-files .env`
- `git grep -n -I -e "ntn_" -e "Bearer " -e "password" -e "secret" -e "API_KEY" HEAD`
- `git status`
- `git diff --cached`
- ensure no `.env` files are staged
- ensure no secrets appear in logs or output

## Project Direction

This project is not only a Gmail-to-Notion script.  
The long-term goal is to build a durable automation layer around the Reflexion Capital operating system.

The target system should help the team:
- capture inbound opportunities
- avoid duplicate company records
- standardize company information
- preserve email/source traceability
- support sourcing and qualification
- connect company records to Dealflow only when business rules are clear
- prepare future enrichment from PDFs, decks, Gmail, Google Drive, and other sources
- keep humans in control where judgment is required
- make the CRM easier for non-technical investment team members to use

## Long-Term Project Scope

This section should stay in the README and evolve as the project grows.

## Core Principles

- Notion remains the business source of truth.
- The Notion API schema is the technical source of truth.
- Automation must be explainable before it is powerful.
- Dry-run comes before write mode.
- Human approval comes before production mutation.
- Duplicate detection must be conservative.
- Dealflow creation must not be automatic until the business rule is explicit.
- The system must be usable by a finance/investment team, not only by developers.
- The project must stay boring, explicit, and testable.

## Target Architecture

Gmail / manual email / future button
→ ingestion layer
→ extraction layer
→ normalization layer
→ duplicate detection
→ dry-run decision
→ human approval
→ Notion DB Sociétés
→ optional Dealflow workflow
→ reporting / dashboard / follow-up

## Possible Future Tools

The project may later use:
- Python for core business logic
- Notion API for schema discovery and Notion writes
- Gmail API or Google Apps Script for Gmail capture
- n8n as a workflow/orchestration layer
- Google Drive API for attachments
- PDF/deck extraction tools for pitch decks
- AI only as an assistive enrichment layer, not as the core source of truth
- dashboards for monitoring and reporting
- a lightweight internal UI if Gmail/Notion UX is not enough

## Future Automation Ideas

Possible future automations:
- Gmail button or capture workflow
- Gmail label-based trigger
- attachment extraction
- pitch deck parsing
- factsheet generation
- company enrichment
- duplicate review queue
- Dealflow draft creation
- task creation
- follow-up reminders
- investor reporting
- portfolio monitoring
- dashboard updates
- CRM hygiene checks

## Things To Avoid

- writing to production Notion without dry-run
- relying on screenshots as schema truth
- creating Dealflow records too early
- silently overwriting human-entered data
- using AI output as fact without traceability
- storing secrets in Git
- building a complex platform before the P1 path is validated
- optimizing for tools before clarifying business rules

## Next Steps

Immediate next steps:
1. Review the P1 dry-run output with the Reflexion Capital team.
2. Validate which `DB Sociétés` fields are safe to write.
3. Validate duplicate detection rules.
4. Decide whether P1 should create records directly or require human approval.
5. Prepare the first controlled Notion write test in a sandbox or clearly approved test record.