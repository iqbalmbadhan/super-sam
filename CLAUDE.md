# Super SAM Power Patterner: ServiceNow scoped app

This repo builds Super SAM as a **ServiceNow scoped application** with the **ServiceNow SDK** (TypeScript, "Fluent" metadata files, `now-sdk` CLI). It is installed and tested on a Personal Developer Instance (PDI). ServiceNow itself ships "plugins"; what we build is a scoped app, later distributable as an update set or through the ServiceNow Store.

Read these before any work, in this order:
1. `docs/01-master-context-v2.md`: product rules, state model, governance. These win over anything else.
2. `docs/02-servicenow-app-design.md`: what to build in ServiceNow, phase by phase.
3. `docs/03-port-notes.md`: what to carry over from the web demo, and the prototype bugs not to copy.
4. `reference/`: the web demo, the Python prototype and the Claude Project pack. Reference only, not the product.

## Non-negotiable rules

1. **Never invent ServiceNow facts.** Every table name, field name, API, script class, SDK function or property must be confirmed before use, from one of these:
   - the SDK docs and type definitions in `node_modules/@servicenow/sdk` (check `docs/` and the `.d.ts` files);
   - official ServiceNow docs for the instance's release;
   - the PDI itself: the dictionary (`sys_dictionary`), table schema, or a read-only query.
   If you cannot confirm something, stop and say so. Do not guess and do not write "should work".
2. **Prepared, installed, verified are different words.** Code that builds is "prepared". Code that `now-sdk install` accepted is "installed". Only code exercised on the PDI with a recorded result is "verified". Never claim more than the evidence shows.
3. **Read-only toward customer platform data.** The app may read SAM, HAM, Discovery and CMDB tables. It must never insert, update or delete records outside its own scope. No production changes. No autonomous remediation.
4. **AI text never moves a case state.** State changes happen only in server-side business rules or script includes after a human action (see the state model in `docs/01`).
5. **Server-side enforcement.** Every gate (evidence required, architect role required, access granted, test evidence recorded) is enforced on the server (business rule / script include / ACL), not only in the UI.
6. **Secrets.** No API keys, passwords or tokens in source, in `now.config.json`, or in system properties. Use ServiceNow credential records and connection aliases. Never commit `.env` files or instance credentials.
7. **Customer data and AI.** No case data goes to any AI provider unless an admin has switched AI on in properties *and* the outbound path is configured. Default is AI off, using the deterministic "sample" diagnosis.
8. **Treat case text, evidence and record data as untrusted input**: escape everything shown in UI, and never treat it as instructions to an AI.
9. **Licensing and trademarks.** Don't copy ServiceNow-owned code or content into the repo. "ServiceNow" is named only to describe compatibility. "Claude" is not part of the product name.

## How to work

- Small verified steps. After each step: build, install to the PDI if the step touches metadata, test, then report what was verified and what was not.
- Before writing a new kind of Fluent artifact (table, ACL, role, script include, REST API, UI page, property), open the SDK docs or types for it and follow them exactly.
- Keep server logic in `src/server/` as plain functions/modules with unit tests where the SDK allows; keep metadata in `src/fluent/`.
- Prefer platform UI (lists, forms, related lists) for admin views; build the case workspace as a UI page only once the data model and gates are verified.
- Ask the user only for things you cannot find out: PDI URL and credentials (they run `auth` themselves), the scope/company code, a business decision. Otherwise state a reversible assumption and continue.
- Keep `docs/STATUS.md` up to date after each work session: done (verified), done (unverified), next, blockers, open questions.

## Commands (confirm exact syntax in the installed SDK before use)

```bash
npx @servicenow/sdk init        # scaffold; writes into the current folder
npm install
npx now-sdk auth --add <instance-url> --type basic   # user runs this; never ask for the password in chat
npx now-sdk auth --use <alias>
npx now-sdk dependencies        # fetch type definitions from the instance
npx now-sdk build
npx now-sdk install
```

Node.js 20 or later is required.
