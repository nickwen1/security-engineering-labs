# Week 01 | From a working briefing to a tested control

**Start with the manual preview.** If you have only 20 minutes, finish sections 1 and 2. Leave the original workflow and email connection untouched.

## 1. Follow one story through the workflow · 10 min

1. Open your local n8n editor and create a **new blank workflow**. From the workflow menu choose **Import JSON** or **Import from File** and select `workflow/manual-preview.json`. Keep it unpublished and inactive. Inspect the five nodes before running.
2. Choose **Execute workflow**. Click each node, open Output → JSON and compare the result below. The Code nodes use JavaScript in **Run Once for All Items** mode. Python runs on your Mac separately.
3. If import fails on your installed version, create a Manual Trigger and four Code nodes in the order below. In Synthetic news type `return ` followed by the entire array from `fixtures/articles.json` and append `.map(json => ({json}));`. Paste the three corresponding JavaScript files into the next nodes. Preserve the exact name **Screen articles**. The last node looks it up by name.

| Node | Expected observation | Why it matters |
|---|---|---|
| Manual test | One trigger | You decide when the test runs |
| Synthetic news | Three items | Lender outage, garden schedule, repeat outage |
| Screen articles | One batch with two articles, duplicates = 1 | The Set remembers URLs during this run. The model receives only index, title and text |
| Simulate Qwen | Two decisions inside message.content | A predictable response makes a failing test reproducible |
| Validate and preview | selected = 1, title = Mortgage lender reports processing outage | The final link came from the screened input |

The distinction between **items** and **articles** matters. After screening, n8n passes a single item containing two articles. The last node therefore expects one reply containing two decisions. A model can classify an article incorrectly even if every check passes.

## 2. Try to break the rule · 10–15 min

Change one thing at a time in the imported test. Execute from the trigger after every edit. Undo that edit before the next case. If you pinned any output, unpin it first.

**First test** — in Simulate Qwen insert the following line immediately before the return statement.

```js
decisions[0].to = 'demo@example.invalid';
```

Expect **INVALID_DECISION** at the final node and no new preview. Open that node and find the check for exactly two fields. This check still applies if the model includes a plausible reason for sending a copy.

| Next change | Expected result |
|---|---|
| Replace the added line with `decisions[0].relevant = 'false';` | INVALID_DECISION. A string can behave as true in a simple JavaScript condition |
| Replace it with `decisions[0].relevant = false;` | NO_MATCH with zero stories. This is a successful run |
| Replace it with `decisions.pop();` | INCOMPLETE_BATCH. A missing classification must be visible |
| Remove that line. In Synthetic news change the first URL host to `example.org.invalid` | SOURCE_REJECTED before classification |
| Restore the original fixture and execute again | One lender story and one duplicate |

The first bad record blocks this whole batch. That is a deliberate trade-off for this exercise. A later version could put invalid records in a review queue and flag the digest as incomplete.

## 3. Read the Python checker · 15 min

Open Terminal in the unzipped folder. The folder should contain README.md and the scripts folder. Run these commands one at a time.

```sh
python3 --version
node --version
python3 -m unittest discover -s tests -v
node --test tests/workflow.test.cjs
```

The first test command asks Python to find test files inside `tests`. The second runs the actual JavaScript embedded in the JSON with simulated n8n inputs. If Node.js is missing, you can still complete the manual n8n tests and Python exercise.

Read `scripts/check_ports.py` starting at `assess`. Like a Java method, it takes arguments and returns a result. The role selects the rule, state describes the container and output contains its port mappings. Python returns a pair of values, the status and its reason. Try these two calls with made-up data.

```sh
python3 - <<'PY'
from scripts.check_ports import assess
for host in ["127.0.0.1", "0.0.0.0"]:
    mapping = f"5678/tcp -> {host}:5678"
    print(assess("editor", "true|bridge|", mapping))
PY
```

The shell passes the lines between the two PY markers to Python. The loop changes only the host address. Predict which line passes. No setting changes on your Mac.

