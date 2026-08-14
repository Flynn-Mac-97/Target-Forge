# Evidence policy

## Default five-minute search protocol

Use one parallel pass of at most three focused queries and retain no more than three external references. Prefer the official or primary page that directly supports a bounded claim. Do not expand into adjacent research once the necessary criterion and test are supported. At the time cutoff, mark missing evidence `UNKNOWN` and deliver a provisional contract rather than continuing the search.

## Source hierarchy

1. Normative standards, applicable law, and official platform guidance for requirements within their scope.
2. First-party product documentation or directly inspected artifacts for product behavior.
3. Primary or peer-reviewed research for empirical claims.
4. Reputable secondary analysis for discovery, interpretation, or corroboration.
5. Remembered or hypothetical examples only as labelled analogies, never factual evidence.

## Applicability test

Before transferring a lesson, compare:

- audience and expertise;
- job and success outcome;
- platform and input method;
- risk and reversibility;
- operating environment;
- product maturity and constraints;
- quality dimension actually evidenced.
- population and measurement mode: field versus lab, aggregate versus individual, sampled versus exhaustive;

Transfer only the matching lesson. Name every material mismatch.

Quantitative thresholds transfer only when the source supports the same population, measurement mode, and decision use. Otherwise cite the source only as context and label the proposed threshold `SUGGESTION` pending calibration.

## Test-input provenance

Test data is evidence, and it is graded like evidence. Record who authored the inputs, when, and how they were obtained.

- Builder-authored inputs prove that a mechanism runs. They cannot establish real-world correctness, because the party being measured chose the exam.
- Inputs drawn from the real population are the only evidence that a detection, parsing, or recognition criterion holds in use.
- A criterion whose evidence is a builder-generated corpus states that fact in the Provenance column and keeps a labelled evidence request for real inputs.
- Name the composition the corpus must have, and check the delivered corpus against it. A named category that never arrives is a silent gap.

## Confidence

- `high`: current normative or first-party evidence in matching scope;
- `medium`: primary research or triangulated indirect evidence with bounded transfer;
- `low`: analogy, incomplete access, or unresolved conflict;
- `unknown`: current evidence unavailable.

Confidence describes evidence strength, not numeric probability.

## Search record and stopping rule

Record query, source, source tier, access date/version, applicable scope, transferred claim, exclusion reason, conflict, and confidence.

For local artifacts, record exact path, relevant component or line anchor, frozen repository commit or file-content hash, and the claim supported. If the workspace is dirty, identify which inspected files differ from the frozen revision. An unnamed “project source” is not auditable evidence.

Stop when:

- each material claim uses the highest available tier;
- all three evidence lanes were considered;
- a second query formulation adds no new requirement, conflict resolution, priority change, or verification method; or
- the explicit research budget is exhausted.

When budget or access stops the search, label affected claims `UNKNOWN` and keep them out of must-pass criteria unless supplied by the user.

## Conflict handling

Resolve by authority and scope, not source count. Safety and applicable law cannot be overridden. Expose unresolved direction-changing conflicts and ask the user or branch the contract.

## Automatic evidence failures

- fabricated citation or product behavior;
- memory presented as a current fact;
- source wording stretched beyond its scope;
- prestige used as the reason a comparator applies;
- decisive conflict omitted;
- inference or suggestion presented as sourced fact.
- broad conformance claimed from a sampled or automated-only audit;
- field guidance repurposed as a per-interaction lab requirement without supporting evidence.
- decisive local behavior claimed without an exact artifact manifest and frozen revision/hash.
- builder-authored test data presented as external validation.
- a correctness claim whose oracle is derived from the implementation or from the same generator that produced the inputs.
