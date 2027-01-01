# CFPB Dataset — Initial EDA Findings

**Snapshot:** 11 August 2026  
**Eligible complaint period:** 1 January 2022 – 11 August 2026  
**Source:** Hugging Face mirror of the CFPB Consumer Complaint Database. This is a third-party mirror, not an official CFPB-hosted historical snapshot.

## Dataset population

| Measure | Count |
|---|---:|
| Total records in snapshot | 17,021,062 |
| Eligible complaints in date range | 14,608,202 |
| Eligible complaints with narratives | 2,966,449 |
| Narrative availability | 20.31% |

The ZIP archive's SHA-256 was checked against the checksum published by the dataset mirror, and `unzip -t` reported no archive errors.

## Product target

The original labels and counts are retained without canonical merging.

| Product label | Eligible complaints | With narratives |
|---|---:|---:|
| Credit reporting or other personal consumer reports | 11,521,301 | 1,671,759 |
| Credit reporting, credit repair services, or other personal consumer reports | 1,248,996 | 458,587 |
| Debt collection | 767,170 | 273,374 |
| Checking or savings account | 276,583 | 145,383 |
| Credit card | 243,988 | 107,695 |
| Money transfer, virtual currency, or money service | 151,015 | 99,760 |
| Mortgage | 112,077 | 58,108 |
| Credit card or prepaid card | 75,189 | 42,795 |
| Vehicle loan or lease | 70,381 | 36,574 |
| Student loan | 67,259 | 32,727 |
| Payday loan, title loan, personal loan, or advance loan | 35,368 | 18,126 |
| Prepaid card | 18,634 | 10,106 |
| Payday loan, title loan, or personal loan | 10,446 | 6,028 |
| Debt or credit management | 9,795 | 5,427 |

The two credit-reporting labels together account for 2,130,346 narrative-bearing complaints (approximately 71.8% of all narrative-bearing complaints), **if** treated as one category. Their year-wise succession suggests a possible taxonomy transition, but semantic equivalence has not been verified and no merge is approved.

Other Product labels also show apparent historical taxonomy changes (including credit-card/prepaid-card and payday/personal-loan variants). These have not been merged.

## Issue target

Selected examples from the Issue distribution:

| Issue label | Eligible complaints | With narratives |
|---|---:|---:|
| Incorrect information on your report | 7,042,015 | 1,014,851 |
| Improper use of your report | 3,181,310 | 624,709 |
| Problem with a company's investigation into an existing problem | 2,173,870 | 349,196 |
| Attempts to collect debt not owed | 343,167 | 129,091 |
| Problem with a credit reporting company's investigation into an existing problem | 337,252 | 139,198 |
| Written notification about debt | 167,774 | 64,382 |
| Managing an account | 156,736 | 78,967 |
| Took or threatened to take negative or legal action | 121,715 | 23,860 |
| False statements or representation | 86,160 | 32,097 |
| Problem with a purchase shown on your statement | 76,041 | 38,438 |

The largest Issue class represents approximately 34.2% of narrative-bearing complaints. The three largest Issue classes together represent approximately 67.0%.

## Year-wise observations

Year-wise label counts were calculated for narrative-bearing complaints from 2022 through 2026 (through 11 August). The output shows labels appearing and disappearing across years. In particular, the two credit-reporting Product labels overlap in 2023, with the older label present in 2022–2023 and the newer label present from 2023 onward.

This pattern is evidence of a possible taxonomy transition, not proof that the labels have identical definitions. The full year-wise output was reviewed during this execution session; the original labels remain unmodified.

## Preliminary conclusions and limitations

- Product remains the primary classification target.
- Issue remains a possible secondary target, subject to a later suitability assessment.
- Product's majority-class concentration is substantially higher than Issue's when the two credit-reporting labels are provisionally considered together (71.8% versus 34.2%). This comparison is conditional on that proposed merge.
- Product and Issue have different label counts and long-tail characteristics; imbalance should not be reduced to a single metric.
- No taxonomy merges, class weighting, oversampling, or minority-class exclusions have been finalised.
- Narrative availability is only 20.31% of eligible complaints, so modelling conclusions will apply to the narrative-bearing subset, not all complaints.
- This is an initial population audit, not a completed modelling dataset or model evaluation.
