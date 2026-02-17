#!/usr/bin/env python3

import argparse
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description="Merge TE deltas with taxonomic mapping and sort output."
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

    # Select relevant TE columns
    # te_cols = ["LINE", "SINE", "LTR", "DNA", "RC", "Unknown"]
    te_cols = ["LINE", "LINE-I", "LINE-L1", "LINE", "Other-LINE", "SINE", "SINE-Meg", "SINE-Rhin", "SINE-Ves", "Other-SINE", "LTR", "LTR-Copia", "LTR-ERV", "LTR-Gypsy", "LTR-Unknown", "Other-LTR", "DNA", "DNA-DNA", "DNA-hAT", "DNA-piggyBac", "DNA-TcMariner", "Other-DNA", "RC", "RC-Helitron", "RC-RC", "Unknown"]

    rename_map = {c: f"{c} (Δ Proportional Accum.)" for c in te_cols}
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

