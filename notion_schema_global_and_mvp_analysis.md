# Notion Schema Global And MVP Analysis

## Executive Summary

This document explains what I discovered about the Reflexion Capital Notion workspace and how it connects to the first MVP: a Gmail-to-Notion automation that creates or updates company records in `DB Sociétés`.

The key achievement is that I moved from assumptions to live schema truth.
I successfully connected to the Reflexion Capital workspace through the Notion API using a Personal Access Token, retrieved the real schema for `DB Sociétés` and `DB Dealflow`, and confirmed the technical relationship between them.

The most important business rule is now technically confirmed:

```text
DB Sociétés is the company master database.
DB Dealflow is an opportunity/deal pipeline.
DB Dealflow links back to DB Sociétés through the relation property "Société".
```

The MVP should start with `DB Sociétés` only. Dealflow automation should come later, after explicit business rules and validation.

---

## Global Properties View

### DB Sociétés

`DB Sociétés` is the canonical company database. It stores company identity, business information, sourcing context, ownership, CRM stage, investment metrics, and links to other Reflexion Capital workflows.

Database ID:

```text
2d932d8a-4e7c-80f6-a803-c53c271bf3e0
```

Data source ID:

```text
2d932d8a-4e7c-806f-9e90-000b1e8e0441
```

| Property name | Property type | Property ID | Description in simple language | Business meaning | Technical meaning | Useful for MVP? | Why? |
|---|---:|---|---|---|---|---|---|
| `Nom` | `title` | `title` | Main company name. | The identity of the company. | Required Notion title property for each page. | Yes | A company record cannot exist without a name. |
| `URL` | `url` | `n%3B%3BJ` | Company website URL. | Primary company website. | URL field; useful for normalization and deduplication. | Yes | Best practical dedupe key from Gmail/domain extraction. |
| `Linkedin` | `url` | `%5B%5EGt` | LinkedIn company page. | Helps identify company and estimate headcount. | URL field. | Later | Useful enrichment, but not required for first creation. |
| `Activité` | `rich_text` | `Eq%5EX` | Short company description. | What the company does. | Free text field. | Optional | Can be filled only if clearly present in email. |
| `Sector` | `multi_select` | `~saG` | One or more sector tags. | Investment sector classification. | Multi-select with predefined options. | Later | Dangerous to infer automatically at first; wrong option can pollute CRM quality. |
| `Business Model` | `select` | `j%5E%3By` | Business model category. | SaaS, marketplace, services, hardware, etc. | Single select with predefined options. | Later | Useful, but requires confident classification. |
| `Pays` | `select` | `qsUa` | Country. | Company headquarters or primary country. | Single select with predefined country options. | Later | Only fill when reliable. Options include emoji labels and must match exactly. |
| `Ville` | `select` | `YMQv` | City. | Company HQ city. | Single select with predefined city options. | Later | Only fill when reliable and option exists. |
| `Année de création` | `number` | `ibdG` | Founding year. | Company vintage. | Numeric field. | Later | Useful for investment thesis, but usually not in raw Gmail. |
| `#Employees` | `number` | `WqGV` | Number of employees. | Company size. | Numeric field. | Later | Needs source like LinkedIn or email, not core MVP. |
| `ARR (m€)` | `number` | `%40%7DAp` | ARR in millions of euros. | Revenue traction. | Numeric field. | Later | High-value but should not be guessed. |
| `ARR Range (m€)` | `select` | `g_Gt` | ARR bucket. | Quick revenue band. | Single select. | Later | Should be derived only from known ARR. Some options appear polluted. |
| `Croissance YoY (%)` | `number` | `%5EhNW` | Year-over-year growth. | Growth profile. | Numeric field, likely decimal percent convention. | Later | Needs a reliable sourced value. |
| `Funding (m€)` | `number` | `B%3CI%7C` | Total funding raised. | Capital raised. | Numeric field. | Later | Must be sourced; not core company creation. |
| `Funding details` | `rich_text` | `O%5BtT` | Funding round notes. | Financing history. | Free text field. | Later | Useful enrichment, not MVP minimum. |
| `Mgmt` | `rich_text` | `%7Dea%5B` | Management/founders. | Who runs the company. | Free text field. | Later | Needs extraction or enrichment. |
| `Stage` | `select` | `XGm%3B` | Company CRM stage. | Reflexion's current status with the company. | Single select workflow field. | Yes | MVP can safely default new companies to `To Be Contacted` if validated. |
| `Campaign` | `select` | `Id%3CR` | Source/campaign. | How the company entered the pipeline. | Single select. | Optional | For Gmail inbound, likely `Inbound`, but should be validated. |
| `A recontacter` | `select` | `dE%3Az` | Follow-up quarter. | When to contact again. | Single select quarter field. | Later | Useful follow-up automation, but not needed first. |
| `Responsable` | `people` | `j%3A%40v` | Person responsible. | Internal owner. | People/user property. | Later | Needs a reliable user ID and owner rule. |
| `Quick Update` | `rich_text` | `Of%3BC` | Short status/update note. | Human-readable latest context. | Free text field. | Yes | Good place to record Gmail context without overfilling structured fields. |
| `GDrive RC` | `url` | `H%3CiB` | Google Drive folder link. | Deal/company document folder. | URL field. | Later | Drive automation comes after Dealflow rules. |
| `Dealflow` | `relation` | `%7D~%3B%3E` | Links company to Dealflow records. | Shows related investment opportunities. | Relation to `DB Dealflow` data source `2d932d8a-4e7c-8043-862a-000ba7d26e94`. | No | MVP should not create Dealflow automatically. |
| `Investisseurs` | `relation` | `NSyu` | Links company to investors/funds. | Investor relationship context. | Relation to `DB Investisseurs`. | No | Not part of Gmail-company creation MVP. |
| `Operating Partners` | `relation` | `DDsH` | Links operating partners. | Operational support/network. | Relation to `DB Operating Partners`. | No | Out of MVP scope. |
| `Tâches` | `relation` | `Q%5B%7B%3C` | Links tasks. | Follow-up task tracking. | Relation to `DB Tâches`. | Later | Useful later for reminders/follow-ups. |
| `Data` | `relation` | `U%5CMH` | Links to a data database. | Assumption: supporting data or market/metrics records. | Relation to data source `2d932d8a-4e7c-80d6-a4a7-000b68d62742`. | No | Purpose unclear; do not touch without confirmation. |
| `Assigned To` | `email` | `ZXO%3F` | Email assignment field. | Assumption: legacy owner/contact assignment. | Email property. | No | `Responsable` is more likely the real owner field. |
| `Box Key` | `rich_text` | `b%3EVS` | Internal key. | Assumption: internal linking or automation identifier. | Free text field. | No | Dangerous to touch without knowing existing workflows. |
| `All Linked Boxes` | `rich_text` | `Uy%60k` | Aggregated linked boxes. | Assumption: helper or legacy relation summary. | Free text field. | No | Unclear and likely system/helper field. |
| `Priority` | `select` | `aXdk` | Priority tag. | Internal prioritization. | Single select. | Later | Could be useful after qualification, not initial ingestion. |
| `Last Contacted` | `date` | `%3AKBp` | Last contact date. | CRM activity tracking. | Date field. | Later | Requires contact activity logic. |
| `Dernière modification` | `last_edited_time` | `SbFO` | Last modified time. | Audit metadata. | Notion system-managed field. | No | Read-only system field. |
| `Last edited by` | `last_edited_by` | `HwjS` | Last editor. | Audit metadata. | Notion system-managed field. | No | Read-only system field. |
| `EBITDA Cash (%)` | `number` | `AVA%3C` | EBITDA/cash metric. | Profitability indicator. | Numeric field. | Later | Investment metric, not email ingestion minimum. |
| `Employees YoY (%)` | `number` | `FuUi` | Employee growth. | Hiring/team growth signal. | Numeric field. | Later | Needs reliable source. |

