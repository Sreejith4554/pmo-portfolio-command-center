"""Deterministic, local evidence and risk assessment. Synthetic demonstration only."""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any


class InputError(ValueError):
    """Invalid or inconsistent scenario input."""


def string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{label} must be a nonempty string")
    return value.strip()


def day(value: Any, label: str) -> date:
    try:
        return date.fromisoformat(string(value, label))
    except ValueError as exc:
        raise InputError(f"{label} must be an ISO calendar date") from exc


def integer(value: Any, lower: int, upper: int, label: str) -> int:
    if type(value) is not int or not lower <= value <= upper:
        raise InputError(f"{label} must be an integer in {lower}..{upper}")
    return value


def items(data: Any, key: str) -> list[dict]:
    value = data.get(key)
    if not isinstance(value, list) or not all(isinstance(row, dict) for row in value):
        raise InputError(f"{key} must be a list of objects")
    return value


def unique(rows: list[dict], label: str) -> dict[str, dict]:
    result = {}
    for row in rows:
        key = string(row.get("id"), f"{label} id")
        if not re.fullmatch(r"[A-Z][A-Z0-9-]{1,39}", key):
            raise InputError(f"invalid {label} id")
        if key in result:
            raise InputError(f"duplicate {label}: {key}")
        result[key] = row
    return result


def level(score: int) -> str:
    return "critical" if score >= 15 else "high" if score >= 10 else "moderate" if score >= 5 else "low"


def evidence_status(control: dict, evidence: dict | None, root: Path, as_of: date) -> tuple[str, str]:
    if evidence is None:
        return "missing", "No evidence attached"
    file = string(evidence.get("file"), "evidence file")
    digest = string(evidence.get("sha256"), "evidence SHA-256").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise InputError("evidence SHA-256 must contain 64 hex characters")
    candidate = Path(file)
    if candidate.is_absolute() or ".." in candidate.parts or not candidate.parts or candidate.parts[0] != "evidence":
        raise InputError("evidence must be within the scenario evidence directory")
    evidence_root = (root / "evidence").resolve()
    resolved = (root / candidate).resolve()
    if not evidence_root.is_relative_to(root.resolve()) or not resolved.is_relative_to(evidence_root):
        raise InputError("evidence path escapes allowed directory")
    collected = day(evidence.get("collected_on"), "collection date")
    reviewed = day(evidence.get("reviewed_on"), "review date")
    if collected > reviewed or reviewed > as_of:
        return "invalid", "Collection/review date is inconsistent or in the future"
    if not resolved.is_file():
        return "missing", "Evidence file not found"
    if resolved.stat().st_size > 1_048_576:
        return "invalid", "Evidence exceeds the 1 MiB demonstration limit"
    if hashlib.sha256(resolved.read_bytes()).hexdigest() != digest:
        return "invalid", "Evidence hash mismatch"
    reviewer = string(evidence.get("reviewer"), "reviewer")
    owner = string(control.get("owner"), "control owner")
    if reviewer.casefold() == owner.casefold():
        return "invalid", "Owner cannot independently review own evidence"
    if reviewer.casefold() != string(control.get("reviewer"), "assigned reviewer").casefold():
        return "invalid", "Reviewer is not the assigned reviewer"
    result = string(evidence.get("result"), "review result")
    if result not in {"pass", "fail", "pending"}:
        raise InputError("review result must be pass, fail or pending")
    if result != "pass":
        return "review_failed" if result == "fail" else "pending", f"Review result: {result}"
    max_age = integer(control.get("max_age_days"), 1, 366, "evidence max age")
    if (as_of - collected).days > max_age:
        return "stale", "Evidence collection age exceeds the control window"
    return "current", "File, validity and independent review recorded"


