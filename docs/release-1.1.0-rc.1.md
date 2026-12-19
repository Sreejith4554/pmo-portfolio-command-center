# Release candidate 1.1.0-rc.1

This candidate introduces a local portfolio workspace that accepts user data in the existing relational model. Use the [workspace guide](workspaces.md) for setup, reproducible synthetic demonstrations, and examples for PMOs, project managers, SMEs and independent practitioners.

## Verification results

| Check | Observed result |
| --- | --- |
| Python baseline | 68 tests passed on `c16c521`. |
| Python candidate | 73 passed with Python 3.12.14 and the pinned Excel stack, including real local HTTP and the five new workspace tests. |
| Import and financial reconciliation | CSV sample matched the original calculation output. Cumulative actuals reconciled to transactions. Excel date cells loaded, formula cells were rejected, and relational failures left no workspace behind. |
| Persistence and exports | Workspace state survived reopening and stayed isolated from demo state. Empty analytics tables retained headers and formula-like text was neutralized. |
| JavaScript | Syntax check and 17 jsdom integration checks passed. |
| Chromium | 15 existing checks passed on Chromium 156.0.8078.79. The imported workspace smoke test passed across seven views at 390 px and verified literal imported text, financial edit persistence, reporting and export. |
| Static repository and Power BI audit | 14 analytical tables, 22 relationships, 216 project-period rows and 6,629 source rows. DAX field references, relative links and focused secret checks passed. |
| Dependency advisories | npm audit found zero vulnerabilities after two lockfile fixes. pip-audit found no known vulnerabilities in the pinned Excel requirements. |

Reproduce the candidate checks from the repository root:

```bash
python -m pip install -r requirements-excel.txt
python -m unittest discover -s tests -v
python scripts/audit.py
npm ci --ignore-scripts
npm run check
npm audit
npx playwright install chromium
bash tests/run-ui.sh
```

## Remaining release checks

The candidate supports a local single user, one currency (whole EUR), and spreadsheet-based register creation and deletion. The schedule and resource models represent direct dependency exposure and weekly allocations. Gantt, RACI and saved report configurations are roadmap items. Power BI Desktop refresh, DAX execution and workbook interactions require manual verification. Docker runtime startup and broader browser coverage remain unverified.

Review the pull request and require the GitHub Actions run to pass on the review commit. Confirm the Power BI manual refresh before publishing. Use `v1.1.0-rc.1` for the first candidate tag after review. The [changelog](../CHANGELOG.md) contains draft release notes.
