#!/usr/bin/env python3
"""Stream the approved CFPB snapshot to produce compact Product/Issue target audit.

Outputs distributions among eligible narrative-bearing records and four requested
figures. No label merge is applied. Requires matplotlib.
"""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

START, END = "2022-01-01", "2026-08-11"

def clean_text(s: str) -> str:
    return re.sub(r"\\s+", " ", (s or "").replace("\\ufeff", " ").replace("\\x00", " ")).strip()

def pct(n, d): return (100*n/d) if d else 0.0

def plot_counts(counts, title, xlabel, out, top_n=None):
    items = counts.most_common(top_n) if top_n else counts.most_common()
    items = list(reversed(items))
    fig_h = max(5, min(13, 0.38*len(items)+1.8))
    fig, ax = plt.subplots(figsize=(12, fig_h))
    labels = [k for k,v in items]
    values = [v for k,v in items]
    ax.barh(labels, values)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", alpha=.25)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(out, dpi=180, bbox_inches="tight")
    plt.close(fig)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--output-dir", type=Path, default=Path("reports/figures"))
    a=p.parse_args(); a.output_dir.mkdir(parents=True, exist_ok=True)
    prod, issue = Counter(), Counter()
    total=eligible=narratives=0
    invalid_date=0
    with a.input.open("r",encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        needed={"Product","Issue","Date received","Consumer complaint narrative"}
        missing=needed-set(r.fieldnames or [])
        if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
        for row in r:
            total+=1
            dt=(row.get("Date received") or "").strip()[:10]
            if not dt or not (START <= dt <= END):
                invalid_date+=1; continue
            eligible+=1
            if not clean_text(row.get("Consumer complaint narrative") or ""):
                continue
            narratives+=1
            pl=(row.get("Product") or "").strip()
            il=(row.get("Issue") or "").strip()
            if pl: prod[pl]+=1
            if il: issue[il]+=1
    if not narratives: raise RuntimeError("No eligible narrative records found")
    product_total=sum(prod.values()); issue_total=sum(issue.values())
    top_prod=prod.most_common(2)
    top_issue=issue.most_common(3)
    issue_stats={
        "narrative_records_with_issue": issue_total,
        "issue_classes": len(issue),
        "largest_class_count": top_issue[0][1] if top_issue else 0,
        "largest_class_share_pct": pct(top_issue[0][1],issue_total) if top_issue else 0,
        "top_three_count": sum(v for k,v in top_issue),
        "top_three_share_pct": pct(sum(v for k,v in top_issue),issue_total),
        "classes_with_at_least_100_narratives": sum(v>=100 for v in issue.values()),
        "classes_with_at_least_1000_narratives": sum(v>=1000 for v in issue.values()),
        "classes_with_fewer_than_100_narratives": sum(v<100 for v in issue.values()),
        "min_class_count": min(issue.values()) if issue else 0,
        "median_class_count": sorted(issue.values())[len(issue)//2] if issue else 0,
        "max_to_min_ratio": max(issue.values())/min(issue.values()) if issue else None,
    }
    summary={
        "total_snapshot_rows": total,"eligible_rows": eligible,"eligible_narrative_rows": narratives,
        "product_classes":len(prod),"product_distribution":dict(prod.most_common()),
        "product_top_two": [{"label":k,"count":v,"share_pct":pct(v,product_total)} for k,v in top_prod],
        "product_top_two_combined_count":sum(v for k,v in top_prod),
        "product_top_two_combined_share_pct":pct(sum(v for k,v in top_prod),product_total),
        "issue_classes":len(issue),"issue_statistics":issue_stats,
        "issue_distribution":dict(issue.most_common()),
        "date_or_date_parse_exclusions":invalid_date,
        "note":"No labels merged. Distribution denominator is narrative-bearing eligible records with non-empty corresponding label."
    }
    (a.output_dir/"target_analysis.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    plot_counts(prod,"Product class distribution (eligible complaints with narratives)","Complaints",a.output_dir/"product_class_distribution.png")
    plot_counts(Counter(dict(top_prod)),"Dominant credit-reporting Product labels (kept separate)","Complaints",a.output_dir/"dominant_credit_reporting_comparison.png")
    plot_counts(issue,"Issue class distribution (eligible complaints with narratives)","Complaints",a.output_dir/"issue_class_distribution.png")
    plot_counts(issue,"Issue class distribution — top 15 classes","Complaints",a.output_dir/"issue_top15_distribution.png",top_n=15)
    print(json.dumps(summary,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
