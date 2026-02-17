import argparse
import pandas as pd
from scipy.stats import ttest_rel

def compute_proportion_differences(input1, input2, output):
    # Load both input files
    df1 = pd.read_csv(input1, sep="\t")
    df2 = pd.read_csv(input2, sep="\t")

    # Set 'Assembly' as index to align rows by assembly
    df1.set_index("Assembly", inplace=True)
    df2.set_index("Assembly", inplace=True)

    # Identify columns with 'Proportion' in the name
    proportion_cols = [col for col in df1.columns if "Proportion" in col]

    # Subset to just those columns
    df1_props = df1[proportion_cols]
    df2_props = df2[proportion_cols]

    # Compute difference
    df_diff = df1_props - df2_props
    df_diff.columns = [col.replace(" Proportion", "") for col in df_diff.columns]
    df_diff.reset_index(inplace=True)

    # Statistical testing
    pvals = {}
    for col in proportion_cols:
        try:
            stat, pval = ttest_rel(df1[col], df2[col])
            pvals[col.replace(" Proportion", "")] = pval
        except Exception:
            pvals[col.replace(" Proportion", "")] = "NA"

    # Save difference table
    df_diff.to_csv(output, sep="\t", index=False)

    # Save p-values
    pval_output = output.replace(".tsv", "_pvalues.tsv")
    with open(pval_output, "w") as f:
        f.write("TE\tP-value\n")
        for te, p in pvals.items():
            f.write(f"{te}\t{p}\n")

    print(f"Saved output to: {output}")
    print(f"Saved p-values to: {pval_output}")

def main():
    parser = argparse.ArgumentParser(description="Compute differences in TE proportions and statistical significance.")
    parser.add_argument("-i1", "--input1", required=True, help="First input TSV file")
    parser.add_argument("-i2", "--input2", required=True, help="Second input TSV file")
    parser.add_argument("-o", "--output", required=True, help="Output file for differences")
    args = parser.parse_args()

    compute_proportion_differences(args.input1, args.input2, args.output)

if __name__ == "__main__":
    main()

