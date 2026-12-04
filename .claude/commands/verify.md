---
description: Check the current phase against its exit criteria and report evidence
---

1. Read `docs/STATUS.md` and find the current phase in `docs/02-servicenow-app-design.md`.
2. Run the build (and unit tests if any). Show the actual command output summary.
3. For each exit criterion of the phase, state one of: **verified** (with the evidence: command output, PDI record, test result), **installed but untested**, **prepared only**, or **not done**.
4. Search the source for any ServiceNow table, field, API or SDK function that was not confirmed against the SDK docs/types or the PDI, and list them.
5. Check that no credentials, tokens or keys appear in source, config or properties, and that nothing writes to tables outside the app scope.
6. Update `docs/STATUS.md` with the result. Do not mark anything verified without evidence.
