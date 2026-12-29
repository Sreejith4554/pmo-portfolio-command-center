# Verification strategy and reproducible evidence

Run `python -m unittest discover -s security_governance/tests -v` from the repository root. Tests use disposable copies of synthetic files and do not touch the existing PMO database or network.

The targeted suite includes baseline result counts, file tampering and missing evidence, incorrect/self review, future dates, stale evidence, path traversal and symlink escapes, duplicate IDs, unknown controls, invalid risk scores, open actions, old approvals, unauthorised approvers, premature closure, synthetic-only flag, escaped report content, named keyboard-focusable scrolling regions, spreadsheet formula neutralisation and export consistency.

Generate the sample with:

```sh
python security_governance/assess.py --as-of 2026-12-29 --out /tmp/security-assessment
```

The versioned sample report and JSON are for reproducibility. The dedicated workflow regenerates them at the fixed test date and compares bytes, preserving full existing PMO validation.

Unverified: digital signatures, control effectiveness, deployment architecture, real evidence identity and confidentiality, third-party compliance. The 1 MiB per-file limit and controlled relative paths are demonstration guardrails, not a complete hostile-input security boundary. Do not use hostile or real records in this tool. No external API or package is required for this module.
