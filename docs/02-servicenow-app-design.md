# Super SAM in ServiceNow: app design brief

Goal: rebuild the Super SAM web demo as a ServiceNow scoped application so consultants work cases inside an instance, against that instance's real SAM, HAM, Discovery and CMDB data, with the same gates and knowledge loop as the demo.

Everything marked **(confirm)** must be checked against the installed SDK docs/types or the PDI before it is used. Names below are proposals, not facts.

## Decisions already made

- Build approach: ServiceNow SDK (TypeScript / Fluent), developed in VS Code with Claude Code, installed with `now-sdk install` to a PDI.
- Product rules: `docs/01-master-context-v2.md` (state model, gates, governance).
- AI is **off by default**. A deterministic sample diagnosis is always available. Live AI is an admin opt-in added in a later phase.
- The app only reads platform data outside its own scope.

## Open questions (ask the user when you reach them, not before)

1. Scope name. The format is `x_<company code>_<app>`; the company code is in the PDI's `glide.appcreator.company.code` property **(confirm on PDI)**. Proposed app part: `supersam`.
2. PDI release (e.g. Zurich) and whether the Software Asset Management plugin and its tables are active on the PDI **(confirm)**. Phase 3 depends on it.
3. Which AI route customers will accept: direct outbound call to Anthropic's API, or ServiceNow's own Now Assist / Generative AI Controller with a third-party model (needs the customer's Now Assist licence).
4. Distribution: update set for pilot customers first, or ServiceNow Store (needs Technology Partner Program membership and certification).

## Roles (confirm naming rules in SDK)

| Role (suffix) | Who | Can |
| --- | --- | --- |
| `user` | Consultants | Create and work cases, add evidence, run sample diagnosis |
| `architect` | Approvers | Everything `user` can, plus approve or request changes on diagnoses |
| `mentor` | Senior architects | Everything `architect` can, plus approve promotions and publish playbooks to the shared library |
| `admin` | App admins | Settings, AI switch, data import, demo data |

Roles contain each other upward (architect contains user, and so on).

## Data model (custom tables in scope; final names get the scope prefix)

**case** (extends Task? decide after checking: extending `task` gives number, assignment, work notes and SLAs for free; a standalone table is simpler to certify. Recommend extending `task` **(confirm the SDK supports defining a table that extends task)**.)
- number (auto, prefix `SSC`), short description (title), description
- publisher (string), product (string), optional reference to the platform's software publisher / model records **(confirm table names on PDI)**
- domain: choice SAM, HAM, Discovery, CMDB, IRE
- issue category: choice normalization, discovery, duplicate_ci, asset_ci, entitlement, unknown (set by classifier, editable)
- state: choice unknown, hypothesis, validated, resolved (own field, not task's state, unless mapping cleanly)
- lane: choice fast, pattern, expert, unclassified (computed server-side; read-only on the form)
- blocked (true/false), blocked reason (string, mandatory when blocked)
- environment: DEV, TEST, PROD; instance access: granted, pending, blocked
- priority, assigned to (sys_user)
- observed, expected (multi-line)
- architect (sys_user, set by approval), review decision, review note
- resolution summary, test evidence reference, accepted by (string), resolved at
- playbook (reference to playbook, set when published)

**evidence**: case (reference), evidence id (E1, E2… per case, server-assigned), label, reference text, optional related record (document ID field pointing at a platform record, read-only link), captured at, captured by.

**diagnosis**: case, source (sample / live), model (string), state proposed (unknown / hypothesis), summary, payload (JSON string with observations, missing evidence, hypotheses, investigation, remediation, tests, story, knowledge note), playbooks used, tokens in/out, cost estimate, created by/at. Keep every run; the latest is shown; the one the architect approved is locked (flag).

**playbook**: number (`SSP`), title, domain, issue category, version, symptoms, confirmed root cause, remediation, validation, caveats, owner, approved by, source case, reuse count, shared (true/false; only true after the section 8 rules in `docs/01`), active.

**playbook match**: case, playbook, score (integer), matched at. Recomputed by the matcher.

**competency**: user, level (0–4: Pattern Explorer, Investigator, Builder, Architect, Super SAM Mentor), and counts (diagnoses, resolved, playbooks, approvals) maintained by business rules. **promotion**: user, from level, to level, reviewed by, evidence snapshot, date.

**Settings** as system properties in scope: `ai.enabled` (false), `ai.provider`, `ai.model`, `ai.max_tokens`, `ai.monthly_cost_cap`, `program.target` (1000), `program.deadline`. No secrets in properties.

## Server logic (script includes / server modules)

Port from the demo (`docs/03-port-notes.md` has the exact source to port):
- **Classifier**: word-boundary keyword rules → issue category.
- **LaneService**: derive lane (resolved → fast; strong playbook match, score ≥ 6 → fast; duplicate_ci, entitlement, asset_ci → expert; normalization, discovery → pattern; else unclassified). Recompute on case insert/update and for affected open cases when a playbook is published.
- **PlaybookMatcher**: same issue +3, same domain +1, shared keyword tokens up to +5; candidates at ≥ 5, "fits" at ≥ 6; never match a playbook to its own source case.
- **DiagnosisService**: builds the sample diagnosis from the issue-category templates; later calls the AI provider through one interface (`diagnose(caseData, playbooks) → validated object`), validating the returned JSON shape and rejecting any state other than unknown/hypothesis.
- **StateGate** (business rule, before update on case): allows only the transitions in `docs/01` section 4 and checks each gate server-side (architect role; ≥ 1 evidence; access granted; test evidence + accepted by; root cause for playbook). Rejects with a clear message. Clearing blocked is allowed anytime; resolving clears blocked.
- **CompetencyService**: increments counts on events (diagnosis by owner, resolution by owner, playbook by owner, approval by architect); computes "ready for review"; promotion only through a mentor action that writes a promotion record.

## Read-only platform evidence (phase 3)

A helper that, for a case, finds related platform records and offers them as evidence links, using secure read queries that respect the user's own ACLs (the secure GlideRecord variant; **confirm the class name for scoped apps**). Candidates, each to be confirmed on the PDI before coding: software installations, discovery models, software models, hardware assets, configuration items, discovery status. Never write to these tables.

## UI

- Phase 1: application menu "Super SAM" with modules (My cases, All cases, Blocked, Playbooks, Competency, Settings), platform lists and forms with UI policies, related lists for evidence, diagnoses and matches.
- Phase 4: a workspace UI page (React UI pages are supported in recent SDK versions **(confirm)**) that ports the demo's look and flows: overview with the pattern map, queue with lanes and filters, case slide-over with stepper, diagnosis tabs and review forms, playbook library, team ladder. Data through a scripted REST API in scope **(confirm SDK support)** that enforces the same ACLs. The demo's CSS tokens and motion can be reused; its localStorage, seed data and client-side-only gates cannot.

## AI integration (phase 5)

- Interface first, providers second. Provider A: outbound REST to Anthropic's Messages API using a connection and credential alias for the API key (check the current endpoint, headers and model names in Anthropic's docs at implementation time). Provider B (evaluate): a Now Assist Skill Kit skill or Generative AI Controller with a third-party model.
- System prompt = the rules in the demo's `PROMPT_RULES` plus the case payload as untrusted data and matched playbooks as candidates.
- Before sending: strip or mask fields marked sensitive; log what was sent (field names, sizes), tokens and estimated cost; enforce the monthly cap.
- On failure or when off: sample diagnosis, clearly labelled.

## Testing

- Unit tests for pure server modules (classifier, matcher, lane, sample diagnosis) in Node.
- Automated Test Framework (ATF) tests on the PDI for every gate, ACL and role **(confirm whether ATF tests can be defined in the SDK; otherwise document them as manual scripts)**.
- A seeded demo dataset loaded by an admin-only fix script, flagged as demo, removable.

## Phases and exit criteria

| Phase | Build | Done when (verified on PDI) |
| --- | --- | --- |
| 0. Setup | Scaffold with SDK, auth, install empty app | App record visible on PDI; `docs/STATUS.md` created |
| 1. Data model | Tables, choices, roles, ACLs, menu, lists, forms, demo data fix script | Each role can do exactly what the roles table says; demo data loads and removes cleanly |
| 2. Rules | Classifier, lane, matcher, sample diagnosis, state gates, competency counts | Unit tests pass; every invalid transition is rejected server-side with a message; ATF or manual test log recorded |
| 3. Platform evidence | Read-only evidence picker | Works on PDI tables confirmed to exist; no writes outside scope (checked) |
| 4. Workspace | UI page + scripted REST API | All demo flows work in the page; ACLs enforced on API calls; responsive |
| 5. AI | Provider interface, outbound REST provider, cost log, cap | AI off by default; on with a test key returns a valid diagnosis; malformed responses rejected; cost logged |
| 6. Talent | Ladder, ready-for-review, promotions | Promotion only through mentor action with record |
| 7. Packaging | Update set export, Store readiness review | Clean install on a second PDI from the package; certification self-check items reviewed |
