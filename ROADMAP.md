# Public roadmap

Priorities are proposed and open to discussion in GitHub Issues. Describe your workflow, constraints, and a synthetic dataset when proposing a change.

| Stage | Scope | Acceptance criteria |
| --- | --- | --- |
| 1.1.0 candidate | Local user-data workspaces, spreadsheet validation, audited scenario edits, compatible analytics exports and contributor onboarding | Existing demo and browser suites pass. A new portfolio imports from CSV and XLSX. Exported finance reconciles and sparse tables preserve headers. |
| Next | Portfolio intake usability and scheduled reporting | Guide users to table and row errors. Add a preview for batch updates and design a revision-aware import within an existing workspace. Add saved report filters and selectable sections without changing KPI definitions. |
| Evaluate Gantt | Start with read-only timelines of tasks and milestones. Reuse planned, forecast and actual dates. | Show dates and dependencies, offer an accessible table, and validate schedule behavior at weekly and portfolio scale before considering critical-path scheduling. |
| Evaluate RACI | Add optional assignments linked to deliverables and people. Sponsor and manager fields already support project accountability. | Model multiple Responsible, Consulted and Informed assignments, validate the Accountable role, and support matrix export without flattening roles into project ownership. |
| Evaluate shared deployment | Authentication, authorization, migrations, backup and restore, and independently reviewed tenant boundaries | Enforce ownership across reads, edits and exports before enabling shared hosting. |

Multi-currency reconciliation needs explicit reporting currency, exchange rate provenance, rounding, and a compatible Power BI model. Propose a design and worked examples before implementation.
