"""Read the portfolio's relational source tables from CSV or Excel."""
import csv
import re
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from zipfile import ZipFile

from .engine import history
from .model import validate

COLUMNS = {
    'departments': 'department_id department_name',
    'people': 'person_id person_name role',
    'projects': 'project_id project_name department_id manager_id sponsor_id priority planned_start planned_finish story',
    'resources': 'resource_id resource_name role weekly_capacity_hours',
    'periods': 'reporting_date period_index period_label',
    'statuses': 'project_id reporting_date lifecycle phase forecast_finish actual_finish last_reporting_date',
    'milestones': 'milestone_id project_id reporting_date milestone_name baseline_date forecast_date actual_date criticality',
    'tasks': 'task_id project_id reporting_date task_name planned_start due_date actual_finish owner_id',
    'risks': 'risk_id project_id reporting_date title owner_id probability impact status opened_date due_date mitigation mitigation_status',
    'issues': 'issue_id project_id reporting_date title owner_id severity status opened_date due_date resolution_date required_action',
    'actions': 'action_id project_id reporting_date title owner_id due_date status priority',
    'dependencies': 'dependency_id project_id upstream_project_id upstream_milestone_id downstream_task_id reporting_date owner_id lag_days criticality required_action',
    'budgets': 'project_id reporting_date approved_budget planned_cost forecast_cost currency',
    'costs': 'cost_id project_id transaction_date category amount',
    'allocations': 'allocation_id project_id resource_id reporting_date allocated_hours',
    'assumptions': 'assumption_id project_id reporting_date statement owner_id review_date status',
}
COLUMNS = {table: columns.split() for table, columns in COLUMNS.items()}
INTEGERS = set('weekly_capacity_hours period_index probability impact lag_days approved_budget planned_cost forecast_cost amount allocated_hours'.split())
OPTIONAL = {'actual_date', 'actual_finish', 'resolution_date', 'story', 'mitigation', 'required_action'}
MAX_BYTES = 16 * 1024 * 1024


def cell(value, column):
    is_date = column.endswith('_date') or column in {'planned_start', 'planned_finish', 'forecast_finish', 'actual_finish'}
    if value is None or value == '':
        if column in OPTIONAL:
            return ''
        raise ValueError(f'{column} is required')
    if is_date and isinstance(value, date):
        if isinstance(value, datetime):
            if value.time() != datetime.min.time():
                raise ValueError(f'{column} must be a date without a time')
            value = value.date()
        return value.isoformat()
    value = str(value).strip()
    if not value or len(value) > 4000 or '\x00' in value:
        raise ValueError(f'{column} must contain 1–4000 characters')
    if column in INTEGERS:
        if not re.fullmatch(r'[0-9]{1,12}', value):
            raise ValueError(f'{column} must be a non-negative whole number (up to 12 digits)')
        return int(value)
    if column.endswith('_id') and not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}', value):
        raise ValueError(f'{column} must be a text identifier of up to 80 characters')
    if is_date and date.fromisoformat(value).isoformat() != value:
        raise ValueError(f'{column} must use YYYY-MM-DD')
    if column == 'currency' and value != 'EUR':
        raise ValueError('currency must be EUR')
    return value


def read_table(table, rows):
    columns = list(next(rows, ()))
    if len(columns) != len(COLUMNS[table]) or set(columns) != set(COLUMNS[table]):
        raise ValueError(f'{table}: expected columns {", ".join(COLUMNS[table])}')
    records = []
    for line, row in enumerate(rows, start=2):
        if line > 5001:
            raise ValueError(f'{table}: at most 5,000 data rows')
        if all(value is None or value == '' for value in row):
            continue
        try:
            if len(row) != len(columns):
                raise ValueError('column count differs from header')
            records.append({column: cell(value, column) for column, value in zip(columns, row)})
        except ValueError as exc:
            raise ValueError(f'{table}, row {line}: {exc}') from exc
    return records


@contextmanager
def workbook(path):
    try:
        from openpyxl import load_workbook
        from openpyxl.xml import DEFUSEDXML
    except ImportError as exc:
        raise ValueError('Install requirements-excel.txt to import Excel workbooks') from exc
    if not DEFUSEDXML:
        raise ValueError('Excel import requires defusedxml to be enabled')
    with ZipFile(path) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_BYTES:
            raise ValueError('Expanded Excel workbook exceeds 16 MiB')
    book = load_workbook(path, read_only=True, keep_links=False)
    for sheet in book:
        # Do not trust the workbook's declared used range.
        sheet.reset_dimensions()
    try:
        yield book
    finally:
        book.close()


def excel_rows(sheet):
    width = len(COLUMNS[sheet.title])
    for number, row in enumerate(sheet.iter_rows(), start=1):
        if any(cell.data_type in {'f', 'e'} for cell in row):
            raise ValueError(f'{sheet.title}: replace formulas and errors with literal values')
        values = tuple(cell.value for cell in row)
        if number > 1 and len(values) < width:
            values += (None,) * (width - len(values))
        yield values


def read_portfolio(path, rules):
    path = Path(path)
    if path.is_dir():
        files = {table: path / f'{table}.csv' for table in COLUMNS}
        if sum(file.stat().st_size for file in files.values()) > MAX_BYTES:
            raise ValueError('CSV bundle exceeds 16 MiB')
        data = {}
        for table, file in files.items():
            with file.open(encoding='utf-8-sig', newline='') as stream:
                data[table] = read_table(table, csv.reader(stream, strict=True))
    elif path.suffix.lower() == '.xlsx':
        with workbook(path) as book:
            if set(book.sheetnames) != set(COLUMNS):
                raise ValueError('Workbook requires exactly one sheet per template table')
            data = {table: read_table(table, excel_rows(book[table])) for table in COLUMNS}
    else:
        raise ValueError('Supply a directory of CSV files or an .xlsx workbook')
    data['periods'].sort(key=lambda row: row['reporting_date'])
    if len(data['periods']) > 52 or len(data['projects']) > 100:
        raise ValueError('Import at most 52 periods and 100 projects')
    validate(data)
    # Check that all snapshots are usable by the same calculation path as the demo.
    history(data, rules)
    return data


def write_template(folder, data=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    for table, columns in COLUMNS.items():
        with (folder / f'{table}.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            if data is not None:
                writer.writerows(data[table])
