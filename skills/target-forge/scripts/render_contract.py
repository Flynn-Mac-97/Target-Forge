#!/usr/bin/env python3
"""Validate P2 Target Forge JSON, render Markdown, and enforce strict lint."""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

from lint_contract import URL_RE, lint


TOP_LEVEL = {
    "mode", "status", "status_reason", "north_star", "authority", "outcomes",
    "evidence", "anti_goals", "unknowns", "artifact_manifest",
    "missing_evidence", "falsification",
}
EVIDENCE_LABELS = {
    "USER", "LOCAL", "SUGGESTION", "UNKNOWN",
    "USER-SUPPLIED SOURCE", "BUNDLED SOURCE",
}
AUTHORITY_LABELS = {"USER", "LOCAL", "INFERENCE"}
COSTS = {"small", "medium", "large"}
EVALUATOR_STATUSES = {"STAFFED", "SCHEDULED", "UNSTAFFED"}
NUMERIC_TARGET_RE = re.compile(
    r"(?:\b(?:at most|at least|within|under|over)\s+\d|[<>]=?\s*\d|"
    r"\b\d+(?:\.\d+)?\s*(?:ms|milliseconds?|s|seconds?|minutes?|%|percent|px|rem|em|"
    r"kb|mb|gb|requests?|users?|steps?|errors?|items?|times?)\b)",
    re.IGNORECASE,
)
def nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def list_of_strings(value: Any, require_item: bool = False) -> bool:
    return (
        isinstance(value, list)
        and (bool(value) or not require_item)
        and all(nonempty(item) for item in value)
    )


def normalize(data: Any) -> tuple[Any, list[str]]:
    """Apply only conservative, disclosed P2 downgrades."""
    if not isinstance(data, dict):
        return data, []
    normalized = copy.deepcopy(data)
    notes: list[str] = []
    outcomes = normalized.get("outcomes") if isinstance(normalized.get("outcomes"), list) else []
    evidence = normalized.get("evidence") if isinstance(normalized.get("evidence"), list) else []
    unknowns = normalized.get("unknowns") if isinstance(normalized.get("unknowns"), list) else []
    direction_blocking = any(
        isinstance(item, dict)
        and item.get("classification") == "blocking"
        and item.get("direction_changing") is True
        for item in unknowns
    )
    grounded = any(
        isinstance(item, dict)
        and item.get("label") in {"LOCAL", "USER-SUPPLIED SOURCE", "BUNDLED SOURCE"}
        for item in evidence
    )
    ungrounded_non_user = (
        normalized.get("mode") == "full"
        and not grounded
        and any(
            isinstance(item, dict) and str(item.get("provenance", "")).strip() != "USER"
            for item in outcomes
        )
    )

    if normalized.get("mode") == "full" and (direction_blocking or ungrounded_non_user):
        normalized["mode"] = "evidence_request"
        normalized["status"] = "provisional"
        normalized["outcomes"] = []
        if direction_blocking:
            reason = "A blocking direction-changing decision must be resolved before acceptance outcomes can be set."
            notes.append("Downgraded full contract because a blocking direction-changing unknown exists.")
        else:
            reason = "The supplied evidence does not ground the proposed non-user acceptance outcomes."
            notes.append("Downgraded full contract because proposed outcomes lacked local or supplied grounding.")
            unknowns.append({
                "classification": "blocking",
                "direction_changing": True,
                "text": reason,
                "resolution": "Provide owner-approved criteria or auditable local, user-supplied, or bundled evidence.",
            })
            evidence.append({
                "label": "UNKNOWN",
                "classification": "blocking",
                "reference": "Grounding for proposed acceptance outcomes",
                "scope": "The omitted non-user outcomes only",
                "lesson": "Acceptance criteria cannot be asserted yet",
                "does_not_prove": "That the omitted outcomes are correct",
                "version": "UNKNOWN",
                "confidence": "none",
            })
        normalized["status_reason"] = reason

    has_blocker = any(
        isinstance(item, dict) and item.get("classification") == "blocking"
        for item in unknowns + evidence
    )
    if has_blocker and normalized.get("status") == "complete":
        normalized["status"] = "provisional"
        notes.append("Changed complete status to provisional because blocking evidence or an unknown exists.")

    if normalized.get("mode") == "evidence_request" and normalized.get("outcomes"):
        normalized["outcomes"] = []
        notes.append("Omitted acceptance outcomes in evidence-request mode.")

    if normalized.get("mode") == "evidence_request" and not normalized.get("missing_evidence"):
        requests = [
            f"{item.get('text', '').strip()} Resolution: {item.get('resolution', '').strip()}"
            for item in unknowns
            if isinstance(item, dict) and item.get("classification") == "blocking"
        ]
        normalized["missing_evidence"] = [item for item in requests if item.strip()]
        if requests:
            notes.append("Derived missing-evidence requests from blocking unknowns.")

    return normalized, notes


