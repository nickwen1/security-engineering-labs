"""Rebuild the inert n8n workflow using only the fixture and three Code nodes."""
from pathlib import Path
import json
import uuid

root = Path(__file__).resolve().parents[1]
folder = root / "workflow"
fixture = json.loads((root / "fixtures/articles.json").read_text())
source = "return " + json.dumps(fixture, indent=2) + ".map(json => ({json}));"
steps = [("Manual test", None), ("Synthetic news", source)]
for name, filename in [("Screen articles", "screen"), ("Simulate Qwen", "mock"),
                       ("Validate and preview", "preview")]:
    steps.append((name, (folder / (filename + ".js")).read_text()))

nodes, connections = [], {}
for i, (name, code) in enumerate(steps):
    kind = "code" if code else "manualTrigger"
    parameters = {"mode": "runOnceForAllItems", "jsCode": code} if code else {}
    nodes.append({"id": str(uuid.uuid5(uuid.NAMESPACE_URL, "https://example.org/lab/" + name)),
                  "name": name, "type": "n8n-nodes-base." + kind, "parameters": parameters,
                  "position": [240 * i, 240], "typeVersion": 2 if code else 1})
    if i:
        previous = steps[i - 1][0]
        connections[previous] = {"main": [[{"node": name, "type": "main", "index": 0}]]}

workflow = {"name": "Week 01 - News security preview", "nodes": nodes,
            "connections": connections, "active": False,
            "settings": {"executionOrder": "v1", "saveManualExecutions": False,
                         "saveDataSuccessExecution": "none", "saveDataErrorExecution": "none"}}
(folder / "manual-preview.json").write_text(json.dumps(workflow, indent=2) + "\n")
