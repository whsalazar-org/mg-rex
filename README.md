# MG-FAST

## Pre-TCM impact analysis

This repository contains a starter workflow for an engineer-supervised review of
a pull request. It inventories changed contracts, traces candidate flows and
consumers, identifies evidence gaps, proposes characterization tests, and
drafts a TCM risk summary. It does **not** approve a change.

### Run the starter workflow

1. Enable GitHub Actions and the organization policy allowing Copilot CLI to be
   billed to the organization. The workflow requires `copilot-requests: write`,
   `contents: read`, and `pull-requests: read`.
2. After these files are on the default branch, add the `tcm-review` label to a
   PR, or run **TCM review** from Actions on the default branch and enter a PR
   number. For another review after a change, remove and re-add the label or
   run it manually.
3. Download the run's `tcm-review-<PR number>` artifact. It contains a
   **preliminary PR-only** risk draft and metadata including the base and head
   SHAs and diff truncation status. Review the entire PR yourself if truncated.
   Artifacts are retained for seven days and may contain sensitive source
   details; restrict repository and Actions access accordingly.
4. In a supported Copilot Chat workspace, run `/tcm-impact` and supply the PR
   URL, approved repository scope, runtime observation window, and any relevant
   evidence when prompted. Use the individual `/tcm-*` prompts for staged
   reviews.

The Actions workflow only sends a bounded PR diff to Copilot. It does **not**
query other repositories, configs or runtime logs, generate executable test
files, create a PR, or post a comment. A successful run is not a completed
impact analysis. The prompt files and agents support those follow-on tasks
interactively when the engineer has the required access and integrations.

### Connect evidence sources

Configure approved, read-only GitHub and observability MCP tools in the Copilot
environment used for interactive reviews. Grant cross-repository access only
to the agreed repository list, and add the specific read-only observability
tool names to the `tools` list of `.github/agents/tcm-consumers.agent.md`.
No runtime connector or repository inventory is configured here. Confirm
retention, query permissions, data classification and redaction before using
logs; do not copy credentials, personal data or raw sensitive payloads into
artifacts. Record inaccessible repositories and unavailable sources as gaps.

The label-triggered workflow uses `pull_request_target` to run trusted
default-branch workflow code, fetches PR content only as data, and does not
check out or execute PR code. It gives the model only a read tool and never
grants it shell, edit, or GitHub write tools. PR content and model output are
untrusted; review output before acting on it. Run generated tests against
untrusted code only in an isolated environment without production credentials.

### Pilot

Replay the four rolled-back PRs using only code, configuration and runtime
evidence available before each TCM. For each, record whether the causal
dependency was found and cited, senior-engineer time including review, false
positives, and unresolved gaps. Compare time with the approximately four-hour
manual baseline. Historical evidence that is no longer available is a gap,
not evidence that a consumer did not exist. See
[the review contract](.github/tcm/review-contract.md) for output and gates.
