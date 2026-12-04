# Setup Guide — Claude Project MVP

1. Obtain the implementing organization and customer approval for enterprise Claude usage, data categories, retention, and access controls. Never use an unapproved personal account for customer data.
2. In the approved Claude workspace, create a Project called `Super SAM Power Patterner — Generic Pilot`.
3. Paste PROJECT_INSTRUCTIONS.md into Project instructions (UI names may vary by plan/version).
4. Upload approved, sanitized, versioned reference documents to Project knowledge. Maintain a source manifest outside the Project as the authoritative source index.
5. Store DIAGNOSTIC_INTAKE.md and SKILL_PROMPTS.md as reference templates; invoke each workflow explicitly in a Project chat. Native packaged Skills are optional and are not required for this MVP.
6. Create one conversation per finding and prefix titles with its Finding ID. Start with a completed diagnostic intake.
7. Capture evidence and technical decisions in EVIDENCE_REGISTER.csv, stored in an approved controlled repository. Claude conversation history is not the system of record.
8. Have the named architect approve recommendations before any the target Agile platform story is marked implementation-ready or any playbook is published.
9. Export or manually transfer reviewed stories to the target Agile platform using the team's actual import template and valid choice values.
10. Evaluate pilot cases and security controls before considering API, connector, or ServiceNow integration.

## Source manifest minimum fields
Source ID, document name, owner, version, date, sensitivity, approval, applicable domain, authoritative status, and superseded-by reference.

## Pre-access guardrail
Access pending: documentation review, hypotheses, test plans, KT and shell stories only. Do not claim environment validation or final remediation scope.
