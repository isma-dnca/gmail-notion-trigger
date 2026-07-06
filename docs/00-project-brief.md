# Project Brief

Reflexion Capital uses Notion as its operating system for CRM, dealflow, companies, investments, portfolio monitoring, meeting notes, tasks, dashboards, AI workflows, and internal documentation.

The first MVP is a Gmail to Notion trigger for company creation.

When a relevant company email arrives in Gmail, the system should extract minimal company information and create or update a page in DB Societes.

DB Societes is the canonical company database. DB Dealflow is an opportunity/funnel database linked to companies.

A company must exist in DB Societes before Dealflow. The MVP must not create Dealflow automatically unless a clear business rule exists.