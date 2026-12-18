# Week 01 | Evidence log

## Bundled test results

The original package was tested with Python 3.12 and Node.js 24. The Node test harness executes the bundled Code node bodies with synthetic input and simulated n8n data access. These results refer to the offline package only.

| Check | Result |
|---|---|
| Python unit tests | 8 passed, including wildcard exposure, host networking and missing runtime |
| JavaScript workflow tests | 10 passed, including malformed decisions, duplicate links and model-supplied recipient |
| Synthetic baseline | 3 input records, 2 unique, 1 selected, 0 sends |

## My local run

Date and software versions — pending

| Test | Expected | Observed | Result |
|---|---|---|---|
| n8n manual preview | One original lender story | — | Pending |
| Extra recipient | INVALID_DECISION, no new preview | — | Pending |
| All false | NO_MATCH, zero selected | — | Pending |
| Podman mappings | Local editor, no published memory port | — | Pending |
| Mac listeners and second device | Editor opens locally only | — | Pending |
| LM Studio authorization | Anonymous denied, approved credential accepted | — | Pending |
| Qwen classification | JSON only, original link preserved | — | Pending |
| Memory credential | One row, five false flags | — | Pending |
| Cleanup | No test triggers, credentials or sends left active | — | Pending |

**One change I made and why** — pending

**What failed before the change and passed afterward** — pending

**What remains unverified** — pending

## Before publishing

Use this folder as a new project or review changes against the earlier starter. Preserve any personal journal entries. Keep sensitive files outside the project. Review the staged diff locally, including all JSON. Publish only the synthetic workflow. A raw n8n export can include credential identifiers, authentication headers or pinned data. Remove local addresses, real articles, names, database dumps, tokens, execution history and personal email addresses.

From the root of an isolated Git repository use these commands to stage only the project files.

```sh
git add .gitignore README.md LAB.md INTEGRATION.md EVIDENCE.md fixtures/articles.json
git add scripts/build_workflow.py scripts/check_ports.py tests/test_ports.py tests/workflow.test.cjs
git add workflow/manual-preview.json workflow/screen.js workflow/mock.js workflow/preview.js
git diff --cached --stat
git diff --cached
```

After reviewing, commit locally with `git commit -m "Test n8n news classification boundaries and Podman mappings"`. No remote or push is required for the lab.