### DB Dealflow

`DB Dealflow` is the opportunity pipeline. It tracks specific investment/deal processes and links them back to the canonical company record in `DB Sociétés`.

Database ID:

```text
2d932d8a-4e7c-808b-b015-fd25d37be772
```

Data source ID:

```text
2d932d8a-4e7c-8043-862a-000ba7d26e94
```

| Property name | Property type | Property ID | Description in simple language | Business meaning | Technical meaning | Useful for MVP? | Why? |
|---|---:|---|---|---|---|---|---|
| `Nom` | `title` | `title` | Deal name. | Name of the investment opportunity. | Required Notion title property. | Later | Only needed when creating Dealflow, which is not MVP core. |
| `Société` | `relation` | `i%5C%3D%3D` | Link to company. | Connects deal to canonical company. | Relation to `DB Sociétés` data source `2d932d8a-4e7c-806f-9e90-000b1e8e0441`. | Later | Critical later, but not used for first company-only MVP write. |
| `Société 2` | `rich_text` | `pr%3B%5E` | Text company field. | Assumption: legacy or manual company text. | Free text. | No | Use relation `Société`, not this, unless confirmed. |
| `Stade Dealflow` | `select` | `OPdg` | Deal pipeline stage. | Prospect, meetings, offer, DD, no-go, etc. | Single select workflow field. | Later | Needed only when Dealflow creation is allowed. |
| `Source Dealflow` | `select` | `TFnD` | Source of the deal. | Inbound, banker, partner, outbound, event, etc. | Single select. | Later | Useful when creating Dealflow from Gmail. |
| `Operation` | `select` | `bjqA` | Type of transaction. | Capital raising, LBO, sale, bridge, etc. | Single select. | Later | Requires clear deal intent. |
| `Montant levé (m€)` | `number` | `_gPy` | Amount being raised. | Deal size. | Numeric field. | Later | Requires sourced fundraising amount. |
| `ARR Deal (m€)` | `number` | `%3EN%5Bz` | ARR for this deal. | Revenue at deal time. | Numeric field. | Later | Do not guess. |
| `%Croissance YoY (Deal)` | `number` | `yBOd` | Deal growth metric. | Growth used for investment screening. | Numeric field. | Later | Requires sourced value. |
| `%EBITDA (Deal)` | `number` | `jDEU` | Deal EBITDA margin. | Profitability metric. | Numeric field. | Later | Requires sourced value. |
| `Financement` | `select` | `nMFW` | Funding category. | VC, seed, bootstrap, PE, carveout. | Single select. | Later | Dealflow-only. |
| `Deal Intermédié` | `select` | `e%3Eor` | Whether deal has intermediary. | Banker/intermediary flag. | Single select. | Later | Useful if Gmail identifies banker. |
| `Intermédiaire` | `rich_text` | `%3EclC` | Intermediary name/details. | Banker/advisor context. | Free text. | Later | Dealflow-only. |
| `Répondu (O/N)` | `select` | `oa%5Cm` | Whether RC responded. | Process tracking. | Single select. | No | Operational CRM field; not initial automation. |
| `Raison du refus ` | `select` | `NFpj` | Rejection reason. | Why RC passed. | Single select. Note trailing space in property name. | No | Dangerous to set automatically. |
| `Date de création Deal` | `date` | `UI%3DU` | Deal creation date. | When deal entered pipeline. | Date field. | Later | Dealflow-only. |
| `Date de fermeture` | `date` | `LxcL` | Deal close/reject date. | End of process. | Date field. | No | Should be manually controlled. |
| `Quick Update deal` | `rich_text` | `%60RcJ` | Short deal update. | Human-readable deal context. | Free text. | Later | Could be useful once Dealflow automation exists. |
| `Play EU ` | `select` | `V%5E%5D%3E` | EU expansion flag. | Investment thesis angle. | Single select. Note trailing space in property name. | Later | Requires analysis; not initial creation. |
| `Play US` | `select` | `QgfC` | US expansion flag. | Investment thesis angle. | Single select. | Later | Requires analysis. |
| `Play M&A` | `select` | `gi%5C%7D` | M&A/buildup flag. | Investment thesis angle. | Single select. | Later | Requires analysis. |
| `Contact M&A` | `relation` | `%7Cr%3Af` | Link to M&A contact. | M&A network context. | Relation to contacts M&A database. | No | Out of MVP scope. |
| `💼 DB M&A` | `relation` | `LuKz` | Link to M&A database. | M&A workflow relation. | Relation to `DB M&A`. | No | Out of MVP scope. |
| `Activité Deal` | `rollup` | `klXA` | Pulled company activity. | Deal view of company description. | Rollup through relation. | No | Derived field, do not write. |
| `Pays Deal` | `rollup` | `Cqk%3B` | Pulled company country. | Deal view of geography. | Rollup through relation. | No | Derived field, do not write. |
| `Sector Deal` | `rollup` | `ISJd` | Pulled company sector. | Deal view of sector. | Rollup through relation. | No | Derived field, do not write. |
| `Responsable Deal` | `rollup` | `Pb%5E~` | Pulled company owner. | Deal owner context. | Rollup through relation. | No | Derived field, do not write. |
| `Stade Société (FYI)` | `rollup` | `mY%3Db` | Pulled company stage. | Read-only company status context. | Rollup through relation. | No | Derived field, do not write. |
| `#jours process` | `formula` | `%40JO%3A` | Days in process. | Pipeline timing. | Formula field. | No | Computed by Notion, do not write. |
| `Box Key` | `rich_text` | `oXnn` | Internal key. | Assumption: helper/legacy identifier. | Free text. | No | Unclear; do not touch. |

