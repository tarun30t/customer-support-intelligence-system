#!/usr/bin/env python3
"""Prepare CFPB complaint narratives for Product classification."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

SEED = 42
TEST_SIZE = 0.20
START_DATE = "2022-01-01"
END_DATE = "2026-08-11"
REQUIRED_COLUMNS = {"Product", "Date received", "Consumer complaint narrative"}


def clean_text(value: str) -> str:
    """Conservative cleanup; keep case, punctuation and wording."""
    value = (value or "").replace("\ufeff", " ").replace("\x00", " ")
    return re.sub(r"\s+", " ", value).strip()


def in_period(value: str) -> bool:
    value = (value or "").strip()[:10]
    return bool(value) and START_DATE <= value <= END_DATE


def prepare(input_csv: Path, output_dir: Path) -> dict:
    if not input_csv.is_file():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")
    output_dir.mkdir(parents=True, exist_ok=True)
    temporary_csv = output_dir / ".usable_records_tmp.csv"
    temporary_csv.unlink(missing_ok=True)

    total_rows = eligible_rows = invalid_date_rows = 0
    missing_product_rows = 0
    usable_rows = 0
    fields = [
        "complaint_id", "complaint_date", "text",
        "product", "product_original", "issue",
    ]

    try:
        # Stream the large raw file; only write records eligible for modelling.
        with input_csv.open("r", encoding="utf-8-sig", newline="") as source, temporary_csv.open(
            "w", encoding="utf-8", newline=""
        ) as output:
            reader = csv.DictReader(source)
            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"Missing required CSV columns: {sorted(missing)}")
            has_issue = "Issue" in (reader.fieldnames or [])
            has_id = "Complaint ID" in (reader.fieldnames or [])
            writer = csv.DictWriter(output, fieldnames=fields)
            writer.writeheader()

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

                text = clean_text(record.get("Consumer complaint narrative", ""))
                if not text:
                    continue

                writer.writerow({
                    "complaint_id": (record.get("Complaint ID") or "").strip() if has_id else "",
                    "complaint_date": date_value[:10],
                    "text": text,
                    "product": product,
                    "product_original": product,
                    "issue": (record.get("Issue") or "").strip() if has_issue else "",
                })
                usable_rows += 1

        if usable_rows == 0:
            raise RuntimeError("No usable complaints found after filtering.")

        # Only the filtered subset is loaded for stratified splitting; the full raw
        # CSV is never loaded into Pandas.
        frame = pd.read_csv(
            temporary_csv,
            dtype={
                "complaint_id": "string",
                "product": "string",
                "product_original": "string",
                "issue": "string",
            },
        )
        labels = frame["product"]
        class_counts = labels.value_counts()
        class_count = int(class_counts.size)
        min_class = int(class_counts.min())
        test_rows = int(round(len(frame) * TEST_SIZE))
        train_rows = len(frame) - test_rows
        stratification_feasible = (
            min_class >= 2 and test_rows >= class_count and train_rows >= class_count
        )
        frame["split"] = ""

        split_note = ""
        if stratification_feasible:
            train_indices, test_indices = train_test_split(
                frame.index,
                test_size=TEST_SIZE,
                random_state=SEED,
                stratify=labels,
            )
            frame.loc[train_indices, "split"] = "train"
            frame.loc[test_indices, "split"] = "test"
        else:
            split_note = (
                f"Stratification infeasible: classes={class_count}, min_class={min_class}, "
                f"requested train/test={train_rows}/{test_rows}."
            )

        dataset_path = output_dir / "cfpb_product_modelling_dataset.csv.gz"
        frame.to_csv(dataset_path, index=False, compression="gzip", encoding="utf-8")

        product_distribution = [
            {"product": str(label), "count": int(count), "share": float(count / len(frame))}
            for label, count in class_counts.items()
        ]
        pd.DataFrame(product_distribution).to_csv(
            output_dir / "product_class_distribution.csv", index=False
        )

        issue_counts = Counter(
            value for value in frame["issue"].fillna("").astype(str) if value.strip()
        )
        issue_distribution_path = None
        if "issue" in frame.columns:
            pd.DataFrame([
                {"issue": label, "count": count, "share": count / max(1, sum(issue_counts.values()))}
                for label, count in issue_counts.most_common()
            ]).to_csv(output_dir / "issue_class_distribution_narrative_subset.csv", index=False)
            issue_distribution_path = "issue_class_distribution_narrative_subset.csv"

        split_counts = frame["split"].value_counts().to_dict()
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
            "raw_total_rows_scanned": total_rows,
            "eligible_date_rows": eligible_rows,
            "usable_rows": len(frame),
            "product_classes": class_count,
            "class_distribution": {str(k): int(v) for k, v in class_counts.items()},
            "class_min": min_class,
            "class_max": int(class_counts.max()),
            "class_max_to_min_ratio": float(class_counts.max() / class_counts.min()),
            "training_rows": int(split_counts.get("train", 0)),
            "testing_rows": int(split_counts.get("test", 0)),
            "stratification_feasible": stratification_feasible,
            "split_note": split_note,
            "exclusions": {
                "outside_or_invalid_date": invalid_date_rows,
                "missing_product_within_date_range": missing_product_rows,
                "empty_narrative_with_valid_product": eligible_rows - missing_product_rows - usable_rows,
            },
            "outputs": [
                dataset_path.name,
                "product_class_distribution.csv",
                issue_distribution_path,
            ],
        }
        (output_dir / "preparation_metadata.json").write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return metadata
    finally:
        temporary_csv.unlink(missing_ok=True)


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
