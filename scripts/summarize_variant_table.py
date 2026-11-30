#!/usr/bin/env python3
"""Summarize a TSV exported with the bcftools query format in README.md."""
from __future__ import annotations
import argparse
import csv
import statistics
from pathlib import Path

FIELDS = [
    "CHROM", "POS", "REF", "ALT", "QUAL", "FILTER",
    "INFO_DP", "MQ", "GT", "AD", "SAMPLE_DP",
]

def number(value):
    if value in ("", ".", None):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_tsv", type=Path)
    parser.add_argument("--output", type=Path, default=Path("results/tables/snp_summary"))
    args = parser.parse_args()

    rows = []
    with args.input_tsv.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle, delimiter="\t")
        for raw in reader:
            if not raw:
                continue
            if len(raw) != len(FIELDS):
                raise SystemExit(
                    f"Expected {len(FIELDS)} columns ({', '.join(FIELDS)}), "
                    f"found {len(raw)} in row: {raw[:4]}"
                )
            row = dict(zip(FIELDS, raw))
            ad = row["AD"].split(",") if row["AD"] not in ("", ".") else []
            ref_depth = number(ad[0]) if len(ad) > 0 else None
            alt_depth = number(ad[1]) if len(ad) > 1 else None
            total_ad = (ref_depth or 0) + (alt_depth or 0)
            alt_fraction = alt_depth / total_ad if total_ad > 0 and alt_depth is not None else None
            row["REF_DEPTH"] = "" if ref_depth is None else int(ref_depth)
            row["ALT_DEPTH"] = "" if alt_depth is None else int(alt_depth)
            row["ALT_FRACTION"] = "" if alt_fraction is None else f"{alt_fraction:.6f}"
            rows.append(row)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    detail_path = args.output.with_name(args.output.name + "_detail.tsv")
    summary_path = args.output.with_name(args.output.name + "_summary.txt")

    out_fields = FIELDS + ["REF_DEPTH", "ALT_DEPTH", "ALT_FRACTION"]
    with detail_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=out_fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    def vals(key):
        return [number(r.get(key)) for r in rows if number(r.get(key)) is not None]

    with summary_path.open("w", encoding="utf-8") as handle:
        handle.write(f"Records: {len(rows)}\n")
        handle.write(f"PASS records: {sum(r['FILTER'] == 'PASS' for r in rows)}\n")
        for label, key in [
            ("QUAL", "QUAL"), ("INFO_DP", "INFO_DP"), ("MQ", "MQ"),
            ("REF_DEPTH", "REF_DEPTH"), ("ALT_DEPTH", "ALT_DEPTH"),
            ("ALT_FRACTION", "ALT_FRACTION"),
        ]:
            values = vals(key)
            handle.write(f"\n{label}\n")
            if values:
                handle.write(f"  count={len(values)}\n")
                handle.write(f"  mean={statistics.mean(values):.4f}\n")
                handle.write(f"  median={statistics.median(values):.4f}\n")
                handle.write(f"  min={min(values):.4f}\n")
                handle.write(f"  max={max(values):.4f}\n")
            else:
                handle.write("  no numeric values\n")

    print(f"Wrote {detail_path}")
    print(f"Wrote {summary_path}")

if __name__ == "__main__":
    main()