---

## Global Database Understanding

### What Each Database Represents

`DB Sociétés` is the master list of companies. A company can be a startup, prospect, portfolio company, rejected company, or company to monitor. It is the canonical identity layer.

`DB Dealflow` is the investment opportunity pipeline. It tracks a specific transaction or opportunity involving a company: capital raise, LBO, bridge, sale, secondary, etc.

In business terms:

```text
DB Sociétés = who the company is.
DB Dealflow = what investment opportunity exists around that company.
```

### How The Two Databases Are Related

The relation is explicit and bidirectional:

```text
DB Dealflow.Société -> DB Sociétés
DB Sociétés.Dealflow -> DB Dealflow
```

Technically:

- `DB Dealflow` property `Société` is a relation to `DB Sociétés`.
- `DB Sociétés` property `Dealflow` is a relation to `DB Dealflow`.

This confirms the rule already described by the team:

```text
Create or identify the company first.
Only then create or link a Dealflow opportunity.
```

### Structural Properties

Structural fields define links, computed values, and Notion system metadata.

Examples in `DB Sociétés`:

- `Nom`
- `Dealflow`
- `Data`
- `Investisseurs`
- `Operating Partners`
- `Tâches`
- `Dernière modification`
- `Last edited by`

Examples in `DB Dealflow`:

