# Port notes: what to carry over, what not to

The web demo at `reference/demo/supersam-demo.html` is the reference for behaviour and look. Its logic is plain JavaScript inside one `<script>` block. Line numbers below are for the copy in this repo.

## Port (logic)

| What | Where in the demo | Port to |
| --- | --- | --- |
| Issue classifier (word-boundary regex rules) | `RULES_CLS` and `classify()`, around line 455–464 | Classifier script include / server module + unit tests |
| Lane rule (derived, never stored as truth) | `laneOf()`, line 467 | LaneService; store the result on the case only as a computed, read-only field |
| Playbook matching and thresholds (`FAST_SCORE = 6`, candidate ≥ 5, never self-match) | `tokens`, `STOP`, `matches()`, lines 474–490 | PlaybookMatcher + playbook match table |
| Sample diagnosis templates per issue category | `offlineDiagnosis()`, line 584 | DiagnosisService sample provider. Keep the "table references are guidance, confirm against release" warning |
| AI prompt rules and response shape | `PROMPT_RULES`, line 672; response normalising in `liveDiagnosis()`, line 688 | AI provider prompt + JSON schema validation |
| Review gate: approve needs ≥ 1 evidence and access granted | submit handler `kind === 'review'`, line 1358 | StateGate business rule (server-side) |
| Resolve gate: implemented summary, test evidence, accepted by | `kind === 'resolve'`, line 1368 | StateGate |
| Playbook publish needs an explicitly written root cause | `publishPlaybook()`, line 1394 | Playbook creation action; plus the section 8 sharing rules |
| Blocked flag with reason, cleared on resolve | `c.blocked` usages | Case fields + business rule |
| Talent levels, criteria, mentor-approved promotion | `LEVELS`, `CRIT`, `promote()`, lines 1179–1220 | CompetencyService + promotion table |
| CSV column auto-mapping and update-only-mapped-fields rule | `FIELD_ALIASES`, `doImport()`, lines 1223–1300 | Import (Import Set or scripted endpoint) |
| Synthetic demo data | `seed()`, line 492 | Admin-only demo data fix script, flagged demo |

## Port (look and feel, phase 4)

- CSS tokens at the top of the `<style>` block (light and dark), type pairing, motion rules, reduced-motion handling.
- Pattern map canvas: `drawPatternMap()`, line 811.
- Case slide-over with stepper, diagnosis tabs with sliding indicator, typed summary, review and resolution forms.

## Do not port

- `localStorage` persistence and the in-page `S` state object; the instance database replaces them.
- Any gate that exists only in the browser. Every gate moves to the server.
- The claude.ai `window.claude.use('sample')` AI call; it only works inside claude.ai. ServiceNow needs its own outbound provider.
- Hard-coded people. Users come from `sys_user`; competency is a table.

## Prototype defects never to reintroduce

From the Python Publisher Resolution Factory (`reference/python-factory/`):

1. Substring keyword matching: "ire" matched inside "required". Use word boundaries.
2. Lane sent back from the edit form and trusted, so lanes never re-sorted. Compute lane on the server.
3. Invalid status silently replaced with a default on import. Reject with a row-level error instead.
4. IDs placed inside inline `onclick` handlers allowed script injection. Never build handlers from data; escape all output.
5. No check on request origin, no CSRF protection. Rely on platform session and CSRF handling; scripted REST endpoints must require authentication and roles.
6. Upload size checked only after reading the whole body. Enforce limits before processing.
7. Duplicated settings panel and duplicated code paths. One source per setting.

From the Claude Project pack (`reference/claude-project-pack/`): leftover placeholder text "the target Agile platform". Use real names or neutral wording.
