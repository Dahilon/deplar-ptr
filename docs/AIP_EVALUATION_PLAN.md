# AIP Extraction Evaluation Plan

Deplar PTR will use AIP to extract proposed covenant terms and supporting
citations. It will not use an LLM for covenant arithmetic or final approval.

## Evaluation unit

One labeled clause with:

- document and section identifier
- exact supporting excerpt or page reference
- metric name
- operator
- threshold
- unit
- effective date
- required evidence
- reviewer-approved answer

## Initial evaluation set

Build a minimum 30-clause set from legally permitted public filings:

- 10 direct numeric covenants
- 5 reporting or evidence requirements
- 5 conditions precedent
- 5 clauses with exceptions or qualifications
- 5 negative or absent examples where the model should abstain

No synthetic clause may be counted as evidence of real extraction accuracy.

## Metrics

| Metric | Initial gate |
|---|---:|
| Metric classification exact match | >= 90% |
| Operator exact match | >= 95% |
| Numeric threshold exact match | >= 95% |
| Citation points to supporting clause | >= 90% |
| Abstention on unsupported clause | >= 90% |
| Fabricated threshold rate | 0% |

These are prototype acceptance gates, not claims about current performance.

## Failure handling

- Missing citation: reject extraction.
- Conflicting clauses: route to human review.
- Low confidence: do not write structured covenant terms.
- Unsupported metric or unit: abstain.
- Human correction: preserve both proposed and approved values for evaluation.

## Foundry implementation

1. Store labeled clauses as evaluation objects.
2. Run extraction through AIP Logic with only the document and schema in scope.
3. Use AIP Evals to compare proposed values with reviewer-approved labels.
4. Record model, prompt, tool, and dataset versions for every run.
5. Prevent extracted terms from becoming active covenants until approved through
   a governed Action.