- `Nom`
- `Société`
- rollups like `Activité Deal`, `Pays Deal`, `Sector Deal`
- formula `#jours process`

These fields should usually be read before they are written. Some cannot be written directly.

### Business Fields

Business fields capture investment-relevant information.

In `DB Sociétés`:

- `Activité`
- `Sector`
- `Business Model`
- `Pays`
- `Ville`
- `ARR (m€)`
- `Funding (m€)`
- `Mgmt`
- `Stage`
- `Campaign`

In `DB Dealflow`:

- `Operation`
- `Stade Dealflow`
- `Source Dealflow`
- `Montant levé (m€)`
- `ARR Deal (m€)`
- `%Croissance YoY (Deal)`
- `%EBITDA (Deal)`
- `Financement`

### Automation-Related Properties

These fields are especially relevant to future automation:

- `URL` for company deduplication.
- `Quick Update` for traceable email context.
- `Stage` for company workflow state.
- `Campaign` for sourcing.
- `Société` relation for Dealflow linking.
- `Source Dealflow` for deal origin.
- `GDrive RC` for later Drive folder linking.
- `Tâches` for later reminders/follow-ups.

### Legacy, Optional, Or Unclear Properties

The following are unclear or likely helper/legacy fields:

- `Box Key`
- `All Linked Boxes`
- `Société 2`
- `Data`
- `Assigned To`