def assess(data: dict, root: Path, as_of: date) -> dict:
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data.get("schema_version") != 1 or data.get("synthetic") is not True:
        raise InputError("Only schema v1 synthetic demonstration scenarios are supported")
    scenario = string(data.get("scenario"), "scenario")
    controls = unique(items(data, "controls"), "control")
    risks = unique(items(data, "risks"), "risk")
    actions = unique(items(data, "actions"), "action")
    evidence_by_control = {}
    for evidence in items(data, "evidence"):
        key = string(evidence.get("control_id"), "evidence control id")
        if key not in controls or key in evidence_by_control:
            raise InputError("unknown control or duplicate evidence")
        evidence_by_control[key] = evidence

    assessed_controls = []
    for key, row in sorted(controls.items()):
        title = string(row.get("title"), f"{key} title")
        owner = string(row.get("owner"), f"{key} owner")
        reviewer = string(row.get("reviewer"), f"{key} assigned reviewer")
        if owner.casefold() == reviewer.casefold():
            raise InputError(f"{key} must have distinct owner and assigned reviewer")
        integer(row.get("max_age_days"), 1, 366, f"{key} max age")
        mapping = row.get("mapping")
        if not isinstance(mapping, dict) or set(mapping) != {"NIS2", "NIST CSF", "ISO ISMS theme"}:
            raise InputError(f"{key} mapping keys must identify all three scoped frameworks")
        mapping = {name: string(value, f"{key} mapping") for name, value in mapping.items()}
        state, reason = evidence_status(row, evidence_by_control.get(key), root, as_of)
        assessed_controls.append({"id": key, "title": title, "owner": owner, "reviewer": reviewer, "mapping": mapping, "status": state, "reason": reason})
    statuses = {row["id"]: row["status"] for row in assessed_controls}

    assessed_actions = []
    for key, row in sorted(actions.items()):
        control_id = string(row.get("control_id"), f"{key} control id")
        if control_id not in controls:
            raise InputError(f"{key} refers to an unknown control")
        due = day(row.get("due_on"), f"{key} due date")
        owner = string(row.get("owner"), f"{key} owner")
        title = string(row.get("title"), f"{key} title")
        declared = row.get("status")
        if declared not in {"open", "in_progress", "closed"}:
            raise InputError(f"{key} invalid action status")
        closed_on = row.get("closed_on")
        if declared == "closed":
            closed = day(closed_on, f"{key} closure date")
            if closed > as_of:
                raise InputError(f"{key} closure date is in the future")
            if statuses[control_id] != "current" or closed < day(evidence_by_control[control_id]["reviewed_on"], "review date"):
                state = "closure_unverified"
            else:
                state = "closed"
        elif closed_on is not None:
            raise InputError(f"{key} non-closed action cannot have a closure date")
        else:
            state = "overdue" if due < as_of else declared
        assessed_actions.append({"id": key, "title": title, "control_id": control_id, "owner": owner, "due_on": due.isoformat(), "status": state, "closed_on": closed_on})

    assessed_risks = []
    for key, row in sorted(risks.items()):
        likelihood = integer(row.get("likelihood"), 1, 5, f"{key} likelihood")
        impact = integer(row.get("impact"), 1, 5, f"{key} impact")
        reqs = row.get("required_controls")
        if not isinstance(reqs, list) or not reqs or not all(isinstance(x, str) and x in controls for x in reqs) or len(reqs) != len(set(reqs)):
            raise InputError(f"{key} requires nonempty unique known controls")
        owner = string(row.get("owner"), f"{key} owner")
        reviewer = string(row.get("reviewer"), f"{key} assigned reviewer")
        if owner.casefold() == reviewer.casefold():
            raise InputError(f"{key} owner/reviewer must differ")
        inherent = likelihood * impact
        proposed = integer(row.get("proposed_residual_likelihood"), 1, likelihood, f"{key} residual likelihood") * impact
        approval = row.get("approval")
        if approval is not None and not isinstance(approval, dict):
            raise InputError(f"{key} approval must be an object or null")
        approved = False
        approval_reason = "No recorded independent acceptance"
        if approval is not None:
            approver = string(approval.get("reviewer"), f"{key} approver")
            approved_on = day(approval.get("approved_on"), f"{key} approval date")
            if approval.get("decision") not in {"accepted", "rejected", "pending"}:
                raise InputError(f"{key} invalid risk decision")
            latest_review = max((day(evidence_by_control[control]["reviewed_on"], "review date") for control in reqs if statuses[control] == "current"), default=date.min)
            latest_closure = max((day(a["closed_on"], "closure date") for a in assessed_actions if a["control_id"] in reqs and a["status"] == "closed"), default=date.min)
            approved = approver.casefold() == reviewer.casefold() and max(latest_review, latest_closure) <= approved_on <= as_of and approval.get("decision") == "accepted"
            approval_reason = "Independent acceptance recorded" if approved else "Acceptance invalid, pending, rejected or future-dated"
        controls_current = all(statuses[control] == "current" for control in reqs)
        open_actions = [a["id"] for a in assessed_actions if a["control_id"] in reqs and a["status"] != "closed"]
        reduction_allowed = controls_current and approved and not open_actions
        score = proposed if reduction_allowed else inherent
        reason = "Required evidence current, actions closed, acceptance recorded" if reduction_allowed else "; ".join(
            ([approval_reason] if not approved else [])
            + (["Required evidence not current"] if not controls_current else [])
            + (["Outstanding control actions"] if open_actions else [])
        )
        assessed_risks.append({"id": key, "title": string(row.get("title"), f"{key} title"), "owner": owner, "inherent_score": inherent, "proposed_score": proposed,
                               "reported_score": score, "severity": level(score), "reduction_allowed": reduction_allowed, "reason": reason,
                               "required_controls": reqs, "open_actions": open_actions})
    return {"scenario": scenario, "synthetic": True, "as_of": as_of.isoformat(), "controls": assessed_controls,
            "risks": assessed_risks, "actions": assessed_actions,
            "summary": {"controls": len(assessed_controls), "evidence_current": sum(x["status"] == "current" for x in assessed_controls),
                        "control_status": dict(sorted(Counter(x["status"] for x in assessed_controls).items())),
                        "risks": len(assessed_risks), "risk_severity": dict(sorted(Counter(x["severity"] for x in assessed_risks).items())),
                        "risk_reductions_supported": sum(x["reduction_allowed"] for x in assessed_risks),
                        "overdue_actions": sum(x["status"] == "overdue" for x in assessed_actions),
                        "closure_unverified": sum(x["status"] == "closure_unverified" for x in assessed_actions)}}