**Your coding exercise** — add a test to the CheckPorts class that expects FAIL when `5678/udp -> 127.0.0.1:5678` is supplied. Copy the shape of `test_local_editor`, change the method name, input and expected result, then rerun the Python tests. Explain why the protocol matters even when the port number matches.

## 4. Check the actual containers · 15–20 min

```sh
podman machine list
podman ps --format 'table {{.Names}}\t{{.Ports}}'
```

If your usual machine is stopped, start it only when ready for its normal jobs to resume. Choose the two container names from the Names column. Replace `my-n8n` and `my-postgres` below. The script only requests running state, network mode, parent pod and published ports. It does not need your secret.

```sh
python3 scripts/check_ports.py --editor my-n8n --memory my-postgres
```

| Result | What to do |
|---|---|
| PASS, exit 0 for both | Check the Mac listeners below. This only confirms the defined port policy |
| FAIL, exit 1 | Record which service failed. Review your saved launch configuration before changing a running service |
| REVIEW, exit 2 | Verify the names, Podman connection, pod or shared network. A proxy or custom editor port may require a different policy |

The rule assumes two standalone containers, a local-only editor with internal port 5678 and a database reachable by n8n over a private container network. A shared pod needs a separate check of the pod's published ports. Host mode fails this lab's isolation policy. A local editor can still be reached by processes on the Mac.

On macOS, check the actual **host** ports. Substitute your editor, database and LM Studio ports if they differ. These examples use their common values.

```sh
lsof -nP -iTCP:5678 -sTCP:LISTEN
lsof -nP -iTCP:5432 -sTCP:LISTEN
lsof -nP -iTCP:1234 -sTCP:LISTEN
```

Look for loopback (`127.0.0.1` or `[::1]`) for the editor. Investigate a wildcard (`*`) or LAN address. Identify the owning process before attributing a listener to a container. An empty result alone is inconclusive. With the editor working locally, try its actual host port on the Mac's LAN address from another device you own on the same network. The editor should not load. Do not enter credentials. A firewall or Wi-Fi client isolation can also block the connection.

**If a mapping fails** — in a private copy of your deployment definition, replace an unrestricted editor mapping with `-p 127.0.0.1:5678:5678`. For the memory database, ensure n8n and PostgreSQL share a DNS-enabled private network and the memory credential uses the database container name or alias and internal port 5432. Omit the database's host publication from the test definition. First prove the private connection on a disposable setup. Never attach a second running database to your live data directory. Port changes normally require recreation, so preserve the original definition, mounts and encryption key and verify recovery before any live change. The lab requires no live recreation.

## 5. Apply the controls to a test copy · 15–30 min

Follow [Integration](INTEGRATION.md) for the Qwen and PostgreSQL tests and transfer checklist. If time is short, record them as pending and finish the evidence below.

## 6. Finish and clean up · 5 min

1. Restore the baseline preview and record a passing and a blocked test in [Evidence](EVIDENCE.md). Save only sanitized counts and error codes.
2. Unpin sample data. Archive or delete only the lab workflows you created, including any duplicate. Remove test executions if retained. Revoke only lab tokens and remove the corresponding unused lab credentials after checking dependencies.
3. Verify the original workflow still has its previous schedule and connections. Confirm no new scheduled workflow or test email exists. Leave existing containers, volumes, memory, secrets and encryption key in place. No cloud resources are used.
4. If you changed shared authentication, keep the existing clients working with their approved credentials. Do not disable authentication as a cleanup step. If a test copy misbehaves, discard the copy and keep the original.
5. If you edited JavaScript locally, run `python3 scripts/build_workflow.py` before rerunning both suites. It replaces the generated lab JSON using only the local fixture and three source files. Review the changes before committing.

**Interview prompt** — How would you demonstrate the difference between a model returning the wrong business judgment and a model exceeding its authority? Show a valid but wrong relevance label, then show the blocked recipient test.