def validate(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Top level must be a JSON object"]

    missing = sorted(TOP_LEVEL - set(data))
    extra = sorted(set(data) - TOP_LEVEL)
    if missing:
        errors.append("Missing fields: " + ", ".join(missing))
    if extra:
        errors.append("Unknown fields: " + ", ".join(extra))
    if missing:
        return errors

    mode = data.get("mode")
    status = data.get("status")
    if mode not in {"full", "evidence_request"}:
        errors.append("mode must be full or evidence_request")
    if status not in {"complete", "provisional"}:
        errors.append("status must be complete or provisional")
    if not nonempty(data.get("status_reason")):
        errors.append("status_reason must be non-empty")

    north = data.get("north_star")
    if not isinstance(north, dict) or north.get("label") not in {"USER", "INFERENCE"} or not nonempty(north.get("text")):
        errors.append("north_star requires label USER or INFERENCE and non-empty text")

    authority = data.get("authority")
    if not isinstance(authority, list) or not authority:
        errors.append("authority must contain at least one item")
    else:
        for index, item in enumerate(authority, 1):
            if not isinstance(item, dict) or item.get("label") not in AUTHORITY_LABELS or not nonempty(item.get("text")):
                errors.append(f"authority[{index}] requires an allowed label and non-empty text")

    outcomes = data.get("outcomes")
    if not isinstance(outcomes, list):
        errors.append("outcomes must be an array")
        outcomes = []
    if len(outcomes) > 4:
        errors.append("outcomes may contain at most four items")
    outcome_fields = {
        "priority", "outcome", "protected_intent", "responsible_evaluator", "evaluator_status",
        "test_method", "pass", "boundary", "fail", "provenance", "feasibility", "cost",
    }
    for index, item in enumerate(outcomes, 1):
        if not isinstance(item, dict):
            errors.append(f"outcomes[{index}] must be an object")
            continue
        absent = sorted(outcome_fields - set(item))
        if absent:
            errors.append(f"outcomes[{index}] missing: {', '.join(absent)}")
            continue
        if any(not nonempty(item.get(field)) for field in outcome_fields):
            errors.append(f"outcomes[{index}] fields must be non-empty strings")
        if item.get("cost") not in COSTS:
            errors.append(f"outcomes[{index}].cost must be small, medium, or large")
        if item.get("evaluator_status") not in EVALUATOR_STATUSES:
            errors.append(
                f"outcomes[{index}].evaluator_status must be STAFFED, SCHEDULED, or UNSTAFFED"
            )
        if item.get("evaluator_status") == "UNSTAFFED" and status == "complete":
            errors.append(
                f"outcomes[{index}] has an UNSTAFFED evaluator, so status cannot be complete"
            )
        anchors = " ".join(str(item.get(field, "")) for field in ("pass", "boundary", "fail"))
        if NUMERIC_TARGET_RE.search(anchors) and not re.search(
            r"\b(?:USER|SUGGESTION pending calibration)\b", str(item.get("provenance", "")), re.IGNORECASE
        ):
            errors.append(f"outcomes[{index}] numeric target requires USER or SUGGESTION pending calibration provenance")

    evidence = data.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append("evidence must contain at least one record")
        evidence = []
    evidence_fields = {
        "label", "classification", "reference", "scope", "lesson",
        "does_not_prove", "version", "confidence",
    }
    evidence_blocking = False
    local_used = False
    grounded_evidence = False
    for index, item in enumerate(evidence, 1):
        if not isinstance(item, dict):
            errors.append(f"evidence[{index}] must be an object")
            continue
        absent = sorted(evidence_fields - set(item))
        if absent:
            errors.append(f"evidence[{index}] missing: {', '.join(absent)}")
            continue
        if any(not nonempty(item.get(field)) for field in evidence_fields):
            errors.append(f"evidence[{index}] fields must be non-empty strings")
        label = item.get("label")
        classification = item.get("classification")
        if label not in EVIDENCE_LABELS:
            errors.append(f"evidence[{index}].label is not allowed in P2")
        if classification not in {"blocking", "non-blocking", "not-applicable"}:
            errors.append(f"evidence[{index}].classification is invalid")
        if label == "UNKNOWN" and classification == "not-applicable":
            errors.append(f"evidence[{index}] UNKNOWN must be blocking or non-blocking")
        if classification == "blocking":
            evidence_blocking = True
        if label == "LOCAL":
            local_used = True
        if label in {"LOCAL", "USER-SUPPLIED SOURCE", "BUNDLED SOURCE"}:
            grounded_evidence = True
        combined = " ".join(str(item.get(field, "")) for field in evidence_fields)
        if URL_RE.search(combined) and label not in {"USER-SUPPLIED SOURCE", "BUNDLED SOURCE"}:
            errors.append(f"evidence[{index}] URL requires USER-SUPPLIED SOURCE or BUNDLED SOURCE")
        if NUMERIC_TARGET_RE.search(combined) and label not in {"USER", "SUGGESTION"}:
            errors.append(f"evidence[{index}] numeric guidance requires USER or SUGGESTION provenance")

    unknowns = data.get("unknowns")
    if not isinstance(unknowns, list):
        errors.append("unknowns must be an array")
        unknowns = []
    blocking_unknown = False
    direction_blocking = False
    for index, item in enumerate(unknowns, 1):
        if not isinstance(item, dict):
            errors.append(f"unknowns[{index}] must be an object")
            continue
        if item.get("classification") not in {"blocking", "non-blocking"}:
            errors.append(f"unknowns[{index}].classification must be blocking or non-blocking")
        if not isinstance(item.get("direction_changing"), bool):
            errors.append(f"unknowns[{index}].direction_changing must be boolean")
        if not nonempty(item.get("text")) or not nonempty(item.get("resolution")):
            errors.append(f"unknowns[{index}] requires non-empty text and resolution")
        if item.get("classification") == "blocking":
            blocking_unknown = True
            if item.get("direction_changing") is True:
                direction_blocking = True

    if (blocking_unknown or evidence_blocking) and status != "provisional":
        errors.append("Any blocking unknown or evidence record requires provisional status")
    if mode == "evidence_request":
        if status != "provisional":
            errors.append("evidence_request mode must be provisional")
        if outcomes:
            errors.append("evidence_request mode must not invent acceptance outcomes")
        if not direction_blocking:
            errors.append("evidence_request mode requires a blocking direction-changing unknown")
    if mode == "full" and not outcomes:
        errors.append("full mode requires at least one outcome")

    if not list_of_strings(data.get("anti_goals"), require_item=True):
        errors.append("anti_goals must contain at least one non-empty string")
    manifest = data.get("artifact_manifest")
    if not isinstance(manifest, list):
        errors.append("artifact_manifest must be an array")
        manifest = []
    else:
        for index, entry in enumerate(manifest, 1):
            if not isinstance(entry, dict) or set(entry) != {"path", "anchor", "revision"}:
                errors.append(f"artifact_manifest[{index}] requires only path, anchor, and revision")
                continue
            if any(not nonempty(entry.get(field)) for field in ("path", "anchor", "revision")):
                errors.append(f"artifact_manifest[{index}] fields must be non-empty strings")
    if local_used and not data.get("artifact_manifest"):
        errors.append("LOCAL evidence requires an artifact_manifest entry with path, anchor, and hash/revision")
    if mode == "evidence_request" and not list_of_strings(data.get("missing_evidence"), require_item=True):
        errors.append("evidence_request mode requires at least one specific missing-evidence request")
    elif not isinstance(data.get("missing_evidence"), list) or not all(nonempty(x) for x in data.get("missing_evidence", [])):
        errors.append("missing_evidence must be an array of non-empty strings")
    if not nonempty(data.get("falsification")):
        errors.append("falsification must be non-empty")
    return errors


def cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def render(data: dict[str, Any]) -> str:
    lines: list[str] = []
    lines += ["## Contract status", "", f"{data['status']} — {cell(data['status_reason'])}"]
    if data["mode"] == "evidence_request":
        lines += ["", "Contract mode: evidence request."]
    lines += ["", "## North star", "", f"`{data['north_star']['label']}` {cell(data['north_star']['text'])}"]
    lines += ["", "## Authority and protected intent", ""]
    lines += [f"- `{item['label']}` {cell(item['text'])}" for item in data["authority"]]
    lines += ["", "## Must-pass outcomes", ""]
    if data["outcomes"]:
        lines += [
            f"{index}. {cell(item['outcome'])} Protected intent: {cell(item['protected_intent'])}."
            for index, item in enumerate(data["outcomes"], 1)
        ]
    else:
        lines.append("Deferred until the blocking evidence request is resolved; no acceptance outcome is asserted yet.")

    lines += ["", "## Evidence map", "",
              "| Reference | Lane and source tier | Applicable scope and measurement mode | Transferable lesson | Does not prove/transfer | Version/access date | Confidence |",
              "|---|---|---|---|---|---|---|"]
    for item in data["evidence"]:
        label = item["label"]
        if label == "UNKNOWN":
            label = f"UNKNOWN {item['classification']}"
        lines.append(
            "| " + " | ".join([
                f"`{cell(label)}` {cell(item['reference'])}", cell(item["label"]),
                cell(item["scope"]), cell(item["lesson"]), cell(item["does_not_prove"]),
                cell(item["version"]), cell(item["confidence"]),
            ]) + " |"
        )

    lines += ["", "## Acceptance matrix", "",
              "| Priority | Outcome | Evidence, test, and responsible evaluator | Pass | Boundary | Fail | Provenance | Feasibility and cost class |",
              "|---|---|---|---|---|---|---|---|"]
    for item in data["outcomes"]:
        lines.append(
            "| " + " | ".join([
                cell(item["priority"]), cell(item["outcome"]),
                f"Responsible evaluator: {cell(item['responsible_evaluator'])} "
                f"({cell(item['evaluator_status'])}). Method: {cell(item['test_method'])}",
                cell(item["pass"]), cell(item["boundary"]), cell(item["fail"]),
                cell(item["provenance"]), f"{cell(item['feasibility'])}; {cell(item['cost'])}",
            ]) + " |"
        )

    lines += ["", "## Anti-goals", ""]
    lines += [f"- {cell(item)}" for item in data["anti_goals"]]
    lines += ["", "## Unknowns and assumptions", ""]
    if data["unknowns"]:
        lines += [
            f"- `UNKNOWN {item['classification']}` {cell(item['text'])} Resolution: {cell(item['resolution'])}"
            for item in data["unknowns"]
        ]
    else:
        lines.append("- `INFERENCE` No unresolved direction-changing unknown was identified from the supplied evidence.")

    lines += ["", "## Research appendix", "", "- Capability profile: P2 Grounded offline."]
    if data["artifact_manifest"]:
        lines.append("- Artifact manifest:")
        lines += [
            f"  - Path: {cell(item['path'])}; anchor: {cell(item['anchor'])}; revision: {cell(item['revision'])}"
            for item in data["artifact_manifest"]
        ]
    else:
        lines.append("- Artifact manifest: no local artifact used.")
    lines.append("- Missing evidence:")
    lines += [f"  - {cell(item)}" for item in data["missing_evidence"]]
    lines.append(f"- Falsification condition: {cell(data['falsification'])}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_json", type=Path)
    parser.add_argument("output_markdown", type=Path)
    args = parser.parse_args()

    try:
        data = json.loads(args.input_json.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [f"Cannot read valid UTF-8 JSON: {exc}"]}, indent=2))
        return 2

    data, normalizations = normalize(data)
    errors = validate(data)
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, indent=2))
        return 1

    markdown = render(data)
    lint_result = lint(markdown)
    strict_errors = lint_result["errors"] + [f"Strict warning: {warning}" for warning in lint_result["warnings"]]
    if len(markdown.split()) > 700:
        strict_errors.append(f"Rendered P2 contract exceeds 700 words ({len(markdown.split())})")
    if strict_errors:
        print(json.dumps({"ok": False, "errors": strict_errors}, indent=2))
        return 1

    args.output_markdown.write_text(markdown, encoding="utf-8")
    print(json.dumps({
        "ok": True,
        "output": str(args.output_markdown),
        "words": len(markdown.split()),
        "normalizations": normalizations,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
