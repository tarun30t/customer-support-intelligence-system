#!/usr/bin/env python3
"""Stream CFPB complaint narratives into a reproducible Product dataset."""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SEED = 42
TEST_SIZE = 0.20
START_DATE = "2022-01-01"
END_DATE = "2026-08-11"
REQUIRED_COLUMNS = {"Product", "Date received", "Consumer complaint narrative"}
OUTPUT_FIELDS = [
    "complaint_id", "complaint_date", "text", "product", "product_original", "issue", "split"
]


def clean_text(value: str) -> str:
    """Conservative cleanup; retain case, punctuation, wording and content."""
    value = (value or "").replace("\ufeff", " ").replace("\x00", " ")
    return re.sub(r"\s+", " ", value).strip()


def in_period(value: str) -> bool:
    value = (value or "").strip()[:10]
    return bool(value) and START_DATE <= value <= END_DATE


def validate_columns(reader: csv.DictReader) -> set[str]:
    headers = set(reader.fieldnames or [])
    missing = REQUIRED_COLUMNS - headers
    if missing:
        raise ValueError(f"Missing required CSV columns: {sorted(missing)}")
    return headers


def iter_usable_rows(input_csv: Path):
    """Yield eligible records; each invocation performs a fresh streaming scan."""
    with input_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = validate_columns(reader)
        has_issue = "Issue" in headers
        has_id = "Complaint ID" in headers
        for record in reader:
            date_value = (record.get("Date received") or "").strip()
            if not in_period(date_value):
                continue
            product = (record.get("Product") or "").strip()
            if not product:
                continue
            text = clean_text(record.get("Consumer complaint narrative", ""))
            if not text:
                continue
            yield {
                "complaint_id": (record.get("Complaint ID") or "").strip() if has_id else "",
                "complaint_date": date_value[:10],
                "text": text,
                "product": product,
                "product_original": product,
                "issue": (record.get("Issue") or "").strip() if has_issue else "",
            }


def allocate_test_counts(class_counts: Counter[str], total_rows: int) -> dict[str, int] | None:
    """Allocate ceil(TEST_SIZE*N) test rows proportionally across Product classes.

    Each class receives at least one test and one train record. Largest-remainder
    adjustments preserve the requested overall test size. None means infeasible.
    """
    n_classes = len(class_counts)
    total_test = math.ceil(total_rows * TEST_SIZE)
    total_train = total_rows - total_test
    if not class_counts or min(class_counts.values()) < 2:
        return None
    if total_test < n_classes or total_train < n_classes:
        return None

    raw = {label: count * total_test / total_rows for label, count in class_counts.items()}
    allocated = {
        label: min(count - 1, max(1, math.floor(raw[label])))
        for label, count in class_counts.items()
    }
    difference = total_test - sum(allocated.values())

    if difference > 0:
        order = sorted(
            class_counts,
            key=lambda label: (raw[label] - math.floor(raw[label]), class_counts[label]),
            reverse=True,
        )
        while difference:
            progressed = False
            for label in order:
                if allocated[label] < class_counts[label] - 1:
                    allocated[label] += 1
                    difference -= 1
                    progressed = True
                    if difference == 0:
                        break
            if not progressed:
                return None
    elif difference < 0:
        order = sorted(
            class_counts,
            key=lambda label: (raw[label] - math.floor(raw[label]), class_counts[label]),
        )
        while difference:
            progressed = False
            for label in order:
                if allocated[label] > 1:
                    allocated[label] -= 1
                    difference += 1
                    progressed = True
                    if difference == 0:
                        break
            if not progressed:
                return None
    return allocated


