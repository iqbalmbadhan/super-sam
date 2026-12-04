# Super SAM: ServiceNow app starter kit

Everything Claude Code needs to build Super SAM Power Patterner as a ServiceNow scoped application from VS Code.

## What's inside

| Path | What it is |
| --- | --- |
| `KICKOFF_PROMPT.md` | The first prompt to paste into Claude Code, plus short prompts for later phases |
| `CLAUDE.md` | Project rules Claude Code loads automatically in every session |
| `docs/01-master-context-v2.md` | Product rules: state model, gates, governance (v2) |
| `docs/02-servicenow-app-design.md` | What to build in ServiceNow: roles, tables, logic, UI, AI, phases and exit criteria |
| `docs/03-port-notes.md` | What to port from the web demo, and the old prototype bugs not to repeat |
| `.claude/commands/verify.md` | `/verify` command: checks a phase against its exit criteria |
| `reference/demo/supersam-demo.html` | The latest web demo (open in a browser to click through) |
| `reference/python-factory/` | The old Python prototype (reference only) |
| `reference/claude-project-pack/` | The original Claude Project pack (reference only) |
| `reference/master-context-v1.txt` | The original master context, superseded by docs/01 |

## Before you start

1. **A Personal Developer Instance (PDI)**: free from developer.servicenow.com. Note its URL and release.
2. **Node.js 20 or later** and npm: `node -v` to check.
3. **VS Code** with **Claude Code** installed and signed in.
4. **Git** (recommended): the kit is ready to become a repo; nothing in it is secret.
5. Optional for Phase 3: activate the Software Asset Management plugin on the PDI, if your PDI allows it, so the app has real SAM tables to read.

## Steps

1. Unzip this folder somewhere convenient, e.g. `~/Projects/supersam-servicenow`.
2. Open the folder in VS Code.
3. Open the terminal in VS Code and run `claude`.
4. Paste the first-session prompt from `KICKOFF_PROMPT.md`.
5. Answer its Phase 0 questions. When it gives you the `now-sdk auth` command, run it yourself in the terminal. Never paste your PDI password into the chat.
6. Review each phase when Claude Code stops, then say "go" for the next one.

## Things to keep in mind

- ServiceNow's word "plugin" is reserved for ServiceNow's own packages; ours is a **scoped app**. Customers install it from an update set, or later from the ServiceNow Store (needs Technology Partner Program membership and certification).
- AI is off by default in the app design. Turning it on sends case data to an AI provider, which customer security teams must approve.
- Test only with synthetic data until the security and data-governance checks in the master context are done.
