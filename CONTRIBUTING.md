# Contributing

Open an issue for a bug, a PMO workflow gap, or a proposed change to a reporting rule. Explain who needs the change, how they work today and what outcome would count as success. Use small synthetic examples and keep organizational data out of issues and patches.

## Development setup

Fork the repository if you need a contributor branch, clone it and create a topic branch from `main`. Use Python 3.12+ and Node.js 24 for the optional JavaScript checks.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-excel.txt
python -m unittest discover -s tests -v
python scripts/audit.py
npm ci --ignore-scripts
npm run check
npx playwright install chromium
bash tests/run-ui.sh
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The UI test orchestration script uses Bash and curl. Linux CI installs Chromium system dependencies with Playwright.

Use `python run.py` and open `http://localhost:8765` for local checks. See the [workspace guide](docs/workspaces.md) for user-data examples. Prefer small pull requests. A calculation change should identify the source fields, reporting population, period, expected result and Power BI impact. Keep generated CSVs, schemas and Power BI queries in agreement when changing a contract. Describe the checks you ran and any checks still pending.

By contributing, you agree that your contributions are licensed under the [MIT license](LICENSE). See the [code of conduct](CODE_OF_CONDUCT.md) and [security reporting instructions](SECURITY.md).
