# P1 Batch Dry-Run Report

Scope: Gmail email samples -> Notion DB Societes dry-run.
Write mode: disabled.

## Summary

- Emails processed: 3
- create: 1
- update: 1
- human_review: 1

## Email Results

### 001-new-company.txt

- Subject: Introduction - NewCo AI
- Sender: marie@newco.ai
- Extracted company: NewCo AI
- Domain: newco.ai
- Operation: create
- Duplicate status: no_match
- Explanation: No matching domain or similar company name found.

<details>
<summary>Full dry-run detail</summary>

```text
P1 DRY RUN - Gmail to Notion Societes

Input email:
- File: samples\emails\001-new-company.txt
- Sender: marie@newco.ai
- Subject: Introduction - NewCo AI
- Date: 2026-07-03

Extracted company:
- Name: NewCo AI
- Website: https://newco.ai
- Domain: newco.ai
- Activity: NewCo AI développe une plateforme SaaS d'automatisation des workflows financiers pour les équipes  finance et direction.
- ARR mEUR: 2.4
- ARR range mEUR: 2 - 5
- Growth YoY percent: 85.0

Duplicate check:
- Status: no_match
- Recommended action: create
- Explanation: No matching domain or similar company name found.
- Matches:
  - none

Planned Notion action:
- Target database: DB Societes
- Operation: create
- Write enabled: false
- Safe-to-write fields: Nom, URL, Activité, Quick Update
- Suggested-only fields: ARR (m€), ARR Range (m€), Croissance YoY (%), Stage, Responsable
- Blocked fields: Dealflow, Investisseurs, Tâches, Operating Partners, Data, Box Key, All Linked Boxes, Dernière modification, Last edited by

Safety notes:
- WRITE_ENABLED=false: no Notion write will be executed.
- No duplicate detected: create candidate can be prepared.
- Dealflow is read-only in P1.
```

</details>

### 002-existing-company.txt

- Subject: Docify - update and intro
- Sender: alex@docify.com
- Extracted company: Docify
- Domain: docify.com
- Operation: update
- Duplicate status: strong_match
- Explanation: Found existing company with same normalized domain.

<details>
<summary>Full dry-run detail</summary>

```text
P1 DRY RUN - Gmail to Notion Societes

Input email:
- File: samples\emails\002-existing-company.txt
- Sender: alex@docify.com
- Subject: Docify - update and intro
- Date: 2026-07-03

Extracted company:
- Name: Docify
- Website: https://www.docify.com
- Domain: docify.com
- Activity: Docify aide les équipes juridiques et financières à automatiser la génération, la revue et le suivi de documents.
- ARR mEUR: not found
- ARR range mEUR: not found
- Growth YoY percent: not found

Duplicate check:
- Status: strong_match
- Recommended action: update
- Explanation: Found existing company with same normalized domain.
- Matches:
  - Docify (same_domain, confidence=high)

Planned Notion action:
- Target database: DB Societes
- Operation: update
- Write enabled: false
- Safe-to-write fields: Nom, URL, Activité, Quick Update
- Suggested-only fields: Stage, Responsable
- Blocked fields: Dealflow, Investisseurs, Tâches, Operating Partners, Data, Box Key, All Linked Boxes, Dernière modification, Last edited by

Safety notes:
- WRITE_ENABLED=false: no Notion write will be executed.
- Strong duplicate detected: update existing company instead of creating a new one.
- Dealflow is read-only in P1.
```

</details>

### 003-ambiguous-duplicate.txt

- Subject: Acme Finance - introduction
- Sender: samir@acmefinance.ai
- Extracted company: Acme Finance
- Domain: acmefinance.ai
- Operation: human_review
- Duplicate status: possible_match
- Explanation: Found similar company name; human review required.

<details>
<summary>Full dry-run detail</summary>

```text
P1 DRY RUN - Gmail to Notion Societes

Input email:
- File: samples\emails\003-ambiguous-duplicate.txt
- Sender: samir@acmefinance.ai
- Subject: Acme Finance - introduction
- Date: 2026-07-03

Extracted company:
- Name: Acme Finance
- Website: https://acmefinance.ai
- Domain: acmefinance.ai
- Activity: Acme Finance développe des outils d'analyse financière automatisée pour les PME et cabinets de conseil.
- ARR mEUR: not found
- ARR range mEUR: not found
- Growth YoY percent: not found

Duplicate check:
- Status: possible_match
- Recommended action: human_review
- Explanation: Found similar company name; human review required.
- Matches:
  - Acme (name_contains, confidence=medium)

Planned Notion action:
- Target database: DB Societes
- Operation: human_review
- Write enabled: false
- Safe-to-write fields: Nom, URL, Activité, Quick Update
- Suggested-only fields: Stage, Responsable
- Blocked fields: Dealflow, Investisseurs, Tâches, Operating Partners, Data, Box Key, All Linked Boxes, Dernière modification, Last edited by

Safety notes:
- WRITE_ENABLED=false: no Notion write will be executed.
- Possible duplicate detected: human review required.
- Dealflow is read-only in P1.
```

</details>

## Safety

- No Notion write is performed.
- Dealflow remains read-only for P1.
- Human review is required for possible duplicates.
