# Securing a local n8n cyber news briefing

**Week 01 · Python automation and workflow security · 60–90 minutes · No cloud spend**

Can an article influence who gets an email? In this lab the model can mark a story relevant. Only the workflow can select an original link, and the test stops at a preview. A separate Python check flags unexpected Podman port mappings.

[Start the lab](LAB.md) · [Try the real integrations](INTEGRATION.md) · [Record evidence](EVIDENCE.md)

## Architecture and trust boundaries

The existing Mac setup collects news from ten sites in n8n, combines and deduplicates stories, then uses Qwen through LM Studio for financial services relevance. PostgreSQL holds agent memory. A conditional email finishes the daily workflow.

The included manual workflow isolates the decision from the integrations. It uses three synthetic inputs and a simulated model. It has no schedule, network requests, memory writes, credentials or mail node.

| Boundary | Control | Failure signal |
|---|---|---|
| Public content → classifier | Exact fixture origin, bounded fields and batch size, deduplicate by URL | SOURCE_REJECTED or ARTICLE_REJECTED |
| Model → workflow | One ordered Boolean decision per original record, no extra properties | INVALID_DECISION or INCOMPLETE_BATCH |
| Workflow → preview | Rebuild from original fields, keep recipient outside model control | Zero selected becomes NO_MATCH |
| Mac → Podman | Python checks editor mapping and database exposure separately | FAIL or REVIEW, never a silent pass |

## Reproduce

Use Python 3.9+ and Node.js 20+ for offline tests. No package install or cloud account is required. Run from this folder.

```sh
python3 -m unittest discover -s tests -v
node --test tests/workflow.test.cjs
```

Import `workflow/manual-preview.json` into a new n8n workflow and execute it manually. Expected preview of the [original synthetic fixtures](fixtures/articles.json) follows.

```json
{
  "status": "PREVIEW_ONLY",
  "duplicates": 1,
  "selected": 1,
  "stories": [{
    "title": "Mortgage lender reports processing outage",
    "url": "https://example.org/lender-outage"
  }]
}
```

## Results and limitations

The bundled offline tests cover Python policy logic and JavaScript executed with a small simulation of n8n inputs. [Local results](EVIDENCE.md) need separate verification. A valid answer can still be wrong. Within-batch deduplication misses similar headlines with different links. A port mapping alone cannot prove what is reachable on macOS.

## GitHub README outline for the finished project

1. **Problem and threat model** — describe the untrusted article, sensitive credentials and intended recipient.
2. **Architecture** — show where input gets checked, model authority ends and delivery starts.
3. **Implementation** — include the specific control you changed and the reason for it.
4. **Reproduction** — list tested versions, synthetic fixtures and exact test commands.
5. **Evidence** — include one allowed case and one blocked case with observed results.
6. **Trade-offs** — explain a false positive, a residual risk and the next improvement.
7. **Rollback** — document what you removed and how you checked the original workflow.

## Next iteration

Persist deduplication across runs using a small Python test project. Keep model memory independent of the record of which stories were sent.
