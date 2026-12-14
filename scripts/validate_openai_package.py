#!/usr/bin/env python3
"""Validate OpenAI package manifests against the pinned Agent Plugins schemas."""
import argparse
import json
from pathlib import Path
import sys

try:
    import jsonschema
except ImportError as exc:
    raise SystemExit("Install jsonschema (python -m pip install jsonschema)") from exc

p = argparse.ArgumentParser()
p.add_argument("--package-root", type=Path, required=True)
p.add_argument("--schema-dir", type=Path, default=Path("schemas"))
p.add_argument("--report", type=Path)
a = p.parse_args()
root = a.package_root.resolve()
results = []
for filename, schema_name in (("plugin.json", "plugin.schema.json"), ("mcp.json", "mcp.schema.json")):
    data = json.loads((root / filename).read_text())
    schema = json.loads((a.schema_dir / schema_name).read_text())
    # Agent Plugins mcp.schema.json 1.0.0 currently omits the documented
    # extensions.com.openai authentication object and forbids unknown fields.
    # Validate the portable MCP core against the official schema, then check
    # the OpenAI extension against the official submission field contract below.
    # This compatibility handling is documented because the published schema
    # does not yet model that documented OpenAI-specific auth extension.
    schema_payload = json.loads(json.dumps(data))
    if filename == "mcp.json":
        for entry in schema_payload.get("mcpServers", {}).values():
            entry.pop("extensions", None)
    jsonschema.Draft202012Validator.check_schema(schema)
    errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(schema_payload), key=lambda e: list(map(str, e.absolute_path)))
    if errors:
        for error in errors:
            print(f"{filename}: /{'/'.join(map(str, error.absolute_path))}: {error.message}", file=sys.stderr)
        raise SystemExit(1)
    print(f"PASS {filename} against {schema_name}")
    results.append({"check": f"{filename} official schema", "passed": True, "schema": schema.get("$id")})

manifest = json.loads((root / "plugin.json").read_text())
mcp = json.loads((root / "mcp.json").read_text())
ext = manifest["extensions"]["com.openai"]["interface"]
server = mcp["mcpServers"]["seeulair-visitor"]
checks = {
    "plugin ID": manifest["name"] == "seeulair-visitor",
    "display name": ext["displayName"] == "Seeulair",
    "developer name": ext["developerName"] == "King One Interactive",
    "logo path": (root / "assets/logo.png").is_file(),
    "privacy policy URL": ext["privacyPolicyURL"] == "https://support.seeulair.com/article?subject=6",
    "terms URL": ext["termsOfServiceURL"] == "https://support.seeulair.com/article?subject=7",
    "endpoint": server["url"] == "https://lair-space-mcp.seeulair.com/visitor",
    "authentication": server["extensions"]["com.openai"]["auth"]["type"] == "none",
    "auth extension shape": set(server["extensions"]) == {"com.openai"} and set(server["extensions"]["com.openai"]) == {"auth"},
    "OpenAI metadata": ext["developerName"] and ext["privacyPolicyURL"] and ext["termsOfServiceURL"],
}
for label, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} {label}")
    results.append({"check": label, "passed": bool(passed)})
report = {"passed": all(item["passed"] for item in results), "checks": results,
          "schemaNote": "Official mcp.schema.json 1.0.0 omits documented extensions.com.openai.auth; portable core validated against schema and extension checked separately against OpenAI submission contract."}
if a.report:
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(report, indent=2) + "\n")
if not report["passed"]:
    raise SystemExit(1)
