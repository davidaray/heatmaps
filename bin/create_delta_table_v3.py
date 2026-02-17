#!/usr/bin/env python3
import argparse
import pandas as pd

def main():
    parser = argparse.ArgumentParser(
        description="Merge TE deltas with taxonomic mapping and reformat."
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

    # Identify all TE columns (anything ending with "_Proportion")
    te_cols = [c for c in diffs.columns if c.endswith("_Proportion")]

    # Rename TE columns: strip "_Proportion", add (Δ Proportional Accum.)
    rename_map = {
        c: f"{c.replace('_Proportion','')} (Δ Proportional Accum.)" for c in te_cols
    }
    merged.rename(columns=rename_map, inplace=True)

    # Define output columns
    out_cols = ["Taxonomic_Family", "Binomial_Species_Name"] + list(rename_map.values())

    # Sort by Taxonomic Family, then Binomial Species Name
    merged_sorted = merged[out_cols].sort_values(
        by=["Taxonomic_Family", "Binomial_Species_Name"]
    )

    # Write to output file
    merged_sorted.to_csv(args.output, sep="\t", index=False)

if __name__ == "__main__":
    main()

