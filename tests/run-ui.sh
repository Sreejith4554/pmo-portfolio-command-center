#!/usr/bin/env bash
# Run browser suites against disposable state and keep artifacts outside the source tree.
set -euo pipefail

temp_dir=$(mktemp -d)
export PMO_TEST_ARTIFACTS="${PMO_TEST_ARTIFACTS:-$temp_dir/artifacts}"
mkdir -p "$PMO_TEST_ARTIFACTS"
demo_pid=
workspace_pid=
cleanup() {
  if [[ -n "$demo_pid" ]]; then kill "$demo_pid" 2>/dev/null || true; fi
  if [[ -n "$workspace_pid" ]]; then kill "$workspace_pid" 2>/dev/null || true; fi
  rm -rf "$temp_dir"
}
trap cleanup EXIT

wait_for_api() {
  for attempt in {1..30}; do
    if curl --noproxy '*' -fsS "$PMO_TEST_URL/api/meta" >/dev/null 2>&1; then return; fi
    sleep 1
  done
  cat "$temp_dir/"*.log >&2
  return 1
}

# Use a single test copy so the demo's conventional output/ stays disposable.
mkdir "$temp_dir/repo"
cp -R src dashboard config powerbi "$temp_dir/repo/"
cp run.py portfolio.py "$temp_dir/repo/"
mkdir -p "$temp_dir/repo/data/raw"
cp data/raw/portfolio.json "$temp_dir/repo/data/raw/"
PMO_STATE_DIR="$temp_dir/demo" python "$temp_dir/repo/run.py" --port 8765 >"$temp_dir/demo.log" 2>&1 &
demo_pid=$!
export PMO_TEST_URL=http://127.0.0.1:8765
wait_for_api
npm run test:ui
npm run test:browser

python portfolio.py template "$temp_dir/csv" --demo
python - "$temp_dir/csv/periods.csv" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
rows = path.read_text().splitlines()
rows[-1] = ','.join(rows[-1].split(',')[:2] + ['<b>Imported example</b>'])
path.write_text('\n'.join(rows) + '\n')
PY
python portfolio.py import "$temp_dir/csv" "$temp_dir/workspace"
python "$temp_dir/repo/run.py" --workspace "$temp_dir/workspace" --port 8766 >"$temp_dir/workspace.log" 2>&1 &
workspace_pid=$!
export PMO_TEST_URL=http://127.0.0.1:8766
wait_for_api
node tests/workspace.integration.cjs
