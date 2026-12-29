# Security Governance & Evidence Intelligence

![Security governance evidence workflow](assets/security-governance.svg)

**Control ownership · Evidence assurance · Risk treatment · Audit follow-up · Management reporting**

This standalone extension to the PMO Portfolio Command Center translates security delivery commitments into a reviewable control register, treatment decisions and a traceable management report. It is an executable reference implementation for a synthetic digital services environment, separated from the existing PMO application. It does not represent a customer deployment, audit opinion, legal assessment or certification.

## Executive summary

A security delivery team may report controls as implemented while evidence is missing, stale or not independently reviewed. A risk owner may also report lower risk before corrective actions are closed. The assessment engine preserves the inherent risk rating until recorded acceptance, current evidence and verified action closure support a proposed reduction. Evidence records are checked against the file digest, dates and designated reviewer. The output is a reproducible HTML management report, JSON assessment and CSV registers.

| Capability | Demonstrated behaviour |
| --- | --- |
| Evidence assurance | Missing, stale, pending, failed and invalid reviews are distinct |
| Risk scoring | 1–5 likelihood × 1–5 impact; reported lower likelihood only with current evidence, closed actions and independently recorded acceptance |
| Remediation | Due-date tracking and evidence-backed closure |
| Reporting | Standalone HTML, JSON and spreadsheet-safe CSV |
| Framework traceability | Illustrative mappings to NIS2 Article 21, NIST CSF 2.0 functions and broad ISO ISMS themes |
| Security | Local files only, validated paths, size bound, SHA-256 integrity, escaped HTML, spreadsheet formula protection |

## Architecture

```mermaid
flowchart LR
  A[Synthetic scenario JSON] --> B[Schema and reference validation]
  E[Synthetic evidence files] --> C[Digest, dates and reviewer checks]
  B --> C
  C --> D[Control status and action closure]
  D --> F[Risk treatment decision]
  F --> G[HTML report]
  F --> H[JSON assessment]
  F --> I[CSV registers]
```

All components shown are implemented locally. The HTML report is an export, not a server. Real evidence collection, workflow integrations, identity authentication, storage encryption, and electronic signatures are outside scope.

## Run locally

Requires Python 3.11+ and Python standard library only. From the repository root:

```sh
python security_governance/assess.py --as-of 2026-12-29 --out /tmp/security-assessment
python -m unittest discover -s security_governance/tests -v
```

Open `/tmp/security-assessment/report.html` in a browser. Use any explicitly selected output directory on your system. The same scenario and date reproduce the same results. [Example HTML source](examples/sample-report.html) and [sample assessment](examples/sample-assessment.json) are generated from the included scenario.

## Verified synthetic results

At assessment date 29 December 2026, the included scenario produces:

| Measure | Result |
| --- | ---: |
| Synthetic control records | 10 |
| Current evidence | 5 |
| Missing / stale / failed / pending | 2 / 1 / 1 / 1 |
| Risk scenarios | 4 |
| Risk reductions supported by the recorded rules | 1 |
| Overdue actions | 1 |
| Claimed closures not supported by current evidence | 1 |

The result is a reproducible demonstration of decision logic, not an actual organisation's compliance score or cost saving. The 21 local automated regression checks exercise input validation, evidence integrity, risk acceptance, action closure and safe exports. Hosted CI must also pass before merging.

## Governance, quality and delivery

- [Delivery case and control mapping](docs/delivery-case.md) covers business objectives, scope, owners, acceptance, risks, benefits and future integration.
- [Implementation and QA](docs/verification.md) describes the checks and constraints.
- [Evidence fixtures](examples/evidence/) are explicitly synthetic.
- No third-party service, AI API, production credentials or network connectivity is required.

This extension inherits the existing repository's licence. See the [repository licence](../LICENSE) and [security reporting policy](../SECURITY.md). Do not import sensitive evidence into this demonstration or rely on it for legal applicability or an audit conclusion.