def csv_value(value: Any) -> str:
    # Preserve text while avoiding spreadsheet formula interpretation.
    text = str(value)
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")) else text


def render_report(result: dict) -> str:
    esc = lambda value: html.escape(str(value), quote=True)
    stats = result["summary"]
    rows = "".join(f'<tr><th scope="row">{esc(c["id"])}</th><td>{esc(c["title"])}</td><td>{esc(c["owner"])}</td><td>{esc(c["status"])}</td><td>{esc(c["reason"])}</td></tr>' for c in result["controls"])
    risks = "".join(f'<tr><th scope="row">{esc(r["id"])}</th><td>{esc(r["title"])}</td><td>{r["inherent_score"]}</td><td>{r["reported_score"]}</td><td>{esc(r["severity"])}</td><td>{esc(r["reason"])}</td></tr>' for r in result["risks"])
    actions = "".join(f'<tr><th scope="row">{esc(a["id"])}</th><td>{esc(a["title"])}</td><td>{esc(a["owner"])}</td><td>{esc(a["due_on"])}</td><td>{esc(a["status"])}</td></tr>' for a in result["actions"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Security governance evidence report</title><style>
:root{{font-family:Arial,sans-serif;color:#142c46;background:#f3f6fa}}*{{box-sizing:border-box}}body{{margin:0}}header{{background:#10263f;color:white;padding:2rem max(1.25rem,calc((100% - 1120px)/2))}}header p{{max-width:740px}}main{{max-width:1120px;margin:auto;padding:1.5rem}}.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:1rem}}.metric,section{{background:white;border:1px solid #d6e0ea;border-radius:12px;padding:1.1rem;margin-bottom:1.2rem}}.metric strong{{font-size:2rem;display:block}}.table{{overflow-x:auto}}.table:focus-visible{{outline:3px solid #006bd1;outline-offset:3px}}table{{border-collapse:collapse;width:100%;text-align:left}}td,th{{border-bottom:1px solid #d6e0ea;padding:.7rem;vertical-align:top}}thead{{background:#e8eff7}}p{{line-height:1.5}}a{{color:#135cad}}@media(prefers-color-scheme:dark){{:root{{color:#eef5ff;background:#152333}}.metric,section{{background:#10263f;border-color:#426487}}thead{{background:#203d5c}}td,th{{border-color:#426487}}a{{color:#9fcaff}}}}</style></head><body><header><p>Enterprise security governance · Synthetic reference implementation</p><h1>{esc(result["scenario"])}</h1><p>Evidence assessment as at {esc(result["as_of"])}. These are sample outputs, not findings about a real organisation or a certification assessment.</p></header><main><div class="metrics">
<div class="metric"><strong>{stats["evidence_current"]}/{stats["controls"]}</strong>Current evidence records</div><div class="metric"><strong>{stats["risks"]}</strong>Risk scenarios</div><div class="metric"><strong>{stats["overdue_actions"]}</strong>Overdue actions</div><div class="metric"><strong>{stats["closure_unverified"]}</strong>Unverified closures</div></div>
<section><h2>Control evidence</h2><p>Current means the recorded review and file checks passed; it is not proof of effective implementation.</p><div class="table" tabindex="0" role="region" aria-label="Control evidence table"><table><thead><tr><th scope="col">ID</th><th scope="col">Control</th><th scope="col">Owner role</th><th scope="col">Evidence state</th><th scope="col">Reason</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>Risk treatment decisions</h2><div class="table" tabindex="0" role="region" aria-label="Risk treatment table"><table><thead><tr><th scope="col">ID</th><th scope="col">Risk</th><th scope="col">Inherent</th><th scope="col">Reported</th><th scope="col">Severity</th><th scope="col">Decision basis</th></tr></thead><tbody>{risks}</tbody></table></div></section>
<section><h2>Remediation tracker</h2><div class="table" tabindex="0" role="region" aria-label="Remediation tracker table"><table><thead><tr><th scope="col">ID</th><th scope="col">Action</th><th scope="col">Owner role</th><th scope="col">Due</th><th scope="col">State</th></tr></thead><tbody>{actions}</tbody></table></div></section>
<p>Independent recorded approval and current evidence are required before reported risk is reduced. Human accountability and legal applicability remain outside this demonstration.</p></main></body></html>"""


def export(result: dict, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    (target / "assessment.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (target / "report.html").write_text(render_report(result), encoding="utf-8")
    for group in ("controls", "risks", "actions"):
        rows = result[group]
        if not rows:
            continue
        with (target / f"{group}.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                writer.writerow({k: csv_value(v) for k, v in row.items()})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", type=Path, default=Path(__file__).parent / "examples/scenario.json")
    parser.add_argument("--as-of", required=True, help="ISO date for deterministic assessment")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.scenario.read_text(encoding="utf-8"))
        result = assess(data, args.scenario.parent, day(args.as_of, "assessment date"))
        export(result, args.out)
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f"Assessment rejected: {exc}\n")
    print(json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
