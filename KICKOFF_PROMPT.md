# Kickoff prompt for Claude Code

Open this folder in VS Code, start Claude Code in the integrated terminal (`claude`), and paste the prompt below as your first message. Later sessions: use the short phase prompts at the bottom.

---

## First session prompt (copy everything inside the box)

```
You are joining the Super SAM Power Patterner project. We are building it as a ServiceNow scoped application with the ServiceNow SDK, developed here in VS Code and installed to my Personal Developer Instance (PDI).

Before doing anything else:
1. Read CLAUDE.md, then docs/01-master-context-v2.md, docs/02-servicenow-app-design.md and docs/03-port-notes.md in full.
2. Skim reference/demo/supersam-demo.html (the working web demo we are porting) and reference/python-factory/ (the old prototype, mainly for the bugs listed in docs/03).
3. Check my environment: Node.js version (needs 20+), npm, git. Tell me what is missing.

Then report back, in plain language and briefly:
- what you understand we are building and the phase plan, in your own words;
- anything in the docs that is unclear, contradictory or that you think is wrong;
- the exact questions you need me to answer for Phase 0 only (expect: PDI URL, company code / scope name, release). Do not ask for my password: I will run the auth command myself when you give it to me.

After I answer, do Phase 0 from docs/02:
- initialise a git repo and a sensible .gitignore (never commit credentials or .env);
- scaffold the app with the ServiceNow SDK into this folder without overwriting CLAUDE.md, docs/ or reference/ (if init needs an empty folder, scaffold in a temp folder and move the files in);
- read the installed SDK's own docs and type definitions under node_modules/@servicenow/sdk and summarise for me the exact commands and the Fluent APIs available for tables, roles, ACLs, business rules, script includes, properties, menus, UI pages, scripted REST APIs and ATF tests. Mark anything the SDK does not support;
- give me the auth command to run; after I confirm, build and install the empty app and verify it appears on the PDI;
- create docs/STATUS.md with: verified, unverified, next, blockers, open questions.

Rules that matter most (full list in CLAUDE.md):
- Never invent ServiceNow tables, fields, APIs or SDK functions. Confirm from the SDK docs/types, ServiceNow docs, or the PDI. If you cannot confirm, stop and tell me.
- Say "prepared", "installed" or "verified" precisely. Never claim something works without a recorded test.
- Small verified steps. Stop at the end of each phase and wait for my go-ahead before starting the next.
```

---

## Phase prompts for later sessions

Start each new session with:

```
Read CLAUDE.md and docs/STATUS.md, then continue with Phase <N> from docs/02-servicenow-app-design.md. Confirm every table, field and SDK API before using it. Work in small verified steps, update docs/STATUS.md as you go, and stop at the phase's exit criteria for my review.
```

Useful follow-ups:

- **Review a phase:** `Run /verify and show me the evidence for each exit criterion of the current phase. List anything unverified.`
- **Before Phase 3:** `Check on my PDI which Software Asset Management, hardware asset, Discovery and CMDB tables actually exist and are readable by our roles. Produce a table of name, label, key fields and row count. Do not write to any of them.`
- **Before Phase 5:** `Look up Anthropic's current Messages API documentation (endpoint, headers, model names, pricing) and ServiceNow's options for outbound REST with credential aliases, and propose the provider design. Do not store any key in code or properties.`
- **Packaging:** `Prepare the app for a clean install on a second PDI and list ServiceNow Store certification checks we would fail today.`
