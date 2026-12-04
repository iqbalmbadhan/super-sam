# Status

Updated by Claude Code at the end of each work session.

## Current phase
Phase 0 (setup): **exit criteria met on 2026-12-05**. Waiting for the owners' go-ahead before starting Phase 1.

## Verified (with evidence)
- **The empty app is installed on the PDI.**
  - `now-sdk install` reported "Installation completed" on 2026-12-05.
  - Rollback context: `a62def803b0d931036d28e0f23e45acb`.
  - A read-only query of `sys_app` for `scope=x_2337041_supersam` returned one record: name "Super SAM Power Patterner", version 0.0.1, sys_id `da6672b5d0f840039ac6bd4d54dcfa02`, created 2026-12-04 19:42:26 in instance time.
- The scope is `x_2337041_supersam`. It matches the PDI company code, `glide.appcreator.company.code` = `2337041`.
- PDI release, from `sys_properties.glide.war`: `glide-brazil-08-25-2026__patch2m-11-05-2026` (Brazil, patch 2m).
- SDK 4.14.4 runs on the local Node version (engines: node >= 20.18.0).
- `now-sdk auth` works with alias `supersam-pdi`; the user ran it.
- The SDK supports these Fluent APIs, confirmed from the SDK docs in `node_modules/@servicenow/sdk/docs/api`:
  - Table (including `extends: 'task'`), Role, Acl, BusinessRule, ScriptInclude (script is string-only), Property, ApplicationMenu, UiPage (including React), RestApi, Test and TestSuite (ATF).
  - Demo data uses `Record` with `$meta.installMethod: 'demo'`.
  - Modules are defined as `Record` on `sys_app_module`; there is no dedicated Module API.
  - No fix script API is documented.

## Prepared or installed, not verified
- None. The app contains no metadata yet: `src/fluent` is empty.

## History
- The first scope, `x_aiinfos_supersam`, was refused on install with "Unable to install third party application", because it did not match the PDI company code.
  - Execution trackers: `e96b2fcc3bc9931036d28e0f23e45ace` and `f43c27403b0d931036d28e0f23e45a06`. Both installs rolled back.
  - The owners chose option A: re-scope to `x_2337041_supersam`.
  - Consequence: a vendor prefix obtained later (for example, for the Store) means a re-scope before the first customer install.

## Next
- Phase 1 (data model), after the owners' go-ahead.
- Decide the doc issues below before building the case table and gates.

## Blockers
- None.

## Open questions
- Is the Software Asset Management plugin active on the PDI? Not checked yet. Phase 3 depends on it.
- AI route (direct Anthropic API or Now Assist), and distribution (update set or Store; the Store needs a vendor prefix).
- Doc issues raised in session 1, not yet decided:
  1. Unknown → Hypothesis: the demo moves the state automatically when a diagnosis is generated. Proposed: a human "Accept as hypothesis" action, so that AI text never moves the state.
  2. A case table extending `task` inherits `state`, so our state needs its own field, such as `case_state`.
  3. Promotion must not auto-grant roles (that would write `sys_user_has_role`). Keep the competency level separate from role assignment.
  4. Can an architect approve their own case? The server should record the logged-in user, not a typed name.
  5. The demo's resolve step has no state or field checks; the server gate must add them.
  6. Classifier rule order: the asset rule runs before the entitlement rule, so "software asset … license compliance" is classified as asset_ci.
  7. "Customer accepts" is a free-text name, which is weak evidence.
- `npm install` reported audit warnings in SDK dependencies. They were not force-fixed; review them before packaging.
