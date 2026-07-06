# 00 - Current Notion Architecture

## Purpose

This document maps the current visible Notion architecture for the Reflexion Capital workspace.

It is based only on **read-only Notion API discovery**.

The goal is to understand the existing workspace before building any automation.

This document shows:

- Visible databases
- Confirmed database IDs
- Confirmed Data Source IDs
- Confirmed relations between databases
- Where the future Gmail → Notion MVP will connect
- What must remain read-only during the discovery phase

**No Notion content was created, edited, renamed, deleted, or modified.**

---

# Current Confirmed Access

Access is performed through a **Notion Personal Access Token (PAT)**.

The token is used by local PowerShell scripts to communicate with the Notion API.

During the discovery phase, only read-only endpoints were used:

```text
POST /v1/search
GET /v1/databases/{database_id}
GET /v1/data_sources/{data_source_id}
```

The token has access to the primary Reflexion Capital databases required for architecture discovery.

> **Security Note**
>
> The Personal Access Token must never be committed, printed, shared, or stored in documentation.

---

# Current Confirmed Databases

| Database | Database ID | Data Source ID | MVP Relevance |
|-----------|-------------|----------------|---------------|
| DB Sociétés | `2d932d8a-4e7c-80f6-a803-c53c271bf3e0` | `2d932d8a-4e7c-806f-9e90-000b1e8e0441` | ⭐ Core MVP database |
| DB Dealflow | `2d932d8a-4e7c-808b-b015-fd25d37be772` | `2d932d8a-4e7c-8043-862a-000ba7d26e94` | Read-only (Phase 1) |
| DB Events Startups | `2e132d8a-4e7c-80bb-a021-d4a02e4dd3d2` | `2e132d8a-4e7c-8031-adea-000bc0cf3762` | Later |
| DB Operating Partners | `2e632d8a-4e7c-80d9-af32-eba7c600d593` | `2e632d8a-4e7c-80a2-8e52-000b049625d9` | Later |
| DB Investisseurs | `2d932d8a-4e7c-80e1-a328-d8d8360d491b` | `2d932d8a-4e7c-801d-a725-000ba87f8a52` | Later |
| DB M&A | `2e932d8a-4e7c-8053-ab33-ff2e5917b050` | `2e932d8a-4e7c-805a-9c7e-000b61a221a4` | Later |
| DB Rapports et datas | `2d932d8a-4e7c-803d-afc9-f11d89d48ede` | `2d932d8a-4e7c-80d6-a4a7-000b68d62742` | Later |
| DB Tâches | `2df32d8a-4e7c-8022-9d30-ddd5981335d3` | `2df32d8a-4e7c-80c7-ba25-000b5ddcadc5` | Later |
| DB contacts M&A | `2ed32d8a-4e7c-80a8-aa5d-f4c8c604d624` | `2ed32d8a-4e7c-8054-ab5b-000b4b72bcce` | Later |

---

# Current Confirmed Relationship

The most important confirmed relation for the MVP is:

```text
DB Dealflow.Société
        │
        ▼
DB Sociétés
```

The reverse relation also exists:

```text
DB Sociétés.Dealflow
        │
        ▼
DB Dealflow
```

This confirms that **companies** and **deal opportunities** are structurally linked.

---

# Architecture Diagram

```mermaid
flowchart TD

    Workspace["Reflexion Capital<br/>Notion Workspace"]

    PAT["Personal Access Token<br/>Read-only Discovery"]
    API["Notion API"]
    Local["Local VS Code Project"]
    Scripts["PowerShell Discovery Scripts"]
    Docs["Markdown Documentation<br/>Mermaid Diagrams"]

    Societes["DB Sociétés<br/>Central Company Database"]
    Dealflow["DB Dealflow<br/>Investment Pipeline"]
    Events["DB Events Startups"]
    Ops["DB Operating Partners"]
    Investors["DB Investisseurs"]
    MA["DB M&A"]
    Reports["DB Rapports et datas"]
    Tasks["DB Tâches"]
    ContactsMA["DB contacts M&A"]

    Workspace --> Societes
    Workspace --> Dealflow
    Workspace --> Events
    Workspace --> Ops
    Workspace --> Investors
    Workspace --> MA
    Workspace --> Reports
    Workspace --> Tasks
    Workspace --> ContactsMA

    Dealflow -->|"Société"| Societes
    Societes -->|"Dealflow"| Dealflow

    Events -->|"🏭 Sociétés"| Societes
    Investors -->|"Portefeuille"| Societes
    Ops -->|"Sociétés Ref"| Societes
    Reports -->|"Société"| Societes
    Societes -->|"Data"| Reports
    Societes -->|"Investisseurs"| Investors
    Societes -->|"Operating Partners"| Ops
    Societes -->|"Tâches"| Tasks
    Tasks -->|"🏭 Projet"| Societes

    Dealflow -->|"Contact M&A"| ContactsMA
    ContactsMA -->|"Contact M&A"| Dealflow
    Dealflow -->|"💼 DB M&A"| MA
    MA -->|"Deals"| Dealflow
    MA -->|"Contacts"| ContactsMA
    ContactsMA -->|"💼 DB M&A"| MA

    PAT --> API
    API --> Workspace

    Local --> Scripts
    Scripts --> API
    Local --> Docs

    FutureMVP["Future MVP<br/>Gmail → Notion Company Creation<br/>(Not Built Yet)"]

    FutureMVP -.-> Local
    FutureMVP -.-> Societes
    FutureMVP -.-> Dealflow

    classDef core fill:#e8f3ff,stroke:#2563eb,stroke-width:2px,color:#111827
    classDef supporting fill:#f8fafc,stroke:#64748b,stroke-width:1px,color:#111827
    classDef local fill:#ecfdf5,stroke:#059669,stroke-width:2px,color:#111827
    classDef future fill:#fff7ed,stroke:#ea580c,stroke-width:2px,stroke-dasharray:5 5,color:#111827
    classDef access fill:#fef2f2,stroke:#dc2626,stroke-width:2px,color:#111827

    class Societes,Dealflow core
    class Events,Ops,Investors,MA,Reports,Tasks,ContactsMA supporting
    class Local,Scripts,Docs local
    class FutureMVP future
    class PAT,API access
```

