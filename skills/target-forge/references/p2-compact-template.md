# P2 structured contract protocol

Do not write contract Markdown yourself. Constrain generation with [p2-contract.schema.json](p2-contract.schema.json), create UTF-8 JSON with this shape, and pass it to `scripts/render_contract.py`.

```json
{
  "mode": "full | evidence_request",
  "status": "complete | provisional",
  "status_reason": "short reason",
  "north_star": {"label": "USER | INFERENCE", "text": "audience, situation, outcome, boundary"},
  "authority": [{"label": "USER | LOCAL | INFERENCE", "text": "protected intent"}],
  "outcomes": [{
    "priority": "Must",
    "outcome": "observable result",
    "protected_intent": "authority item served",
    "responsible_evaluator": "role that performs the test",
    "evaluator_status": "STAFFED | SCHEDULED | UNSTAFFED",
    "test_method": "artifact and method",
    "pass": "pass anchor",
    "boundary": "boundary anchor",
    "fail": "fail anchor",
    "provenance": "USER | INFERENCE | SUGGESTION pending calibration",
    "feasibility": "available requirement",
    "cost": "small | medium | large"
  }],
  "evidence": [{
    "label": "USER | LOCAL | SUGGESTION | UNKNOWN | USER-SUPPLIED SOURCE | BUNDLED SOURCE",
    "classification": "blocking | non-blocking | not-applicable",
    "reference": "literal source or evidence request",
    "scope": "bounded scope and measurement mode",
    "lesson": "what transfers",
    "does_not_prove": "explicit limit",
    "version": "supplied version, local hash, or UNKNOWN",
    "confidence": "high | medium | low | none"
  }],
  "anti_goals": ["wrong interpretation or gameable proxy"],
  "unknowns": [{
    "classification": "blocking | non-blocking",
    "direction_changing": true,
    "text": "missing decision or evidence",
    "resolution": "who supplies what"
  }],
  "artifact_manifest": [{"path": "exact local path", "anchor": "line or component", "revision": "hash or revision"}],
  "missing_evidence": ["specific request and acquisition method"],
  "falsification": "condition showing the target is wrong or incomplete"
}
```

Rules enforced before Markdown exists:

- Maximum four outcomes and 700 rendered words.
- Any blocking unknown requires `provisional`.
- Any blocking direction-changing unknown or ungrounded non-user outcome is safely downgraded by the renderer to `evidence_request`; unsafe outcomes are omitted.
- `full` mode requires at least one outcome and one-to-one acceptance rendering.
- Every outcome has separate `responsible_evaluator` and `test_method` fields; the renderer combines them explicitly.
- Every outcome declares `evaluator_status`. `UNSTAFFED` means nobody is behind the name yet, and it forces `provisional`.
- Numeric acceptance targets require `USER` or `SUGGESTION pending calibration` provenance.
- A URL is allowed only in a `USER-SUPPLIED SOURCE` or `BUNDLED SOURCE` evidence record.
- No plain `SOURCE` label exists in P2.
- `full` mode without local or supplied/bundled grounding may contain only outcomes whose provenance is literally `USER`; otherwise use `evidence_request`.
- Falsification is mandatory.

Read [p2-valid-example.json](p2-valid-example.json) before the first P2 run. It is canonical syntax, not evidence for the user's task. If the first render fails, repair the invalid JSON under the same schema using the exact renderer errors.
