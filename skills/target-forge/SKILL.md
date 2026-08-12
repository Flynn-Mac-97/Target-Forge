---
name: target-forge
description: Turn vague or comparison-based product goals into evidence-backed End-State Contracts. Use to improve a UI, define premium quality, choose comparators, or create testable acceptance criteria.
---

# Target Forge

Define the finish line before building. Preserve the user's intent; never turn taste, famous-product mimicry, or remembered claims into requirements.

## Choose one route

- **P1 Full:** browsing and artifact inspection are available. Follow the self-contained fast workflow below. Do not read other references unless the task presents an evidence conflict or unusual profile question.
- **P2 Grounded offline:** browsing is unavailable. Read [references/p2-compact-template.md](references/p2-compact-template.md) and its linked schema/example; generate schema-constrained JSON; render it with `scripts/render_contract.py`. Never recall external facts from memory.
- **P3 Text only:** neither browsing nor artifacts are available. Return a provisional intent-and-evidence brief: protected intent, direction-changing unknowns, proposed evidence lanes, and the evidence needed for acceptance criteria. Do not claim an evidence-backed target.
- **P4 No native skills:** apply the matching P1–P3 semantics from explicitly supplied instructions.

## Non-negotiable rules

1. Preserve the audience, job, outcome, constraints, differentiators, and anti-goals stated by the user.
2. Safety and applicable law come first. Apply mandatory accessibility requirements only when in scope.
3. Label material claims `USER`, `SOURCE`, `LOCAL`, `INFERENCE`, `SUGGESTION`, or `UNKNOWN`.
4. Cite current external claims. Use comparators only for the dimension they demonstrate; state what does not transfer.
5. Make each must-pass outcome observable. Name evidence, test, responsible evaluator, pass/boundary/fail anchors, feasibility, and cost (`small`, `medium`, or `large`).
6. Never turn field/population guidance into a sampled lab threshold. Never claim broad standards conformance from sampled checks.
7. A missing baseline, owner decision, artifact, or validation resource that prevents judgment makes the contract `provisional`.
8. Local evidence requires exact path, relevant line/component anchor, and commit/revision/content hash.
9. Keep optional implementation ideas outside acceptance criteria.
10. State what would falsify the target. Do not publish a self-score.
11. Cite the specific official interaction pattern when acceptance depends on behavior such as modal focus containment, Escape, or focus return; a broad standard citation is not a substitute.
12. Distinguish literal input bytes from the application's stored representation. Trimming, normalization, sanitization, or serialization means “preserved wording” is not automatically byte-for-byte preservation.

## P1 fast workflow — five-minute default

Finish within five minutes unless the user grants more time.

### 1. Frame in one pass

Extract audience, situation, desired outcome, current artifact, platform, constraints, named references, differentiators, and anti-goals. Ask only a question whose plausible answers would change a must-pass outcome. If an answer is unavailable, proceed provisionally and label the branch.

### 2. Inspect and research once

- Inspect the relevant local artifact once; freeze only files supporting material claims.
- Run one parallel batch of at most three focused searches.
- Retain at most three external references: a direct analogue or mechanism exemplar, an optional complementary exemplar only if it changes a criterion, and an authoritative standard or primary source.
- Prefer normative, official, first-party, and primary sources. Stop when each material criterion has support or a labelled evidence request.
- Do not browse adjacent ideas. At the cutoff, use `UNKNOWN` and deliver a provisional contract.

### 3. Forge the target

Write one north star: audience + situation + observable outcome + protected boundary. Derive at most four prioritized outcomes. Comparators supply mechanisms, not a feature shopping list. Unqualified adjectives such as “premium,” “modern,” “intuitive,” and “seamless” cannot appear as pass criteria.

### 4. Deliver this compact contract

Use these headings exactly:

1. `## Contract status` — `complete` or `provisional` plus reason.
2. `## North star`
3. `## Authority and protected intent`
4. `## Must-pass outcomes` — numbered, at most four.
5. `## Evidence map` — reference, source tier/lane, scope/mode, transferable lesson, non-transfer, version/date, confidence.
6. `## Acceptance matrix` — priority, outcome, evidence/test/evaluator, pass, boundary, fail, provenance, feasibility/cost.
7. `## Anti-goals`
8. `## Unknowns and assumptions` — every `UNKNOWN` is `blocking` or `non-blocking`.
9. `## Optional builder suggestions` — omit if unnecessary.
10. `## Research appendix` — capability, artifact manifest, concise sources/exclusions, falsification.

Keep the visible core at or below 900 words. Reserve the final minute to stage the Markdown and run:

```bash
python scripts/lint_contract.py path/to/contract.md --strict
```

Repair once. If strict lint still fails, report the blocker instead of delivering an invalid contract.

## P2 renderer

Constrain generation with `references/p2-contract.schema.json`. Then run:

```bash
python scripts/render_contract.py path/to/draft.json path/to/contract.md
```

The renderer may safely downgrade ungrounded work to an evidence request. On failure, repair the invalid JSON once using the exact errors and the same schema. Deliver only renderer-produced Markdown.

## Final check

Before delivery confirm: protected intent unchanged; every factual claim resolvable; no arbitrary threshold; sampled scope bounded; outcomes map one-to-one to acceptance rows; tests are feasible; blockers cause provisional status; falsification is present; word/outcome caps hold.
