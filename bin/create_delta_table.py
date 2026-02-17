#!/usr/bin/env python3

import argparse
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description="Merge TE deltas with taxonomic mapping."
    )
    parser.add_argument("--diffs", required=True, help="Input table with TE deltas")
    parser.add_argument("--mapping", required=True, help="Mapping table linking assemblies to species/families")
    parser.add_argument("--output", required=True, help="Output TSV file")
    args = parser.parse_args()

    # Read input files
    diffs = pd.read_csv(args.diffs, sep="\t")
    mapping = pd.read_csv(args.mapping, sep="\t")

    # Merge diffs with mapping (Assembly ↔ Species_ID)
    merged = mapping.merge(diffs, left_on="Species_ID", right_on="Assembly", how="inner")

    # Select required columns
    te_cols = ["LINE", "SINE", "LTR", "DNA", "RC", "Unknown"]
    out_cols = ["Taxonomic_Family", "Binomial_Species_Name"] + [
        f"{col} (Δ Proportional Accum.)" for col in te_cols
    ]

    merged.rename(columns={c: f"{c} (Δ Proportional Accum.)" for c in te_cols}, inplace=True)

    # Write to output
    merged[out_cols].to_csv(args.output, sep="\t", index=False)


if __name__ == "__main__":
    main()

