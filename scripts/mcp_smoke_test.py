#!/usr/bin/env python3
"""Read-only live smoke test for the published visitor MCP endpoint."""
import argparse
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request

URL = "https://visit.seeulair.com/mcp"
EXPECTED = {
    "get_exhibition": {"short_id": "rrqexykw"},
    "list_exhibits": {"short_id": "rrqexykw", "query": ""},
    "get_exhibit": {"short_id": "rrqexykw", "node_id": "__smoke_test_invalid_node__"},
    "get_route": {"short_id": "s1nv47c1", "to_node_id": 24848},
    "list_panoramas": {"short_id": "rrqexykw"},
    "get_vr_guide": {"short_id": "rrqexykw"},
    "list_exhibition_events": {"short_id": "rrqexykw"},
    "list_faq_questions": {"short_id": "rrqexykw"},
    "ask_ai_guide": {"short_id": "yijufso9", "question": "請簡短介紹這個場域。"},
}

class MCP:
    def __init__(self):
        self.session = None
        self.seq = 0
    def request(self, method, params=None):
        self.seq += 1
        body = {"jsonrpc": "2.0", "id": self.seq, "method": method}
        if params is not None:
            body["params"] = params
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session:
            headers["MCP-Session-Id"] = self.session
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as res:
            self.session = res.headers.get("MCP-Session-Id", self.session)
            raw = res.read().decode()
        if raw.startswith("event:") or "data:" in raw:
            raw = "\n".join(line[5:].strip() for line in raw.splitlines() if line.startswith("data:"))
        return json.loads(raw)
    def notify(self, method, params=None):
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session:
            headers["MCP-Session-Id"] = self.session
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=30):
            pass

p = argparse.ArgumentParser()
p.add_argument("--report", type=Path, default=Path("artifacts/mcp-smoke-test.json"))
a = p.parse_args()
report = {"endpoint": URL, "readOnly": True, "checks": [], "toolCalls": []}
try:
    client = MCP()
    init = client.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "seeulair-openai-smoke-test", "version": "1.0.0"}})
    if "error" in init:
        raise RuntimeError(f"initialize error: {init['error']}")
    client.notify("notifications/initialized")
    report["checks"].append({"name": "initialize", "passed": True})
    listed = client.request("tools/list")
    tools = listed.get("result", {}).get("tools", [])
    names = {t.get("name") for t in tools}
    if names != set(EXPECTED):
        raise RuntimeError(f"tool set mismatch: expected {sorted(EXPECTED)}, got {sorted(names)}")
    report["checks"].append({"name": "exactly eight tools listed", "passed": True, "tools": sorted(names)})
    bad_annotations = [t["name"] for t in tools if not t.get("annotations", {}).get("readOnlyHint", False)]
    if bad_annotations:
        raise RuntimeError(f"tools missing readOnlyHint: {bad_annotations}")
    report["checks"].append({"name": "all tools declare readOnlyHint", "passed": True})
    # Call every advertised read-only tool. Invalid node_id deliberately checks safe error reporting.
    for name in sorted(EXPECTED):
        result = client.request("tools/call", {"name": name, "arguments": EXPECTED[name]})
        if "error" in result:
            item = {"name": name, "passed": False, "error": result["error"]}
            report["toolCalls"].append(item)
            raise RuntimeError(f"{name} returned JSON-RPC error: {result['error']}")
        call_result = result.get("result", {})
        if name == "get_exhibit" and not call_result.get("isError", False):
            # A backend may return a structured not-found response as ordinary content.
            serialized = json.dumps(call_result, ensure_ascii=False).lower()
            if not any(marker in serialized for marker in ("not found", "找不到", "不存在", "invalid", "error")):
                raise RuntimeError("get_exhibit invalid node_id did not produce a clear not-found/error result")
        report["toolCalls"].append({"name": name, "passed": True, "isError": bool(call_result.get("isError", False))})
    report["checks"].append({"name": "all eight tools invoked", "passed": True})
    invalid = client.request("tools/call", {"name": "get_exhibition", "arguments": {"short_id": "__invalid_smoke_test_id__"}})
    invalid_result = invalid.get("result", {})
    invalid_text = json.dumps(invalid_result, ensure_ascii=False).lower()
    invalid_handled = bool(invalid_result.get("isError")) or any(marker in invalid_text for marker in ("not found", "找不到", "不存在", "invalid", "error"))
    if "error" in invalid or not invalid_handled:
        raise RuntimeError("invalid short_id did not produce a clear error/not-found result")
    report["checks"].append({"name": "invalid short_id handled clearly", "passed": True})
except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError, KeyError) as exc:
    report["error"] = str(exc)
    report["passed"] = False
else:
    report["passed"] = True
finally:
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
if not report["passed"]:
    raise SystemExit(1)
