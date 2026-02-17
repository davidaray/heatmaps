#!/usr/bin/env python3

import argparse
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description="Summarize TE categories as proportions of total repetitive bp."
    )
    parser.add_argument("-i", "--input", required=True, help="Input TSV file")
    parser.add_argument("-o", "--output", required=True, help="Output TSV file")
    args = parser.parse_args()

    # Read input
    df = pd.read_csv(args.input, sep="\t")

    # Filter out summary rows (those starting with 'all-')
    # df = df[~df["SuperFamily"].str.startswith("all-")]
    df = df[~df["SuperFamily"].fillna("").astype(str).str.startswith("all-")]
    # Compute total repetitive bp (top section only)
    total_bp = df["Total_bp"].sum()

    # Define categories and the rules for computing them
    categories = [
        # LINE
        ("Total LINE", ("Order", "LINE")),
        ("LINE I", ("SuperFamily", "I")),
        ("LINE L1", ("SuperFamily", "L1")),
        ("LINE Penelope", ("SuperFamily", "Penelope")),
        ("LINE Other-LINE", ("SuperFamily", "Other-LINE")),
        # SINE
        ("Total SINE", ("Order", "SINE")),
        ("SINE Meg", ("SuperFamily", "Meg")),
        ("SINE Rhin", ("SuperFamily", "Rhin")),
        ("SINE Ves", ("SuperFamily", "Ves")),
        ("SINE Other-SINE", ("SuperFamily", "Other-SINE")),
        # LTR
        ("Total LTR", ("Order", "LTR")),
        ("LTR Copia", ("SuperFamily", "Copia")),
        ("LTR ERV", ("SuperFamily", "ERV")),
        ("LTR Gypsy", ("SuperFamily", "Gypsy")),
        ("LTR Unknown", ("SuperFamily", "Unknown")),
        ("LTR Other-LTR", ("SuperFamily", "Other-LTR")),
        # DNA
        ("Total DNA", ("Order", "DNA")),
        ("DNA DNA", ("SuperFamily", "DNA")),
        ("DNA hAT", ("SuperFamily", "hAT")),
        ("DNA piggyBac", ("SuperFamily", "piggyBac")),
        ("DNA TcMariner", ("SuperFamily", "TcMariner")),
        ("DNA Other-DNA", ("SuperFamily", "Other-DNA")),
        # RC
        ("Total RC", ("Order", "RC")),
        ("RC Helitron", ("SuperFamily", "Helitron")),
        ("RC RC", ("SuperFamily", "RC")),
        # Unknown
        ("Total Unknown", ("SuperFamily", "Unknown")),
    ]

    results = {}

    for label, (col, value) in categories:
        subset = df[df[col] == value]
        if not subset.empty:
            bp_sum = subset["Total_bp"].sum()
            results[label] = bp_sum / total_bp
        else:
            results[label] = 0.0  # if not found, assign zero

    # Write output as a single-row table
    out_df = pd.DataFrame([results])
    out_df.to_csv(args.output, sep="\t", index=False)


if __name__ == "__main__":
    main()

