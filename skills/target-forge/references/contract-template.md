# End-State Contract template

Use these headings exactly when creating a standalone contract.

## Contract status

Write exactly `complete` or `provisional`, followed by one sentence. Use `provisional` when any must-pass outcome lacks a required baseline, artifact, authority decision, or feasible validation resource.

## North star

One sentence: `[label] For [audience] in [situation], achieve [observable outcome] while preserving [boundary].`

## Authority and protected intent

- Non-negotiable safety or legal obligations actually in scope
- Explicit user constraints
- Applicable mandatory accessibility requirements
- Task outcome, differentiators, and anti-goals
- Project-specific conflict rule

## Must-pass outcomes

Use a small prioritized list. Each entry names the protected intent it serves. Do not put implementation suggestions here.

## Evidence map

| Reference | Lane and source tier | Applicable scope and measurement mode | Transferable lesson | Does not prove/transfer | Version/access date | Confidence |
|---|---|---|---|---|---|---|

Use `UNKNOWN` instead of an unsupported current claim.

## Acceptance matrix

| Priority | Outcome | Build check (self-verifiable) | Acceptance check, evaluator, and staffing | Pass | Boundary | Fail | Provenance | Feasibility and cost class |
|---|---|---|---|---|---|---|---|---|

Every must-pass outcome appears exactly once. Prefer task/state behavior, recovery, accessibility, real-data handling, and content evidence over cosmetic proxies.

Two columns, two verdicts. The build check is something the builder can run today and must name an executable check. The acceptance check names the independent evaluator and marks them `STAFFED`, `SCHEDULED`, or `UNSTAFFED`. Report both verdicts separately, so build-complete work awaiting an evaluator is not reported as failing work. Any `UNSTAFFED` evaluator on a must-pass outcome forces `provisional` status.

When a criterion asserts that output is correct, name the oracle and state how it is independent of the implementation under test. Validity is not correctness: if the output is structured data, require self-consistency as its own clause, because a well-formed artifact can still be wrong.

Use `small`, `medium`, or `large` cost classes only. A sampled audit can prove only the named criteria, states, platforms, and assistive technologies it covers. Put full conformance behind a complete applicable-criteria audit.

## Anti-goals

- Wrong interpretations
- Mimicry to avoid
- Protected differentiation
- Metrics that can be gamed

## Unknowns and assumptions

Label each item `USER`, `SOURCE`, `INFERENCE`, `SUGGESTION`, or `UNKNOWN`. Mark every `UNKNOWN` as `blocking` or `non-blocking`. State how a direction-changing unknown would alter the contract.

## Optional builder suggestions

List only reversible, non-binding suggestions. Omit this section when the user requested only the target.

## Research appendix

- Capability profile
- Artifact manifest with exact paths, line/component anchors, and commit/revision/hash when local artifacts support claims
- Queries and sources inspected
- Exclusions and conflicts
- Concise research dot points
- Source links
- Falsification condition
