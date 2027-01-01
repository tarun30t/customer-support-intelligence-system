#!/usr/bin/env python3
"""Stream CFPB data to audit Product/Issue targets by year and sample narratives."""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

START, END = "2022-01-01", "2026-08-11"
SEED = 42
EYE_SAMPLE_SIZE = 20

# CFPB's August 2023 taxonomy revision moved Credit repair services out of
# the older Product category. Preserve the source label separately.
PRODUCT_MAPPING = {
    "Credit reporting, credit repair services, or other personal consumer reports":
        "Credit reporting or other personal consumer reports",
}


def canonical_product(label: str) -> str:
    return PRODUCT_MAPPING.get(label, label)


def plot_counts(counts: Counter, title: str, output: Path) -> None:
    items = list(reversed(counts.most_common()))
    fig_height = max(5, min(13, 0.38 * len(items) + 1.8))
    fig, ax = plt.subplots(figsize=(12, fig_height))
    ax.barh([label for label, _ in items], [count for _, count in items])
    ax.set_title(title)
    ax.set_xlabel("Complaints")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(output, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("reports/figures"))
    parser.add_argument(
        "--sample-output", type=Path,
        default=Path("data/processed/narrative_eye_sample.csv"),
    )
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.sample_output.parent.mkdir(parents=True, exist_ok=True)

    original_counts: Counter[str] = Counter()
    product_counts: Counter[str] = Counter()
    issue_counts: Counter[str] = Counter()
    yearly_original: dict[str, Counter[str]] = defaultdict(Counter)
    yearly_product: dict[str, Counter[str]] = defaultdict(Counter)
    total_rows = eligible_rows = narrative_rows = invalid_date_rows = 0
    rng = random.Random(SEED)
    sample: list[dict[str, str]] = []

    with args.input.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"Product", "Issue", "Date received", "Consumer complaint narrative"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        for row in reader:
            total_rows += 1
            date_value = (row.get("Date received") or "").strip()[:10]
            if not date_value or not (START <= date_value <= END):
                invalid_date_rows += 1
                continue
            eligible_rows += 1
            raw_text = row.get("Consumer complaint narrative") or ""
            if not raw_text.strip():
                continue

            original = (row.get("Product") or "").strip()
            issue = (row.get("Issue") or "").strip()
            if not original:
                continue

            year = date_value[:4]
            mapped = canonical_product(original)
            narrative_rows += 1
            original_counts[original] += 1
            product_counts[mapped] += 1
            yearly_original[year][original] += 1
            yearly_product[year][mapped] += 1
            if issue:
                issue_counts[issue] += 1

            item = {
                "complaint_date": date_value,
                "product_original": original,
                "product": mapped,
                "issue": issue,
                "narrative": raw_text.strip(),
            }
            if len(sample) < EYE_SAMPLE_SIZE:
                sample.append(item)
            else:
                index = rng.randrange(narrative_rows)
                if index < EYE_SAMPLE_SIZE:
                    sample[index] = item

    if not narrative_rows:
        raise RuntimeError("No eligible narrative-bearing records found")

    sample_fields = ["complaint_date", "product_original", "product", "issue", "narrative"]
    with args.sample_output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=sample_fields)
        writer.writeheader()
        writer.writerows(sample)

    yearly_rows = []
    for year in sorted(yearly_product):
        year_total = sum(yearly_product[year].values())
        for label, count in yearly_product[year].most_common():
            yearly_rows.append({
                "year": year,
                "product": label,
                "count": count,
                "share_within_year": count / year_total,
            })
    yearly_path = args.output_dir / "product_distribution_by_year.csv"
    with yearly_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["year", "product", "count", "share_within_year"]
        )
        writer.writeheader()
        writer.writerows(yearly_rows)

    original_yearly_rows = []
    for year in sorted(yearly_original):
        year_total = sum(yearly_original[year].values())
        for label, count in yearly_original[year].most_common():
            original_yearly_rows.append({
                "year": year,
                "product_original": label,
                "count": count,
                "share_within_year": count / year_total,
            })
    original_yearly_path = args.output_dir / "product_original_distribution_by_year.csv"
    with original_yearly_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["year", "product_original", "count", "share_within_year"]
        )
        writer.writeheader()
        writer.writerows(original_yearly_rows)

    summary = {
        "date_range": {"start_inclusive": START, "end_inclusive": END},
        "total_snapshot_rows": total_rows,
        "eligible_date_rows": eligible_rows,
        "eligible_narrative_rows_with_product": narrative_rows,
        "invalid_or_out_of_range_date_rows": invalid_date_rows,
        "original_product_classes": len(original_counts),
        "harmonized_product_classes": len(product_counts),
        "original_product_distribution": dict(original_counts.most_common()),
        "harmonized_product_distribution": dict(product_counts.most_common()),
        "product_mapping": PRODUCT_MAPPING,
        "issue_classes": len(issue_counts),
        "issue_distribution": dict(issue_counts.most_common()),
        "yearwise_product_distribution_file": yearly_path.name,
        "yearwise_original_product_distribution_file": original_yearly_path.name,
        "narrative_eye_sample_size": len(sample),
        "narrative_eye_sample_path": str(args.sample_output),
        "text_preprocessing": "None beyond strip() for empty check and sample export.",
    }
    (args.output_dir / "target_analysis.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    plot_counts(
        product_counts,
        "Harmonized Product distribution (narrative-bearing complaints)",
        args.output_dir / "product_class_distribution.png",
    )
    plot_counts(
        issue_counts,
        "Issue distribution (narrative-bearing complaints)",
        args.output_dir / "issue_class_distribution.png",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