def prepare(input_csv: Path, output_dir: Path) -> dict:
    if not input_csv.is_file():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")
    output_dir.mkdir(parents=True, exist_ok=True)

    # First pass: stream through raw data and collect counts/metadata only.
    total_rows = eligible_rows = invalid_date_rows = 0
    missing_product_rows = 0
    empty_narrative_product_rows = 0
    product_counts: Counter[str] = Counter()
    issue_counts: Counter[str] = Counter()

    with input_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = validate_columns(reader)
        for record in reader:
            total_rows += 1
            date_value = (record.get("Date received") or "").strip()
            if not in_period(date_value):
                invalid_date_rows += 1
                continue
            eligible_rows += 1
            product = (record.get("Product") or "").strip()
            if not product:
                missing_product_rows += 1
                continue
            if not clean_text(record.get("Consumer complaint narrative", "")):
                empty_narrative_product_rows += 1
                continue
            product_counts[product] += 1
            issue = (record.get("Issue") or "").strip() if "Issue" in headers else ""
            if issue:
                issue_counts[issue] += 1

    usable_rows = sum(product_counts.values())
    if usable_rows == 0:
        raise RuntimeError("No usable complaints found after filtering.")

    # One-byte boolean masks hold selected test positions, not the text itself.
    # Input ordering + the fixed random seed make the split reproducible.
    test_counts = allocate_test_counts(product_counts, usable_rows)
    split_feasible = test_counts is not None
    test_masks: dict[str, np.ndarray] = {}
    if split_feasible:
        rng = np.random.default_rng(SEED)
        for label, count in product_counts.items():
            mask = np.zeros(count, dtype=np.bool_)
            selected = rng.choice(count, size=test_counts[label], replace=False)
            mask[selected] = True
            test_masks[label] = mask

    # Second pass: stream directly to gzip; never load all narratives into Pandas.
    row_positions: Counter[str] = Counter()
    split_counts: Counter[str] = Counter()
    output_path = output_dir / "cfpb_product_modelling_dataset.csv.gz"
    try:
        with gzip.open(output_path, "wt", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=OUTPUT_FIELDS)
            writer.writeheader()
            for record in iter_usable_rows(input_csv):
                label = record["product"]
                position = row_positions[label]
                row_positions[label] += 1
                if split_feasible:
                    split = "test" if test_masks[label][position] else "train"
                else:
                    split = "unsplit"
                record["split"] = split
                writer.writerow(record)
                split_counts[split] += 1

        if sum(split_counts.values()) != usable_rows:
            raise RuntimeError(
                f"Two-pass consistency check failed: counted {usable_rows}, "
                f"wrote {sum(split_counts.values())}"
            )

        product_path = output_dir / "product_class_distribution.csv"
        with product_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["product", "count", "share"])
            writer.writeheader()
            for label, count in product_counts.most_common():
                writer.writerow({"product": label, "count": count, "share": count / usable_rows})

        issue_path = output_dir / "issue_class_distribution_narrative_subset.csv"
        with issue_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["issue", "count", "share"])
            writer.writeheader()
            issue_total = sum(issue_counts.values())
            for label, count in issue_counts.most_common():
                writer.writerow({"issue": label, "count": count, "share": count / issue_total})

        metadata = {
            "source_file": str(input_csv),
            "snapshot": "2026-08-11",
            "eligible_date_range": {
                "start_inclusive": START_DATE,
                "end_inclusive": END_DATE,
            },
            "target": "product",
            "original_product_labels_preserved": True,
            "issue_retained_as_metadata_not_target": True,
            "text_cleaning": (
                "Replace BOM/NUL artefacts, collapse whitespace and trim; "
                "preserve case, punctuation and wording."
            ),
            "random_seed": SEED,
            "test_size": TEST_SIZE,
            "split_method": (
                "two-pass per-class random row selection with proportional "
                "largest-remainder allocation"
            ),
            "raw_total_rows_scanned": total_rows,
            "eligible_date_rows": eligible_rows,
            "usable_rows": usable_rows,
            "product_classes": len(product_counts),
            "class_distribution": dict(product_counts.most_common()),
            "class_min": min(product_counts.values()),
            "class_max": max(product_counts.values()),
            "class_max_to_min_ratio": max(product_counts.values()) / min(product_counts.values()),
            "training_rows": split_counts.get("train", 0),
            "testing_rows": split_counts.get("test", 0),
            "stratification_feasible": split_feasible,
            "split_note": (
                "" if split_feasible else
                "At least one class has fewer than two records or a split partition "
                "cannot represent every class; rows marked unsplit."
            ),
            "exclusions": {
                "outside_or_invalid_date": invalid_date_rows,
                "missing_product_within_date_range": missing_product_rows,
                "empty_narrative_with_valid_product": empty_narrative_product_rows,
            },
            "outputs": [
                output_path.name,
                product_path.name,
                issue_path.name,
                "preparation_metadata.json",
            ],
        }
        (output_dir / "preparation_metadata.json").write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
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
