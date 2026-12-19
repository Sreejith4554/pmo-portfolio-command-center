# Repository audit

Baseline `c16c521` on `main`. The branch had 13 commits and zero Git tags. The initial commit contains the working Python dashboard and synthetic fixtures. Later commits add Power BI documentation and report screenshots. The existing Power BI deliverable consists of CSV fixtures, Power Query, DAX, relationships, a theme and screenshots. A PBIX file is absent.

| Area | Finding at baseline | Priority |
| --- | --- | --- |
| Architecture | The HTTP server, reports and Power BI CSV exports share the Python calculation engine. SQLite stores revision-checked scenario overlays. Preserve these interfaces and isolate imported baselines in separate workspaces. | Keep |
| Product | The dashboard always loads the synthetic fixture. There is no user portfolio intake, workspace selection, or spreadsheet validation. The editor supports selected scenario updates only. | High |
| Browser safety | Some dependency identifiers and option text go through HTML rendering without escaping. This becomes material when displaying external data. | High |
| Spreadsheet safety | The raw CSV writer assumes a nonempty first row and writes spreadsheet-interpretable text as is. Custom sparse portfolios and untrusted text require explicit headers and neutralization. | High |
| Persistence | Demo state has one SQLite namespace. Exports share one directory, and simultaneous readers can observe partial output. Custom workspace exports need isolation. | High |
| Security model | Host, Origin and token checks protect the loopback workflow. There is no user authentication, role management, TLS or tenant isolation. Audit rows can include before/after record contents. | High for network deployment |
| Finance | The dashboard and DAX use EUR and integer monetary fields. Rollups cover Active projects. Forecast cannot fall below cumulative actuals. Multi-currency reporting requires a separate design. | Medium |
| Validation | The model checks many joins and business rules but expects well-typed inputs. Dates, required columns and optional empty tables need an import boundary. Repeated history scans limit practical size. | Medium |
| Testing | Python, jsdom and Chromium suites exist. The workflow runs Python, JS syntax and a static audit. Browser execution and spreadsheet dependency checks are absent from CI. Browser scripts write local artifacts into tracked paths. | Medium |
| Community | MIT license is present. Contributor policy, security intake, issue templates, changelog and public roadmap are absent. | Medium |

## Audit boundaries

The audit covers the tracked files, the default branch history, the relational model, scenario writes, dashboard rendering, existing test runners, package metadata and Power BI artifacts. Power BI Desktop refresh and DAX execution require an interactive Power BI installation. The existing static audit can verify field references, relationship keys and synthetic CSV totals. An MIT license on the project leaves third-party packages under their own license terms.
