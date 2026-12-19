"""Regression coverage for the user-data workspace lifecycle."""
import csv
import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from pmo.engine import calculate, summarize
from pmo.generate import generate
from pmo.importing import COLUMNS, read_portfolio, write_template
from pmo.reporting import exports
from pmo.store import Store
from pmo.workspace import create_workspace

RULES = json.loads((ROOT / 'config/health_rules.json').read_text())
DAY = '2026-09-21'


class Workspaces(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data = generate()
        self.source = self.root / 'csv'
        self.destination = self.root / 'workspace'

    def test_csv_import_reconciles_with_demo_and_isolates_scenarios(self):
        write_template(self.source, self.data)
        create_workspace(self.source, self.destination, RULES)
        store = Store(ROOT, workspace=self.destination)
        data, rules, revision, scenario = store.read()
        result = calculate(data, DAY, rules)
        self.assertEqual(summarize(result), summarize(calculate(self.data, DAY, RULES)))
        active = [p for p in result['projects'] if p['lifecycle'] == 'Active']
        ids = {p['project_id'] for p in active}
        actual = sum(c['amount'] for c in self.data['costs'] if c['project_id'] in ids and c['transaction_date'] <= DAY)
        self.assertEqual(summarize(result)['kpis']['actual_cost'], actual)
        self.assertFalse(scenario)
        store.change({'operation': 'edit', 'revision': revision, 'table': 'budgets',
                      'row_id': active[0]['project_id'], 'reporting_date': DAY,
                      'updates': {'forecast_cost': active[0]['forecast_cost'] + 100}})
        reopened = Store(ROOT, workspace=self.destination)
        self.assertEqual(reopened.read()[2:], (1, True))
        reopened.change({'operation': 'edit', 'revision': 1, 'table': 'budgets',
                         'row_id': active[0]['project_id'], 'reporting_date': DAY,
                         'updates': {'approved_budget': active[0]['approved_budget'] + 100}})
        demo = Store(ROOT, self.root / 'demo-state')
        self.assertEqual(demo.read()[2:], (0, False))
        with self.assertRaises(FileExistsError):
            create_workspace(self.source, self.destination, RULES)
        self.assertEqual(reopened.read()[2:], (2, True))

    def test_csv_invalid_row_leaves_no_workspace(self):
        self.data['budgets'][0]['currency'] = 'USD'
        write_template(self.source, self.data)
        with self.assertRaisesRegex(ValueError, 'budgets, row 2: currency'):
            create_workspace(self.source, self.destination, RULES)
        self.assertFalse(self.destination.exists())

    def test_relational_validation_rejects_missing_parent(self):
        self.data['allocations'][0]['resource_id'] = 'other'
        write_template(self.source, self.data)
        with self.assertRaisesRegex(ValueError, 'Unknown resource'):
            read_portfolio(self.source, RULES)

    def test_sparse_exports_keep_headers_and_neutralize_formula_text(self):
        for table in ('milestones', 'dependencies', 'risks', 'issues', 'actions', 'assumptions', 'allocations', 'costs'):
            self.data[table] = []
        self.data['projects'][0]['project_name'] = '=1+2'
        write_template(self.source, self.data)
        data = read_portfolio(self.source, RULES)
        folder = self.root / 'exports'
        exports(data, RULES, folder, synthetic=False)
        with (folder / 'FactRisk.csv').open() as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(len(rows), 1)
        self.assertIn('risk_id', rows[0])
        with (folder / 'DimProject.csv').open() as stream:
            self.assertEqual(next(csv.DictReader(stream))['project_name'], "'=1+2")
        self.assertFalse(json.loads((folder / 'export-info.json').read_text())['synthetic'])
        self.assertIn('Imported portfolio data', (folder / 'weekly-report.md').read_text())

    def test_excel_dates_and_formula_rejection(self):
        try:
            from openpyxl import Workbook
            from openpyxl.xml import DEFUSEDXML
        except ImportError:
            self.skipTest('Excel import dependencies are optional')
        if not DEFUSEDXML:
            self.skipTest('Excel import requires defusedxml')
        # A single reporting snapshot with costs on that date.
        for table, rows in self.data.items():
            self.data[table] = [row for row in rows
                                if row.get('reporting_date', row.get('transaction_date', DAY)) == DAY]
        book = Workbook()
        book.remove(book.active)
        for name, columns in COLUMNS.items():
            sheet = book.create_sheet(name)
            sheet.append(columns)
            for record in self.data[name]:
                sheet.append([record[column] if column != 'reporting_date'
                              else datetime.fromisoformat(record[column]) for column in columns])
        path = self.root / 'portfolio.xlsx'
        book.save(path)
        self.assertEqual(read_portfolio(path, RULES), self.data)
        book['projects']['B2'] = '=1+2'
        book.save(path)
        with self.assertRaisesRegex(ValueError, 'replace formulas'):
            read_portfolio(path, RULES)
