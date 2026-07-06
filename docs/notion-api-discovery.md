# Notion API Discovery

## Purpose

This document explains how we connected to the Reflexion Capital Notion workspace and discovered the live schemas for:

- DB Sociétés
- DB Dealflow

The goal was to understand the real Notion structure before building the Gmail -> Notion MVP.

This discovery is read-only. It does not create, update, delete, rename, or modify Notion data.

## Why This Matters

The MVP will eventually create or update company records in Notion. Before writing anything, we need to know:

- exact database IDs
- exact data source IDs
- exact property names
- exact property types
- allowed select options
- relation fields
- which fields are safe to write
- which fields must not be touched

Screenshots and existing `.skill` files are useful context, but the live Notion API schema is the source of truth.

## Authentication

We first tried an internal connection token, but the API could not see the relevant databases.

The working solution was a Personal Access Token scoped to the Reflexion Capital workspace.

The token is stored locally in `.env`:

```env
NOTION_TOKEN=ntn_xxx
NOTION_SOCIETES_DATABASE_ID=2d932d8a4e7c80f6a803c53c271bf3e0
NOTION_DEALFLOW_DATABASE_ID=2d932d8a4e7c808bb015fd25d37be772

## Danger !!!
Never commit .env.

## Final Valid IDs

### DB Sociétés 

Database ID:
2d932d8a-4e7c-80f6-a803-c53c271bf3e0

Data source ID
2d932d8a-4e7c-806f-9e90-000b1e8e0441

### DB Dealflow 

Database ID:
2d932d8a-4e7c-808b-b015-fd25d37be772

Data source ID
2d932d8a-4e7c-8043-862a-000ba7d26e94


### Database ID vs Data Source ID

Notion now separates database containers from data sources.
Database ID = container visible in Notion URL
Data source ID = actual table/schema inside the database

To retrieve schema:
database ID -> GET /v1/databases/{database_id}
data_sources[0].id -> GET /v1/data_sources/{data_source_id}

## Scripts
Run Scripts in this order:
.\scripts\notion\01-load-env.ps1
.\scripts\notion\02-test-token.ps1
.\scripts\notion\03-find-databases.ps1
.\scripts\notion\04-get-schemas.ps1
.\scripts\notion\05-get-select-options.ps1



## Script Purposes

### 01-load-env.ps1
**Purpose**

Loads the `.env` variables into the current PowerShell session.

**Why it exists**

- Reads environment variables from the local `.env` file.
- Makes the Notion Personal Access Token available to the other scripts.
- Prevents hardcoding secrets inside the source code.

---

### 02-test-token.ps1
**Purpose**

Verifies that the Notion token is valid and has access to at least one object.

**Why it exists**

- Confirms the token is correctly loaded.
- Checks authentication before running more complex scripts.
- Quickly identifies authentication problems.

---

### 03-find-databases.ps1
**Purpose**

Searches every Notion database visible to the integration.

**Outputs**

- Database title
- Database ID
- Database URL

**Why it exists**

- Discovers which databases are accessible.
- Helps verify that the integration has the expected permissions.
- Provides the IDs required for future API requests.

---

### 04-get-schemas.ps1
**Purpose**

Retrieves the complete schema of:

- **DB Sociétés**
- **DB Dealflow**

**Outputs**

- Property names
- Property types
- Property IDs
- Relation targets
- Database metadata

**Why it exists**

- Understands the database structure before attempting any write operations.
- Prevents sending invalid payloads.
- Serves as the foundation for future automation.

---

### 05-get-select-options.ps1
**Purpose**

Retrieves every available option for all **Select** and **Multi-select** properties.

**Why it exists**

- Prevents sending invalid option values.
- Ensures future automations use existing Notion options.
- Avoids unnecessary API validation errors.

---

# Errors We Debugged

## 401 Unauthorized

### Meaning

The authentication failed.

Possible causes:

- Invalid token
- Revoked token
- Malformed token
- Token not loaded into the current session

### Fix

- Reload `.env`
- Verify the token prefix (without exposing the full token)
- Generate or copy a fresh Personal Access Token if necessary

---

## 404 Object Not Found

### Meaning

Either:

- The object ID is incorrect
- The integration does not have permission to access the object

### Our case

The integration connection existed but had no effective access to the requested content.

---

## 400 Deprecated API

### Meaning

The request was using an outdated API endpoint or version.

### Fix

Migrated from the old **database endpoint** to the newer **database → data source** flow.

---

# Business Understanding

## DB Sociétés

The canonical database that stores companies.

Each company should exist only once.

---

## DB Dealflow

Represents the investment pipeline.

Each record corresponds to an investment opportunity involving a company.

---

## Confirmed Relationship

```
DB Dealflow
      │
      │ Société
      ▼
DB Sociétés
```

Meaning:

- A company exists first.
- Dealflow records reference an existing company.
- The company database is the source of truth.

---

# MVP Impact

This milestone unlocks the next design stage.

```
Gmail Email
      │
      ▼
Extract Company Candidate
      │
      ▼
Duplicate Detection
      │
      ▼
Minimal DB Sociétés Payload
      │
      ▼
Dry-run Preview
      │
      ▼
Human Approval
      │
      ▼
Write to Notion (Later)
```

---

## Minimum Likely DB Sociétés Fields

- Nom
- URL
- Stage
- Campaign
- Quick Update
- Activité *(only when confidently extracted)*

---

## Fields to Avoid Initially

- Financial metrics
- Rollup properties
- Formula properties
- Dealflow relation
- Internal helper fields
- Refusal / stage fields that are not explicitly approved

---

# Safety Rules

Before writing **anything** to Notion:

- Confirm the Database ID.
- Confirm the Data Source ID.
- Confirm all property names.
- Confirm Select and Multi-select options.
- Check for duplicates.
- Run a dry-run mode first.
- Log every planned modification.
- Ask for explicit human approval.
- Write only to a test/sandbox environment first.
- Never commit the `.env` file or expose secrets.

---

# Next Step

Design the MVP data contract before writing any production code.

## Objects to Define

### Raw Email Object

Represents the untouched email received from Gmail.

---

### Parsed Email Object

Represents the structured information extracted from the email.

---

### CompanyCandidate Object

Represents the normalized company information before interacting with Notion.

---

### DB Sociétés Minimal Payload

Defines the minimum valid payload required to create or update a company record.

---

### Duplicate Detection Rules

Specify how existing companies are identified.

Examples may include:

- Company name
- Website
- Domain
- Email domain
- Other unique identifiers

---

### Dry-run Output Format

Define a preview object showing exactly what would be written to Notion without performing any modification.

This preview should include:

- Existing record (if found)
- New values
- Modified values
- Missing fields
- Validation warnings
- Final payload ready for approval

