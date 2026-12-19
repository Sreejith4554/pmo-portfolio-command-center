"""Create isolated local portfolios and export their data."""
import argparse
import csv
import json
import shutil
import sqlite3
from xml.etree.ElementTree import ParseError
from pathlib import Path
from zipfile import BadZipFile

from .generate import generate
from .importing import read_portfolio, write_template
from .model import validate_rules
from .reporting import exports
from .store import Store


def create_workspace(source, destination, rules):
    data = read_portfolio(source, rules)
    destination.mkdir(mode=0o700, parents=True, exist_ok=False)
    try:
        (destination / 'portfolio.json').write_text(
            json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + '\n',
            encoding='utf-8',
        )
    except OSError:
        shutil.rmtree(destination)
        raise


def main(root):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    template = commands.add_parser('template', help='write CSV source templates')
    template.add_argument('destination', type=Path)
    template.add_argument('--demo', action='store_true', help='fill with synthetic example data')
    importer = commands.add_parser('import', help='validate and create a new workspace')
    importer.add_argument('source', type=Path)
    importer.add_argument('destination', type=Path)
    exporter = commands.add_parser('export', help='export a workspace snapshot to a new directory')
    exporter.add_argument('workspace', type=Path)
    exporter.add_argument('destination', type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'template':
            write_template(args.destination, generate() if args.demo else None)
        elif args.command == 'import':
            rules = validate_rules(json.loads((root / 'config/health_rules.json').read_text()))
            create_workspace(args.source, args.destination, rules)
        else:
            store = Store(root, workspace=args.workspace)
            data, rules, _, scenario = store.read()
            args.destination.mkdir(mode=0o700, parents=True, exist_ok=False)
            try:
                exports(data, rules, args.destination, scenario, synthetic=False)
                (args.destination / 'portfolio.json').write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
            except Exception:
                shutil.rmtree(args.destination)
                raise
        print(args.destination)
    except (OSError, ValueError, OverflowError, csv.Error, BadZipFile, ParseError, sqlite3.Error) as exc:
        parser.exit(2, f'Portfolio operation failed: {exc}\n')
