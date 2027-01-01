#!/usr/bin/env python3
"""Stream eligible CFPB narratives into a compact Product modelling dataset."""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

START_DATE = "2022-01-01"
END_DATE = "2025-12-31"
REQUIRED_COLUMNS = {"Product", "Date received", "Consumer complaint narrative"}
OUTPUT_FIELDS = [
    "complaint_id", "complaint_date", "text", "product", "product_original", "issue"
]

PRODUCT_MAPPING = {
    "Credit reporting, credit repair services, or other personal consumer reports":
        "Credit reporting or other personal consumer reports",
}


def canonical_product(label: str) -> str:
    return PRODUCT_MAPPING.get(label, label)


def in_period(value: str) -> bool:
    value = (value or "").strip()[:10]
    return bool(value) and START_DATE <= value <= END_DATE


def validate_columns(reader: csv.DictReader) -> set[str]:
    headers = set(reader.fieldnames or [])
    missing = REQUIRED_COLUMNS - headers
    if missing:
        raise ValueError(f"Missing required CSV columns: {sorted(missing)}")
    return headers


def prepare(input_csv: Path, output_dir: Path) -> dict:
    if not input_csv.is_file():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")
    output_dir.mkdir(parents=True, exist_ok=True)

    total_rows = eligible_date_rows = date_not_in_modelling_period_rows = 0
    missing_product_rows = empty_narrative_rows = 0
    original_counts: Counter[str] = Counter()
    product_counts: Counter[str] = Counter()
    yearly_counts: dict[str, Counter[str]] = {}

    # First pass: inexpensive eligibility checks and class/year counts only.
    with input_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = validate_columns(reader)
        for record in reader:
            total_rows += 1
            date_value = (record.get("Date received") or "").strip()
            if not in_period(date_value):
                date_not_in_modelling_period_rows += 1
                continue
            eligible_date_rows += 1

            original = (record.get("Product") or "").strip()
            if not original:
                missing_product_rows += 1
                continue
            raw_text = record.get("Consumer complaint narrative") or ""
            if not raw_text.strip():
                empty_narrative_rows += 1
                continue

            mapped = canonical_product(original)
            original_counts[original] += 1
            product_counts[mapped] += 1
            year = date_value[:4]
            yearly_counts.setdefault(year, Counter())[mapped] += 1

    usable_rows = sum(product_counts.values())
    if not usable_rows:
        raise RuntimeError("No usable complaints found after filtering.")

    output_path = output_dir / "cfpb_product_modelling_dataset.csv.gz"
    row_count = 0
    # Second pass: preserve narrative text as-is; do not apply speculative NLP cleaning.
    try:
        with gzip.open(output_path, "wt", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()
            with input_csv.open("r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                headers = validate_columns(reader)
                has_issue = "Issue" in headers
                has_id = "Complaint ID" in headers
                for record in reader:
                    date_value = (record.get("Date received") or "").strip()
                    if not in_period(date_value):
                        continue
                    original = (record.get("Product") or "").strip()
                    if not original:
                        continue
                    raw_text = record.get("Consumer complaint narrative") or ""
                    if not raw_text.strip():
                        continue

                    writer.writerow({
                        "complaint_id": (record.get("Complaint ID") or "").strip() if has_id else "",
                        "complaint_date": date_value[:10],
                        "text": raw_text,
                        "product": canonical_product(original),
                        "product_original": original,
                        "issue": (record.get("Issue") or "").strip() if has_issue else "",
                    })
                    row_count += 1

        if row_count != usable_rows:
            raise RuntimeError(
                f"Two-pass consistency check failed: counted {usable_rows}, wrote {row_count}"
            )

        product_path = output_dir / "product_class_distribution.csv"
        with product_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["product", "count", "share"])
            writer.writeheader()
            for label, count in product_counts.most_common():
                writer.writerow({
                    "product": label, "count": count, "share": count / usable_rows
                })

        original_path = output_dir / "product_original_class_distribution.csv"
        with original_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=["product_original", "count", "share"]
            )
            writer.writeheader()
            for label, count in original_counts.most_common():
                writer.writerow({
                    "product_original": label,
                    "count": count,
                    "share": count / usable_rows,
                })

        metadata = {
            "source_file": str(input_csv),
            "source_snapshot": "CFPB snapshot dated 2026-08-11",
            "modelling_date_range": {"start_inclusive": START_DATE, "end_inclusive": END_DATE},
            "exclusion_note": "Records dated 2026-01-01 through 2026-08-11 are excluded from this initial modelling dataset pending investigation of the observed 2026 Product distribution shift.",
            "target": "product (harmonized)",
            "product_mapping": PRODUCT_MAPPING,
            "original_product_labels_preserved": True,
            "issue_retained_as_metadata": True,
            "text_preprocessing": (
                "No substantive preprocessing. Original narrative text is preserved; "
                "strip() is used only to identify empty narratives."
            ),
            "raw_total_rows_scanned": total_rows,
            "eligible_date_rows": eligible_date_rows,
            "usable_rows": usable_rows,
            "original_product_classes": len(original_counts),
            "harmonized_product_classes": len(product_counts),
            "class_distribution": dict(product_counts.most_common()),
            "yearwise_class_distribution": {
                year: dict(counts.most_common())
                for year, counts in sorted(yearly_counts.items())
            },
            "exclusions": {
                "date_not_in_modelling_period": date_not_in_modelling_period_rows,
                "missing_product_within_date_range": missing_product_rows,
                "empty_narrative_with_product": empty_narrative_rows,
            },
            "split": "Not assigned yet. Initial plan is a random stratified train/validation/test split; exact proportions and seed will be selected and documented before model training.",
            "outputs": [
                output_path.name,
                product_path.name,
                original_path.name,
                "preparation_metadata.json",
            ],
        }
        (output_dir / "preparation_metadata.json").write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return metadata
    except Exception:
        output_path.unlink(missing_ok=True)
        raise


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Extracted complaints.csv")
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    args = parser.parse_args()
    print(json.dumps(prepare(args.input, args.output_dir), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise
