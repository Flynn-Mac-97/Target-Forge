#!/usr/bin/env python3
"""Structural linter for Target Forge End-State Contracts."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_HEADINGS = (
    "contract status",
    "north star",
    "authority and protected intent",
    "must-pass outcomes",
    "evidence map",
    "acceptance matrix",
    "anti-goals",
    "unknowns and assumptions",
    "research appendix",
)
LABELS = ("USER", "SOURCE", "INFERENCE", "SUGGESTION", "UNKNOWN")
VAGUE_WORDS = ("polished", "modern", "intuitive", "premium", "delightful", "seamless")
URL_RE = re.compile(r"https?://[^\s)>]+", re.IGNORECASE)
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)

# A named evaluator is a plan until somebody is actually behind the name. A
# contract whose every row waits on an unstaffed judge cannot be passed, and it
# reads as failing work rather than as unwitnessed work.
STAFFING_RE = re.compile(r"\b(?:STAFFED|SCHEDULED|UNSTAFFED)\b")
UNSTAFFED_RE = re.compile(r"\bUNSTAFFED\b")
# An unknown that decides what a criterion covers lets the graded party choose
# its own scope, so it can never be non-blocking.
SCOPE_UNKNOWN_RE = re.compile(
    r"\b(?:which|what)\b[^.|]*\b(?:count as|counts as|qualif|in scope|scope of|"
    r"is primary|are primary|the list|list of)\b",
    re.IGNORECASE,
)
PROSE_WORD_LIMIT = 600
TOTAL_PROSE_WORD_LIMIT = 1200


def prose_words(text: str) -> int:
    """Word count excluding table rows.

    Precision lives in the acceptance matrix, so counting table cells against a
    prose budget taxes the one section that should be exact.
    """
    lines = [line for line in text.splitlines() if not line.strip().startswith("|")]
    return len(" ".join(lines).split())


def section(text: str, heading: str) -> str:
    pattern = re.compile(
        rf"^##\s+{re.escape(heading)}\s*$\n(.*?)(?=^##\s+|\Z)",
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def lint(text: str) -> dict[str, list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    headings = {h.strip().lower() for h in HEADING_RE.findall(text)}

    for required in REQUIRED_HEADINGS:
        if required not in headings:
            errors.append(f"Missing required heading: {required}")

    status = section(text, "Contract status")
    status_first = status.splitlines()[0].strip().lower() if status else ""
    evidence_request_mode = "contract mode: evidence request" in status.lower()
    if status and not (status_first.startswith("complete") or status_first.startswith("provisional")):
        errors.append("Contract status must begin with 'complete' or 'provisional'")

    north_star = section(text, "North star")
    if north_star and len(north_star.split()) < 8:
        warnings.append("North star may be too thin to name audience, situation, outcome, and boundary")

    acceptance = section(text, "Acceptance matrix")
    if acceptance:
        lowered = acceptance.lower()
        for word in VAGUE_WORDS:
            if re.search(rf"\b{word}\b", lowered):
                warnings.append(f"Acceptance matrix contains subjective adjective requiring anchors: {word}")
        for column in ("pass", "boundary", "fail", "provenance", "feasibility"):
            if column not in lowered:
                errors.append(f"Acceptance matrix does not expose a {column!r} field")
        if not evidence_request_mode:
            if re.search(r"\b(?:low|high)\s+cost\b", lowered):
                errors.append("Use only small, medium, or large evaluation cost classes")
            if not re.search(r"\b(?:small|medium|large)\b", lowered):
                errors.append("Acceptance matrix does not name a small, medium, or large cost class")
            if "responsible evaluator" not in lowered and "evaluator" not in lowered:
                warnings.append("Acceptance matrix does not clearly name a responsible evaluator")
        if re.search(r"\binp\b", lowered) and re.search(r"\b(?:lab|sampled|per[- ]interaction)\b", lowered):
            errors.append("INP field guidance cannot be used as a sampled or per-interaction lab threshold")
        if re.search(r"\bwcag\b", lowered) and re.search(r"\b(?:all applicable|no applicable|conform(?:ance|ant)?)\b", lowered):
            if "complete audit" not in lowered and "full audit" not in lowered:
                errors.append("Broad WCAG conformance requires a complete applicable-criteria audit")

    outcomes = section(text, "Must-pass outcomes")
    outcome_count = len(re.findall(r"^\s*\d+\.\s+", outcomes, re.MULTILINE))
    table_rows = [
        line for line in acceptance.splitlines()
        if line.strip().startswith("|") and not re.match(r"^\s*\|?\s*:?-{3,}", line)
    ]
    acceptance_count = max(0, len(table_rows) - 1)
    if outcome_count and acceptance_count != outcome_count:
        errors.append(
            f"Must-pass outcomes ({outcome_count}) and acceptance rows ({acceptance_count}) must map one-to-one"
        )

    # Evaluator staffing. A row whose judge does not exist is not a feasible
    # test, however carefully its anchors are written.
    unstaffed_rows = 0
    for index, row in enumerate(table_rows[1:], 1):
        if "evaluator" not in row.lower():
            continue
        if not STAFFING_RE.search(row):
            errors.append(
                f"Acceptance row {index} names an evaluator without a staffing marker "
                "(STAFFED, SCHEDULED, or UNSTAFFED)"
            )
        elif UNSTAFFED_RE.search(row):
            unstaffed_rows += 1
    if unstaffed_rows and status_first.startswith("complete"):
        errors.append(
            f"{unstaffed_rows} acceptance row(s) have an UNSTAFFED evaluator, so the contract "
            "cannot be complete"
        )

    evidence = section(text, "Evidence map")
    source_count = text.count("SOURCE")
    appendix = section(text, "Research appendix")
    is_p2 = "p2 grounded offline" in appendix.lower()
    grounded_p2_source = is_p2 and re.search(
        r"\b(?:USER-SUPPLIED|BUNDLED) SOURCE\b", evidence + "\n" + appendix, re.IGNORECASE
    )
    if source_count and not URL_RE.search(evidence + "\n" + appendix) and not grounded_p2_source:
        errors.append("SOURCE labels are present but no HTTP source URL appears in evidence or research sections")

    local_evidence = re.search(
        r"\b(?:inspected project source|project source|source code|local artifact|repository files?)\b",
        evidence,
        re.IGNORECASE,
    )
    if local_evidence:
        if "artifact manifest" not in appendix.lower():
            errors.append("Local source claims require an explicit artifact manifest in the research appendix")
        if not re.search(r"\b(?:commit|revision|sha|content hash)\b", appendix, re.IGNORECASE):
            errors.append("Artifact manifest must freeze a commit, revision, SHA, or content hash")

    unknowns = section(text, "Unknowns and assumptions")
    if unknowns and not any(label in unknowns for label in LABELS):
        errors.append("Unknowns and assumptions section has no evidence-state labels")
    unknown_lines = [line for line in unknowns.splitlines() if "UNKNOWN" in line]
    for line in unknown_lines:
        lowered_line = line.lower()
        if "blocking" not in lowered_line and "non-blocking" not in lowered_line:
            errors.append("Every UNKNOWN must be classified as blocking or non-blocking")
            break
    for line in unknown_lines:
        if "non-blocking" in line.lower() and SCOPE_UNKNOWN_RE.search(line):
            errors.append(
                "An UNKNOWN that decides what a must-pass criterion covers is blocking: "
                "otherwise the graded party sets its own scope"
            )
            break

    has_blocking_unknown = any(
        "blocking" in line.lower() and "non-blocking" not in line.lower()
        for line in unknown_lines
    )
    if has_blocking_unknown and not status_first.startswith("provisional"):
        errors.append("A blocking UNKNOWN requires provisional contract status")
    blocking_language = re.search(
        r"\b(?:not supplied|not provided|must be captured|must be defined|required baseline unavailable)\b",
        unknowns,
        re.IGNORECASE,
    )
    if blocking_language and not status_first.startswith("provisional"):
        errors.append("A blocking prerequisite is missing, so contract status must be provisional")

    if not re.search(r"\bfalsif(?:y|ies|ied|ication)\b", text, re.IGNORECASE):
        errors.append("Contract does not state a falsification condition")

    core = text.split("## Research appendix", 1)[0]
    core_prose = prose_words(core)
    if core_prose > PROSE_WORD_LIMIT:
        errors.append(
            f"Visible prose exceeds the {PROSE_WORD_LIMIT}-word ceiling ({core_prose}). "
            "Table rows are exempt: tighten the writing, not the criteria."
        )
    if prose_words(text) > TOTAL_PROSE_WORD_LIMIT:
        warnings.append(
            f"Total prose exceeds {TOTAL_PROSE_WORD_LIMIT} words; reduce the research appendix"
        )

    if re.search(r"\b(?:self[- ]score|overall score|mean score|scored?\s+[0-4](?:\.\d+)?\s*/\s*4)\b", appendix, re.IGNORECASE):
        errors.append("Do not publish self-awarded quality or incremental-value scores")

    if is_p2:
        total_words = len(text.split())
        if total_words > 700:
            errors.append(f"P2 contract exceeds 700 words ({total_words})")
        if outcome_count > 4:
            errors.append(f"P2 contract exceeds four must-pass outcomes ({outcome_count})")

        for line in text.splitlines():
            if "SOURCE" in line and not re.search(
                r"\b(?:USER-SUPPLIED|BUNDLED) SOURCE\b", line, re.IGNORECASE
            ):
                errors.append("P2 SOURCE claims must be explicitly USER-SUPPLIED SOURCE or BUNDLED SOURCE")
                break

        for line in (evidence + "\n" + appendix).splitlines():
            if URL_RE.search(line) and not re.search(
                r"\b(?:USER-SUPPLIED|BUNDLED) SOURCE\b", line, re.IGNORECASE
            ):
                errors.append("Each P2 external URL requires a same-line USER-SUPPLIED SOURCE or BUNDLED SOURCE label")
                break

        for row in table_rows[1:]:
            numeric_target = re.search(
                r"(?:\b(?:at most|at least|within|under|over)\s+\d|[<>]=?\s*\d|"
                r"\b\d+(?:\.\d+)?\s*(?:ms|milliseconds?|s|seconds?|minutes?|%|percent|px|rem|em|"
                r"kb|mb|gb|requests?|users?|steps?|errors?|items?|times?)\b)",
                row,
                re.IGNORECASE,
            )
            if numeric_target and not re.search(r"\b(?:USER|SUGGESTION)\b", row):
                errors.append("P2 numeric acceptance targets require USER or SUGGESTION provenance")
                break

    return {"errors": errors, "warnings": warnings}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    args = parser.parse_args()

    if not args.contract.is_file():
        print(json.dumps({"errors": [f"File not found: {args.contract}"], "warnings": []}, indent=2))
        return 2

    result = lint(args.contract.read_text(encoding="utf-8"))
    print(json.dumps(result, indent=2))
    return 1 if result["errors"] or (args.strict and result["warnings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
