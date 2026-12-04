# Super SAM Publisher Resolution Factory v1.0

## Run
Requires Python 3.10+ only. Extract the ZIP, open a terminal in its folder, run `python app.py`, then visit http://localhost:8765. Use synthetic demo data or import an approved CSV.

## Features
CSV import/upsert; triage into Fast, Pattern, Expert, Unclassified; work queues; owner/status/evidence editing; ServiceNow advisory diagnostic recommendations; configurable deadline and required weekday throughput; evidence/reviewer completion gate; register export; generic Agile story draft export; SQLite persistence and audit event log.

## Limitations
Local prototype only: no authentication, multiuser approval workflow, Claude API, live ServiceNow or target Agile platform integrations. Do not expose on public networks or upload sensitive customer data without approval. Triage is heuristic, not a confirmed diagnosis. The story CSV is generic and requires mapping to the actual target Agile import template. Each row is a work item: confirm distinct-publisher counting and acceptance criteria before relying on metrics. Forecast excludes holidays, leave, and actual velocity.

## Next build
1. Import authoritative publisher master list and validate identifiers.
2. Measure lane distributions and real processing rates.
3. Implement approved Claude Enterprise structured diagnostics and architect review.
4. Add security, authentication, enterprise data governance and read-only ServiceNow access.
5. Map story export to the actual target Agile platform bulk-import template.

## Reusable deployment
Use the Program settings panel or edit `settings.json` to set the engagement name, publisher target, and deadline. The default target/deadline are examples, not commitments. Each deployment should have its own database, authorized source data, and governed review process. Do not use this local prototype as a multi-tenant production system.