**Assumption:** these fields may support historical automations, linked systems, templates, or manual workflows. They should not be changed until someone from Reflexion Capital confirms their purpose.

### Dangerous Properties To Touch Without Confirmation

Do not write to these automatically yet:

- `Raison du refus `
- `Date de fermeture`
- `Stage`
- `Stade Dealflow`
- `Responsable`
- `Responsable Deal`
- all rollups
- all formulas
- relation fields other than explicitly approved relation links
- helper fields like `Box Key`

Reason: these fields affect team workflow, pipeline reporting, or computed business state.

---

## MVP-Focused Analysis

### What The MVP Is Trying To Achieve

The first MVP should do one narrow thing:

```text
When a relevant company email arrives, create or update a company page in DB Sociétés.
```

It should not create Dealflow automatically yet.

The first version should be boring, explicit, and safe:

- parse email
- extract company name and domain
- check if company already exists
- create or update only safe fields
- log what happened
- run dry-run before write

### Minimum Properties Required

Minimum viable company creation:

- `Nom`
- `URL` if available
- `Stage`
- `Campaign` if known or defaulted
- `Quick Update`

### Nice-To-Have Properties

- `Activité`
- `Linkedin`
- `Pays`
- `Ville`
- `Business Model`
- `Sector`

Only fill if evidence is clear and option exists.

### Properties To Ignore For Now

- financial metrics
- headcount
- funding details
- Google Drive links
- investor relations
- task relations
- operating partner relations
- Dealflow relation

### Properties To Never Modify Automatically Yet

- Notion system fields
- formulas
- rollups
- refusal reasons
- process close dates
- internal helper keys
- owner/responsable fields unless an owner rule is explicitly approved

### MVP Property Selection

