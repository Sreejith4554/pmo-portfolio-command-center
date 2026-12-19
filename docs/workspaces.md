# Local portfolio workspaces

Use Python 3.12+ from the repository root. The demo and CSV workflow use the standard library. To import Excel, install the optional dependencies into your virtual environment.

```bash
python -m pip install -r requirements-excel.txt
```

## Create a portfolio

Generate empty CSV templates. Each file corresponds to a source table. Keep headers even for tables with no data. For Excel, create an `.xlsx` with the same table names as sheet names and the same column headers. Use literal values and format identifiers as text to preserve leading zeroes.

```bash
python portfolio.py template workspaces/intake
# Fill the CSV files or populate a workbook with the equivalent sheets.
python portfolio.py import workspaces/intake workspaces/team
# Excel equivalent
python portfolio.py import portfolio.xlsx workspaces/team-from-excel
python run.py --workspace workspaces/team
```

Open `http://localhost:8765`. The import validates the entire bundle before creating a new workspace. Row conversion failures identify the table and row. Relational failures identify the violated rule. The destination must be new, so an import cannot overwrite a saved portfolio.

Start with departments, people, projects and a reporting period. Give each project a status row, a budget row and at least one task in every period. Add milestones, RAID records, allocation rows and transactions as needed. Dependency rows link an upstream milestone to a downstream task within the same period. Review [the data model](data-model.md) and [business rules](business-rules.md) for joins and KPI definitions. Use ISO dates or Excel date cells, whole EUR amounts, and period dates for cost transactions. The portfolio caps each table at 5,000 data rows, each bundle at 16 MiB, and the number of projects and periods at 100 and 52 respectively. Performance depends on the shape of the data.

Manage baseline records in the source files and import a new named workspace when records are added, removed or revised in bulk. In Project Detail, save scenario updates for approved budget, planned cost, cost forecast, project finish forecast, milestone forecast, RAID states and assumption review dates, dependency lag, and resource allocation hours. Scenario edits and thresholds are revision-checked and audited in SQLite. Reset clears the overlay while preserving the audit history.

## Export and back up

Download a weekly Markdown report based on the selected period, department and health. **Export analytics** writes Power BI tables and metadata to a new revision-labeled directory inside the imported workspace. For a CLI export with an additional source JSON snapshot, run:

```bash
python portfolio.py export workspaces/team workspaces/team-export
```

The snapshot includes materialized scenario changes. For a restorable workspace backup with its audit history and rules, stop the server and copy the workspace directory, including `portfolio.json` and `scenarios.sqlite`. Start the copied workspace with `--workspace` to restore. Keep these files private and out of Git. The JSON snapshot alone excludes SQLite state and audit history. Spreadsheet exports prefix formula-like text with an apostrophe. KPI totals and relationship IDs retain their types and values. See the [Power BI guide](../powerbi/README.md) to point Power Query at an export directory. Fixed values in the Power BI validation fixture refer to the synthetic demo.

## Reproduce the demonstration

Run `python run.py` for the original synthetic dashboard. The following commands demonstrate CSV import with synthetic records in an independently persisted workspace:

```bash
python portfolio.py template workspaces/demo-input --demo
python portfolio.py import workspaces/demo-input workspaces/demo-import
python run.py --workspace workspaces/demo-import --port 8766
```

Open `http://localhost:8766`. The dashboard labels the source as imported. The imported examples remain synthetic. At the final period, the unchanged sample yields 15 Active projects, 4 Green, 3 Amber and 8 Red, with €304,750 forecast over approved budget.

## Practical workflows

- **PMO teams** can consolidate weekly project snapshots, spot exceptions across departments and export the underlying tables for a governance pack.
- **Project managers** can assess how a delayed milestone affects a receiving project and compare forecast and actual spend before a review.
- **Small and medium-sized enterprises** can start with one reporting date and a common register for milestones, RAID and shared resources.
- **Independent practitioners** can use one workspace directory per engagement and share approved reports or Power BI exports with stakeholders.

The current workspace is local and single-user. Browser editing covers selected scenario fields. Full register creation and deletion use the spreadsheet workflow. Report sections are fixed and reporting scope is configurable. Gantt and RACI are evaluated in the [roadmap](../ROADMAP.md).
