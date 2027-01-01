# Target suitability decision — Execution 03

## Product (primary)

Retain `Product` as the primary prediction target. Do not merge the two credit-reporting labels in this milestone. The prior audit measured 1,671,759 and 458,587 narrative-bearing rows for the two labels, respectively (2,130,346 combined; approximately 71.8% of 2,966,449 eligible narrative-bearing complaints). Their overlap in 2023 and apparent succession suggest a historical taxonomy transition, but do not establish semantic equivalence. Other Product label variants also exist. Keep the source strings unchanged and avoid an unsupported mapping.

This leaves a heavily concentrated target distribution. The modelling evaluation should report class-wise metrics and the majority-class baseline. Do not silently exclude rare classes at preparation time.

## Issue (conditional secondary target)

Retain the original `Issue` field as metadata in the prepared dataset, but do not start an Issue classifier in the first modelling pipeline. The prior audit reported a 34.2% majority class and approximately 67.0% in the top three classes. This is less concentrated than the two-category merged Product view, but the prior committed summary does not contain the complete Issue class tail, rare-class counts or a measured split-feasibility report. The target-analysis script generates those missing distribution statistics when run against the source CSV. Until reviewed, Issue remains conditional, not selected as a second modelling target.

## Preparation rule

Use eligible complaints in the approved date range that have a non-empty narrative and non-empty Product label. Preserve Product verbatim. Normalize text only by replacing BOM/NUL artefacts, collapsing whitespace and trimming. Do not lowercase, remove punctuation, stem, remove stop words or consolidate labels.
