# Delivery case: evidence-driven security governance

## Problem, objectives and boundaries

A hypothetical digital-services organisation has several control owners, multiple remediation commitments and management reporting needs. Its programme lead needs to distinguish an asserted control from a current reviewed evidence record, track overdue corrective actions and prevent unsupported residual-risk reporting.

The reference solution's objective is to make those distinctions reproducibly and expose the reason for each state. It is deliberately separated from the existing PMO application. No live business environment, personal data or production integration is involved.

## Scope and ownership

| Stakeholder role | Responsibility | Decision |
| --- | --- | --- |
| Programme / PMO lead | Prioritise work, maintain dependency and status reporting | Escalate unresolved treatment decisions |
| Control owner | Maintain a control and supply an evidence record | Submit, not approve own evidence |
| Assigned independent reviewer | Review evidence and record a result and date | Approve, fail or leave pending |
| Risk owner | Propose inherent and target residual likelihood and impact | Request acceptance |
| Assigned risk reviewer | Independently assess current evidence and treatment closure | Record acceptance or rejection |
| Management body | Review escalations and risk decisions | Outside implemented authority; human governance |

Roles are synthetic labels. The engine verifies consistency and integrity of recorded inputs; it cannot authenticate a person, prove independence or ensure real-world effectiveness.

## Illustrative framework alignment

The sample register deliberately covers themes for NIS2 Article 21(2)(a)–(j); see the exact [Directive text](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32022L2555). National implementing law, sector scope and applicability must be verified by the organisation's authorised advisers. This is not a legal compliance assessment.

The [NIST CSF 2.0 functions](https://csrc.nist.gov/glossary/term/csf_function) provide a high-level organising vocabulary. The [ISO/IEC 27001:2022 official overview](https://www.iso.org/standard/27001) informs broad ISMS themes only. No protected standard text or precise Annex A equivalence is reproduced; a licensed standard and qualified assessment would be needed for precise mapping. The crosswalk is illustrative, non-exhaustive and not evidence of compliance.

## Requirements and acceptance

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| R1 | Validate known/unique IDs, references and score bounds | Invalid or ambiguous input raises an input error |
| R2 | Distinguish evidence review states and reason | Deterministic fixture gives current, stale, missing, pending and failed states |
| R3 | Prevent incomplete or unsafe evidence input | Digest mismatch, invalid dates, self-review, traversal and symlink escape are rejected |
| R4 | Gate risk reduction | Current required controls, verified action closure and assigned risk-reviewer acceptance after those reviews |
| R5 | Track action due dates and closure | Overdue and unverified-closure states are distinct |
| R6 | Produce readable, safe exports | HTML escaping, spreadsheet formula neutralisation, JSON/CSV outputs |
| R7 | Preserve original PMO capability | No existing runtime code changed; standalone module and dedicated tests |

## Delivery plan

1. Define control register and scenario, including evidence lifecycle and risk acceptance rules.
2. Implement and exercise deterministic validation, assessment and export.
3. Run regression checks and review the sample report with a synthetic scenario.
4. Obtain owner review through the draft pull request, then evaluate integration with PMO status reporting.
5. Future research: real identity and access control, immutable logs, controlled storage, encryption, privileged reviewer workflows, and integration APIs. These are not implemented.

## Delivery risks

| Risk | Control | Residual limitation |
| --- | --- | --- |
| Unsupported risk-reduction claim | Fail-closed risk rules | Assessor cannot independently validate control effectiveness |
| Tampered evidence files | SHA-256 matched to recorded digest | Digest itself may be dishonestly replaced; no signature/authentication |
| Owner approves own record | Distinct recorded reviewer role | No identity provider or real privileges |
| Sensitive evidence leaked | Synthetic-only input, no remote access | Do not use this sample for real sensitive records |
| Compliance mapping misinterpreted | Theme-level references, explicit limits | Requires separate qualified legal and audit assessment |
| Open action reported closed | Current evidence and valid review chronology | Closure remains a recorded assertion |

## Benefits measurement

A reproducible demonstration can measure the count of current records, unsupported reductions, unverified closures and overdue commitments. Compare outputs across controlled synthetic scenarios; do not infer savings, audit readiness or operational change from them. Future user acceptance would require representative authorised data, appropriate security design, a reviewer and agreed acceptance criteria.
