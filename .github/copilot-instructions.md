# PMO workspace maintenance instructions

Preserve local-first single-user behavior, isolated workspaces, synthetic baseline data and transparent governance rules. Keep scenario writes reversible, validate imported IDs and date relationships, and protect the original baseline. Never introduce employer or client data.

Run python -m unittest discover -s tests -v, python scripts/audit.py, npm run check and the repository browser tests where dependencies are available. Excel imports need the documented optional dependencies. Any changed KPI must reconcile to its source records and Power BI export. Distinguish measured demo outcomes from production claims.