---

# What This Means in Business Terms

`DB Sociétés` is the central company database.

Most operational databases connect back to it:

- Dealflow links investment opportunities to companies.
- Events Startups links startup events to companies.
- Investisseurs links investors and portfolios to companies.
- Operating Partners links advisors and operators to companies.
- Rapports et datas stores reports and research connected to companies.
- Tâches stores operational work related to companies.
- M&A databases manage transactions and related contacts.

This confirms that the Reflexion Capital workspace is **company-centric**.

For the MVP, the first automation target should be:

```text
Gmail Email
      │
      ▼
Extract Company
      │
      ▼
DB Sociétés
```

Dealflow should remain untouched until the business rules are fully understood.

---

# What This Means in Technical Terms

The Notion workspace is composed of databases.

Each database has:

- Database ID
- Data Source ID
- Properties
- Relation properties connecting to other databases

The most important technical discovery is:

```text
DB Dealflow
      │
Relation Property: Société
      │
      ▼
DB Sociétés
```

Therefore, any future Dealflow automation must reference an existing company inside **DB Sociétés**.

For MVP Phase 1, only **DB Sociétés** should be targeted.

---

# What Is Confirmed

Confirmed through read-only API calls:

- The Personal Access Token authenticates successfully.
- The token can access the listed Reflexion Capital databases.
- DB Sociétés exists.
- DB Dealflow exists.
- Both databases expose Data Source IDs.
- `DB Dealflow.Société` points to `DB Sociétés`.
- `DB Sociétés.Dealflow` points back to `DB Dealflow`.
- Multiple supporting databases relate to `DB Sociétés`.
- `DB Sociétés` is the structural center of the visible workspace.

---

# What Is Assumption

### Assumption 1

`DB Sociétés` is the canonical company database.

**Reason**

The relation graph strongly suggests this, but governance rules have not yet been confirmed.

---

### Assumption 2

`DB Dealflow` should remain read-only during MVP Phase 1.

**Reason**

The MVP objective is company creation and enrichment.
Automatic Dealflow creation requires validated business rules.

---

### Assumption 3

The supporting databases are part of the broader operational platform.

**Reason**

Their names and relationships suggest this, but their workflows have not yet been fully documented.

---

### Assumption 4

The visible API structure is not necessarily the entire workspace.

**Reason**

The Notion API only returns objects accessible to the current integration.

---

# What Is Not Built Yet

The following components do not yet exist:

- Gmail API integration
- Email ingestion
- Email parsing
- Company extraction
- Duplicate detection
- Notion write operations
- Company creation
- Company updates
- Gmail metadata logging
- Dealflow automation
- Scoring engine
- Dashboard
- PDF extraction
- Google Drive integration

The project remains in the **discovery and documentation phase**.

---

# Safety Rules

Before writing anything to Notion:

1. Confirm the Database ID.
2. Confirm the Data Source ID.
3. Confirm property names.
4. Confirm property IDs.
5. Confirm relation targets.
6. Never expose or commit the Personal Access Token.
7. Never create Select options automatically.
8. Never write to Formula or Rollup properties.
9. Always execute a dry-run first.
10. Log every planned modification.
11. Require explicit human approval before production writes.
12. Test with fake data before touching production.

---

# Next Questions to Answer

Before implementation begins:

1. Which `DB Sociétés` properties are safe for the MVP?
2. Which property should be used for duplicate detection?
3. Should duplicates be detected using:
   - Company name?
   - Website?
   - Domain?
   - Sender email?
   - A combination?
4. Should Gmail metadata be stored in existing properties or new ones?
5. Is storing the Gmail Message ID acceptable?
6. Should the MVP update existing companies or only create new ones?
7. Should Dealflow remain read-only until Phase 2?
8. Who approves production writes?
9. Should a dedicated sandbox database be created?
10. What qualifies as a relevant company email? 