| Database | Property name | Property type | MVP role | Required / Optional / Ignore / Never touch | Reason | Example value |
|---|---|---:|---|---|---|---|
| DB Sociétés | `Nom` | `title` | Company identity | Required | Required to create a Notion page. | `Acme AI` |
| DB Sociétés | `URL` | `url` | Website and dedupe key | Optional but strongly recommended | Domain is the best dedupe signal. | `https://acme.ai` |
| DB Sociétés | `Stage` | `select` | Initial CRM state | Required if creating | Gives team a workflow status. | `To Be Contacted` |
| DB Sociétés | `Campaign` | `select` | Source of lead | Optional | Gmail inbound can map to `Inbound`, but confirm business rule. | `Inbound` |
| DB Sociétés | `Quick Update` | `rich_text` | Human-readable email context | Optional but recommended | Gives traceability without overfilling structured fields. | `Inbound founder email received 2026-07-01.` |
| DB Sociétés | `Activité` | `rich_text` | Short description | Optional | Fill only if email clearly states what company does. | `Vertical SaaS for logistics teams.` |
| DB Sociétés | `Linkedin` | `url` | Enrichment | Ignore initially | Requires web search or manual extraction. | `https://linkedin.com/company/acme` |
| DB Sociétés | `Sector` | `multi_select` | Classification | Ignore initially | Risk of wrong sector or polluted option. | `Artificial Intelligence` |
| DB Sociétés | `Business Model` | `select` | Business classification | Ignore initially | Needs confidence. | `SaaS` |
| DB Sociétés | `Pays` | `select` | Geography | Ignore initially | Options include exact labels; must match. | `France 🇫🇷` |
| DB Sociétés | `Ville` | `select` | City | Ignore initially | Must match existing options. | `Paris` |
| DB Sociétés | `ARR (m€)` | `number` | Revenue metric | Ignore initially | Never guess financial metrics. | `2.5` |
| DB Sociétés | `Funding (m€)` | `number` | Funding metric | Ignore initially | Needs sourced data. | `4.0` |
| DB Sociétés | `Dealflow` | `relation` | Link to deals | Never touch for MVP | MVP must not create/link Dealflow automatically. | Relation to deal page |
| DB Dealflow | `Société` | `relation` | Link deal to company | Ignore initially | Needed later only when Dealflow rule exists. | Relation to Acme company |
| DB Dealflow | `Nom` | `title` | Deal identity | Ignore initially | No Dealflow creation in MVP. | `Acme AI - 2026` |
| DB Dealflow | `Stade Dealflow` | `select` | Pipeline status | Never touch initially | Changes investment pipeline state. | `Prospect` |
| DB Dealflow | `Source Dealflow` | `select` | Deal source | Ignore initially | Use only when creating deal. | `Inbound Mail` |
| DB Dealflow | `Operation` | `select` | Deal type | Ignore initially | Needs explicit deal intent. | `Capital raising` |
| DB Dealflow | rollups/formulas | `rollup/formula` | Derived data | Never touch | Notion computes them. | N/A |

---

## MVP Workflow Mapping

### Step 1: Source Input

Input:

- Gmail email
- later: PDF
- later: pitch deck
- later: forwarded email thread

Action:

- collect raw content and metadata

Output:

- raw email object

Notion properties involved:

- none yet

What could fail:

- email is irrelevant
- email has no company
- attachment is unreadable
- sender domain is generic, such as Gmail or Outlook

Validation:

- classify input as relevant or irrelevant before Notion write

### Step 2: Extraction

Input:

- raw email object

Action:

- extract sender
- subject
- body text
- possible company name
- possible URL/domain
- Gmail message/thread ID

Output:

- parsed email object

Notion properties involved:

- potential `Nom`
- potential `URL`
- potential `Quick Update`

What could fail:

- ambiguous company name
- no website
- multiple companies in one email
- forwarded thread noise

Validation:

- confidence score
- evidence list
- dry-run preview

### Step 3: Normalized Company Data

Input:

- parsed email object

Action:

- normalize domain
- normalize company name
- remove tracking URLs
- identify source type

Output:

- `CompanyCandidate`

Example:

```json
{
  "company_name": "Acme AI",
  "website": "https://acme.ai",
  "domain": "acme.ai",
  "source": "Inbound",
  "evidence": ["email signature", "website link in body"]
}
```

Notion properties involved:

- `Nom`
- `URL`
- `Campaign`
- `Quick Update`

What could fail:

- wrong domain
- personal email instead of company domain
- company already exists under another name

Validation:

- search `DB Sociétés` by URL/domain
- search by normalized company name

### Step 4: DB Sociétés

Input:

- `CompanyCandidate`

Action:

- query existing companies
- if duplicate found, update only safe trace fields or skip
- if no duplicate found, create a minimal company page

Output:

- Notion company page ID

Notion properties involved:

- `Nom`
- `URL`
- `Stage`
- `Campaign`
- `Quick Update`
- optional `Activité`

What could fail:

- duplicate not detected
- property name mismatch
- select option mismatch
- write accidentally changes production workflow

Validation:

- schema loaded from API
- dry-run payload preview
- exact option validation
- human approval

