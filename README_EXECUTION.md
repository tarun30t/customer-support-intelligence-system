# Execution 03 — local run instructions

Run from the repository root after confirming the extracted snapshot CSV path:

```bash
python -m pip install matplotlib numpy
python src/data/analyze_targets.py \
  --input data/raw/complaints.csv \
  --output-dir reports/figures
python src/data/prepare_modelling_data.py \
  --input data/raw/complaints.csv \
  --output-dir data/processed
```

The scripts do not train models or build TF-IDF. They do not merge Product labels. Target analysis writes three charts; its JSON summary includes Issue tail statistics.
The modelling dataset keeps the original Product label in both `product` (the
model target) and `product_original` (traceability), and retains Issue as metadata.
The split is deterministic, 80/20 stratified, with seed 42 when feasible.

The scripts enforce the approved date range, January 1, 2022 through August 11,
2026 inclusive. Raw and processed datasets remain untracked; target figures and the JSON audit are generated locally for review.
