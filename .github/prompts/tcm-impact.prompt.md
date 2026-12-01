---
description: Perform an engineer-supervised pre-TCM impact review for a pull request.
agent: agent
argument-hint: PR URL, approved repository scope, runtime window and optional replay cutoff
---

Review the PR described here:
${input:review:PR URL, approved repository scope, runtime window and optional replay cutoff}

Follow [the review contract](../tcm/review-contract.md). Work through scope,
cross-repository flow tracing, configuration and runtime consumer
reconciliation, risks, characterization tests, and the TCM summary in that
order. Use the `tcm-scope`, `tcm-tracer`, `tcm-consumers`, `tcm-risks`,
`tcm-tests`, and `tcm-summary` custom agents where available, or apply their
instructions directly. Stop at each engineer gate for review. If the PR or
approved scope is missing, ask for it; do not assume organization-wide access.
Report unavailable integrations or evidence as gaps rather than fabricating
results. Request permission before running code or making any external write.
