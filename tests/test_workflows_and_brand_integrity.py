"""Validation tests for importable n8n v1 workflow JSONs and brand/integrity rules."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = REPO_ROOT / "workflows"

SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9_\-\.]{16,}"),
    re.compile(r"\$env\.[A-Za-z0-9_]+"),
)

FALLIBLE_NODE_TYPES: set[str] = {
    "n8n-nodes-base.httpRequest",
    "n8n-nodes-base.googleSheets",
    "n8n-nodes-base.googleCalendar",
    "@n8n/n8n-nodes-langchain.chainLlm",
}

FORBIDDEN_BRAND_STRINGS: tuple[str, ...] = (
    "16+",
    "16 سنة",
    "للناس العادية",
    "أطفال",
    "الأطفال",
    "9–17",
    "9-17",
    "10 أيام",
    "10-Day",
    "10-day",
    "وظائف طنطا",
)


def _validate_n8n_workflow(workflow_path: Path) -> dict[str, Any]:
    raw_text = workflow_path.read_text(encoding="utf-8")
    for pat in SECRET_PATTERNS:
        assert not pat.search(raw_text), f"Forbidden secret or $env match in {workflow_path.name}: {pat.pattern}"

    data: dict[str, Any] = json.loads(raw_text)
    assert data.get("name"), f"Missing workflow name in {workflow_path.name}"
    assert data.get("settings", {}).get("executionOrder") == "v1"

    nodes = data.get("nodes", [])
    connections = data.get("connections", {})
    assert len(nodes) >= 8, f"Expected substantial production workflow in {workflow_path.name}"

    node_names: set[str] = set()
    node_ids: set[str] = set()
    node_map: dict[str, dict[str, Any]] = {}

    for node in nodes:
        name = node.get("name", "")
        nid = node.get("id", "")
        assert name and name not in node_names, f"Missing or duplicate node name '{name}'"
        assert nid and nid not in node_ids, f"Missing or duplicate node id '{nid}'"
        assert isinstance(node.get("position"), list) and len(node["position"]) == 2
        node_names.add(name)
        node_ids.add(nid)
        node_map[name] = node

    # Validate connection graph integrity
    for src_name, port_map in connections.items():
        assert src_name in node_names, f"Connection source '{src_name}' missing from nodes"
        for _conn_type, branches in port_map.items():
            for branch in branches:
                for edge in branch:
                    target = edge.get("node")
                    assert target in node_names, f"Connection target '{target}' from '{src_name}' missing"

    # Validate production retry + error wiring on every fallible node
    for name, node in node_map.items():
        if node.get("type") in FALLIBLE_NODE_TYPES:
            assert node.get("retryOnFail") is True, f"Fallible node '{name}' missing retryOnFail=true"
            assert node.get("onError") == "continueErrorOutput", (
                f"Fallible node '{name}' missing onError='continueErrorOutput'"
            )
            main_branches = connections.get(name, {}).get("main", [])
            assert len(main_branches) >= 2 and main_branches[1], (
                f"Fallible node '{name}' error output branch (main[1]) is not wired"
            )

    # Webhook workflows must include Respond to Webhook nodes
    has_webhook = any(n.get("type") == "n8n-nodes-base.webhook" for n in nodes)
    has_responder = any(n.get("type") == "n8n-nodes-base.respondToWebhook" for n in nodes)
    assert has_webhook and has_responder
    return data


def test_sales_pipeline_crm_workflow_is_valid_and_complete() -> None:
    path = WORKFLOWS_DIR / "n8n_sales_pipeline_crm.json"
    assert path.is_file()
    data = _validate_n8n_workflow(path)
    names = {n["name"] for n in data["nodes"]}
    assert {
        "Receive Inbound Sales Lead Webhook",
        "Score Lead with AI",
        "Route Hot Priority Lead",
        "Create CRM Deal",
        "Send WhatsApp Follow-up",
        "Append Lead to Google Sheets",
        "Respond 200 Pipeline Synced",
        "Respond 5xx Pipeline Error",
    }.issubset(names)


def test_whatsapp_booking_reminder_workflow_is_valid_and_complete() -> None:
    path = WORKFLOWS_DIR / "n8n_whatsapp_booking_reminder.json"
    assert path.is_file()
    data = _validate_n8n_workflow(path)
    names = {n["name"] for n in data["nodes"]}
    assert {
        "Receive WhatsApp Booking Trigger",
        "Parse Arabic Booking Intent",
        "Check Calendar Slot Availability",
        "Create Booking Calendar Event",
        "Compute T-24h and T-2h Reminder Times",
        "Wait Until T-24h Reminder",
        "Send T-24h WhatsApp Reminder",
        "Wait Until T-2h Reminder",
        "Send T-2h WhatsApp Reminder",
        "Respond 200 Booking Confirmed",
        "Respond 5xx Booking Error",
    }.issubset(names)


def test_package_public_exports_importable() -> None:
    import learnai_30

    assert learnai_30.__version__ == "1.0.0"
    assert len(learnai_30.__all__) >= 30


def test_repository_zero_brand_violations() -> None:
    """Enforce zero forbidden brand strings across all repository source and docs."""
    scan_paths = [
        p
        for p in REPO_ROOT.rglob("*")
        if p.is_file()
        and ".git" not in p.parts
        and ".pytest_cache" not in p.parts
        and "__pycache__" not in p.parts
        and p.name != "test_workflows_and_brand_integrity.py"
        and p.suffix in {".py", ".md", ".json", ".toml", ".cff", ".yml", ".yaml", ".txt"}
    ]
    assert scan_paths, "No repository files found to scan"
    for file_path in scan_paths:
        content = file_path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_BRAND_STRINGS:
            assert forbidden not in content, (
                f"Forbidden brand string '{forbidden}' found in {file_path.relative_to(REPO_ROOT)}"
            )
