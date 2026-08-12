# Capability profiles

Declare the profile used. Preserve intent and evidence semantics when tools differ.

Support status: P1 is the primary supported research workflow. P2/P3 are truthful-degradation profiles, not substitutes for comparison research. Small local-model P2 behavior remains experimental and must use the schema/renderer; failure there does not downgrade P1 quality, but that model/profile must not claim a completed comparison-backed target.

## P1 Full

Browsing, citations, artifact inspection, and native skill activation are available. Produce the full evidence-backed contract and research log.

## P2 Grounded offline

Artifact inspection and skill instructions are available, but live browsing is not. Use only user-supplied or bundled versioned sources and auditable local artifacts. Never rely on model memory for external facts, URLs, dates, standards versions, product behavior, or numeric thresholds. Mark missing evidence `UNKNOWN blocking` or `UNKNOWN non-blocking`; any blocking unknown makes the contract provisional. Use the compact P2 template, at most four outcomes, and at most 700 total words. Omit unsupported comparator research instead of filling the template mechanically.

## P3 Text only

No browsing or artifact access. Produce a provisional intent-and-evidence plan: protected intents, direction-changing questions, proposed evidence lanes, tentative acceptance structure, and explicit unknowns. Do not claim the target is evidence-backed or complete.

## P4 No native skills

The canonical instructions are supplied explicitly rather than activated natively. Apply P1, P2, or P3 tool semantics unchanged. Installation differences must not alter authority, protected intent, evidence labels, or required output sections.

## Capability fallback rule

An unavailable capability reduces claim completeness, never truthfulness. Do not replace unavailable evidence with memory or a generic checklist. State which verification steps require a more capable environment.