### Step 5: DB Dealflow

Input:

- company page
- deal-specific evidence

Action:

- only later, create/link Dealflow if rules are approved

Output:

- optional Dealflow page linked through `Société`

Notion properties involved:

- `Société`
- `Nom`
- `Stade Dealflow`
- `Source Dealflow`
- `Operation`

What could fail:

- creating deals for non-deals
- wrong stage
- wrong relation
- duplicate deal

Validation:

- explicit business rule
- existing Dealflow search
- human approval

### Step 6: Scoring / Follow-Up / Dashboard

Input:

- structured company/deal records

Action:

- compute or assist with follow-ups, scoring, dashboards

Output:

- tasks, dashboard status, investment notes

Notion properties involved:

- `Tâches`
- `A recontacter`
- `Priority`
- `Stage`
- Dealflow stages

What could fail:

- scoring based on incomplete data
- AI inventing facts
- dashboards polluted by wrong statuses

Validation:

- source every metric
- keep AI suggestions separate from facts
- require human approval for workflow state changes

---

## Automation Logic

### Can Be Automated Safely Later

Reading:

- database schema
- select options
- existing company pages
- existing Dealflow pages

Detection:

- duplicate company by URL/domain
- duplicate company by normalized name
- duplicate Gmail thread/message ID if metadata fields are added

Drafting:

- draft company creation payload
- draft Quick Update text
- draft Dealflow proposal without writing

Writing, after validation:

- create minimal DB Sociétés record
- update `Quick Update`
- update missing `URL`
- link `Société` to Dealflow when approved
- add source links or extracted notes
- trigger follow-up tasks after rule approval

### Should Not Be Automated Yet

- automatic Dealflow creation
- automatic rejection reasons
- automatic financial metrics from weak sources
- automatic sector/business model classification without validation
- overwriting `Stage`
- overwriting `Responsable`
- creating select options
- touching formula/rollup/system fields
- uploading Drive documents before folder rules exist

---

## Safety Rules Before Writing To Notion

Before any write operation:

- [ ] Confirm database ID.
- [ ] Confirm data source ID.
- [ ] Confirm property names.
- [ ] Confirm property IDs if using IDs.
- [ ] Confirm relation targets.
- [ ] Confirm select options.
- [ ] Check duplicate by domain.
- [ ] Check duplicate by company name.
- [ ] Check duplicate by Gmail metadata if available.
- [ ] Build dry-run payload.
- [ ] Log every planned change.
- [ ] Ask for human approval.
- [ ] Write only to sandbox/test first.
- [ ] Verify result manually in Notion.
- [ ] Never touch production before validation.
- [ ] Never commit `.env`.
- [ ] Never paste tokens into chat.

Strict production rule:

```text
No write to Reflexion production Notion until dry-run output is reviewed and approved.
```

---

## Diagrams

### Current Notion Architecture

```text
Reflexion Capital Notion Workspace
|
+-- DB Sociétés
|   |
|   +-- company records
|   +-- company metrics
|   +-- company CRM stage
|   +-- relations to tasks, dealflow, investors, data
|
+-- DB Dealflow
|   |
|   +-- deal/opportunity records
|   +-- pipeline stages
|   +-- deal metrics
|   +-- relation back to DB Sociétés
|
+-- DB Investisseurs
+-- DB Tâches
+-- DB M&A
+-- other databases
```

### DB Sociétés And DB Dealflow Relation

```text
DB Sociétés
-----------
Nom: Acme AI
URL: https://acme.ai
Stage: To Be Contacted
Dealflow: [Acme AI - 2026]

        ^
        |
        | relation
        |

DB Dealflow
-----------
Nom: Acme AI - 2026
Société: Acme AI
Stade Dealflow: Prospect
Operation: Capital raising
```

### MVP Data Flow

