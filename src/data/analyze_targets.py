#!/usr/bin/env python3
"""Stream CFPB snapshot and produce Product/Issue target audit and figures."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

START, END = "2022-01-01", "2026-08-11"


def clean_text(value: str) -> str:
    value = (value or "").replace("\ufeff", " ").replace("\x00", " ")
    return re.sub(r"\s+", " ", value).strip()


def pct(count: int, total: int) -> float:
    return 100.0 * count / total if total else 0.0


def plot_counts(counts: Counter, title: str, output: Path, top_n: int | None = None) -> None:
    items = counts.most_common(top_n) if top_n else counts.most_common()
    items = list(reversed(items))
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
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    product_counts: Counter[str] = Counter()
    issue_counts: Counter[str] = Counter()
    total_rows = eligible_rows = narrative_rows = invalid_date_rows = 0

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
            if not clean_text(row.get("Consumer complaint narrative", "")):
                continue
            narrative_rows += 1
            product = (row.get("Product") or "").strip()
            issue = (row.get("Issue") or "").strip()
            if product:
                product_counts[product] += 1
            if issue:
                issue_counts[issue] += 1

    if narrative_rows == 0:
        raise RuntimeError("No eligible narrative-bearing records found")

    product_total = sum(product_counts.values())
    issue_total = sum(issue_counts.values())
    top_product = product_counts.most_common(2)
    top_issue = issue_counts.most_common(3)
    issue_values = sorted(issue_counts.values())
    issue_stats = {
        "narrative_records_with_issue": issue_total,
        "issue_classes": len(issue_counts),
        "largest_class_count": top_issue[0][1] if top_issue else 0,
        "largest_class_share_pct": pct(top_issue[0][1], issue_total) if top_issue else 0.0,
        "top_three_count": sum(count for _, count in top_issue),
        "top_three_share_pct": pct(sum(count for _, count in top_issue), issue_total),
        "classes_with_at_least_100_narratives": sum(count >= 100 for count in issue_values),
        "classes_with_at_least_1000_narratives": sum(count >= 1000 for count in issue_values),
        "classes_with_fewer_than_100_narratives": sum(count < 100 for count in issue_values),
        "min_class_count": min(issue_values) if issue_values else 0,
        "median_class_count": issue_values[len(issue_values) // 2] if issue_values else 0,
        "max_to_min_ratio": max(issue_values) / min(issue_values) if issue_values else None,
    }
    summary = {
        "total_snapshot_rows": total_rows,
        "eligible_rows": eligible_rows,
        "eligible_narrative_rows": narrative_rows,
        "product_classes": len(product_counts),
        "product_distribution": dict(product_counts.most_common()),
        "product_top_two": [
            {"label": label, "count": count, "share_pct": pct(count, product_total)}
            for label, count in top_product
        ],
        "product_top_two_combined_count": sum(count for _, count in top_product),
        "product_top_two_combined_share_pct": pct(
            sum(count for _, count in top_product), product_total
        ),
        "issue_classes": len(issue_counts),
        "issue_statistics": issue_stats,
        "issue_distribution": dict(issue_counts.most_common()),
        "date_or_date_parse_exclusions": invalid_date_rows,
        "note": (
            "No labels merged. Denominators are eligible narrative-bearing rows "
            "with a non-empty corresponding target."
        ),
    }
    (args.output_dir / "target_analysis.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    plot_counts(
        product_counts,
        "Product class distribution (eligible complaints with narratives)",
        args.output_dir / "product_class_distribution.png",
    )
    plot_counts(
        Counter(dict(top_product)),
        "Dominant credit-reporting Product labels (kept separate)",
        args.output_dir / "dominant_credit_reporting_comparison.png",
    )
    plot_counts(
        issue_counts,
        "Issue class distribution (eligible complaints with narratives)",
        args.output_dir / "issue_class_distribution.png",
    )
    plot_counts(
        issue_counts,
        "Issue class distribution — top 15 classes",
        args.output_dir / "issue_top15_distribution.png",
        top_n=15,
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