```text
Gmail email
    |
    v
Parse email metadata and body
    |
    v
Extract company candidate
    |
    v
Normalize company name and domain
    |
    v
Search DB Sociétés for duplicate
    |
    +-- found --> skip or safe update
    |
    +-- not found --> create minimal DB Sociétés page
```

### Future Automation Flow

```text
Gmail / PDF / Pitch Deck
        |
        v
Extraction layer
        |
        v
Structured data
        |
        +--> DB Sociétés
        |
        +--> DB Dealflow, only if validated deal rule exists
        |
        +--> Google Drive folder, only for real deals
        |
        +--> Tasks / follow-ups
        |
        +--> dashboards / scoring / reporting
```

### Safe Write Pipeline

```text
Proposed change
      |
      v
Validate schema
      |
      v
Validate select options
      |
      v
Check duplicates
      |
      v
Dry-run payload
      |
      v
Human approval
      |
      v
Write to sandbox/test
      |
      v
Verify result
      |
      v
Production write, only after approval
```

---

## Final Recommendations

### Top 10 Things You Must Understand

1. `DB Sociétés` is the company source of truth.
2. `DB Dealflow` is not the company database; it is the opportunity pipeline.
3. A company should exist before a Dealflow record.
4. Notion schema is different from Notion page data.
5. Database IDs and data source IDs are different.
6. Select values must match exactly.
7. Some select options are polluted or duplicated.
8. Rollups and formulas should not be written manually.
9. API access working does not mean writes are safe.
10. The first MVP should write the smallest safe payload possible.

### Top 10 Mistakes To Avoid

1. Creating Dealflow automatically from every email.
2. Guessing financial metrics.
3. Creating new select options by typo.
4. Using `.skill` assumptions instead of live schema.
5. Confusing `URL` with old `userDefined:URL`.
6. Writing to rollup/formula/system fields.
7. Overwriting manual CRM fields.
8. Creating duplicate companies.
9. Committing `.env`.
10. Letting AI-generated facts enter Notion as truth without source validation.

### Next 5 Concrete Tasks

1. Define 5 to 10 fake Gmail examples.
2. Define the parsed email object.
3. Define the `CompanyCandidate` object.
4. Define the minimal DB Sociétés dry-run payload.
5. Define duplicate detection rules before writing any code that creates pages.

### Exact Next Prompt To Give Codex

```text
We have completed Notion schema discovery. Stay guidance-only unless I explicitly approve file edits.

Help me design the MVP data contract before coding:
1. raw email object
2. parsed email object
3. CompanyCandidate object
4. DB Sociétés minimal payload
5. duplicate detection rules
6. dry-run output format

Use the live schema from notion_schema_global_and_mvp_analysis.md as source of truth.
Do not write code yet.
```

---

## Glossary

**API**  
A way for code to communicate with another system, here Notion.

**Personal Access Token**  
A secret token that lets scripts access Notion using your authorized workspace permissions.

**Database ID**  
The identifier for a Notion database container.

**Data Source ID**  
The identifier for the actual table/schema inside a Notion database.

**Page ID**  
The identifier for one Notion page or one database row.

**Property**  
A field/column in a Notion database.

**Property ID**  
Notion's internal identifier for a property. It may look encoded, such as `n%3B%3BJ`.

**Schema**  
The structure of a database: fields, types, options, and relations.

**Property Value**  
The actual value in a specific page, such as `URL = https://acme.ai`.

**Relation**  
A Notion property that links pages from one database to pages in another database.

**Rollup**  
A derived field that pulls information through a relation.

**Formula**  
A computed field maintained by Notion.

**Select**  
A single-choice dropdown field.

**Multi-select**  
A field that can hold multiple tags.

**Dry-run**  
A mode where the system shows what it would write, but does not write anything.

**Canonical Database**  
The source of truth for an object type. In this project, `DB Sociétés` is canonical for companies.

**Assumption**  
A statement that seems likely from schema/context but has not been confirmed by business users or actual data inspection.
