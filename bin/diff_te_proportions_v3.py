import argparse
import pandas as pd

def compute_proportion_differences(input1, input2, output):
    # Load input files
    df1 = pd.read_csv(input1, sep="\t")
    df2 = pd.read_csv(input2, sep="\t")

    # Set index to Assembly
    df1.set_index("Assembly", inplace=True)
    df2.set_index("Assembly", inplace=True)

    # Keep only common assemblies
    common_assemblies = df1.index.intersection(df2.index)
    if common_assemblies.empty:
        raise ValueError("No matching Assembly values found in the two input files.")
    df1 = df1.loc[common_assemblies]
    df2 = df2.loc[common_assemblies]

    # Identify proportion columns
    proportion_cols = [col for col in df1.columns if "Proportion" in col]
    if not proportion_cols:
        raise ValueError("No 'Proportion' columns found in input1.")

    # Ensure both files have the same proportion columns
    missing_cols = [col for col in proportion_cols if col not in df2.columns]
    if missing_cols:
        raise ValueError(f"Missing columns in input2: {missing_cols}")

    # Compute difference
    df1_props = df1[proportion_cols].fillna(0)
    df2_props = df2[proportion_cols].fillna(0)
    df_diff = df1_props - df2_props

    # Clean column names
    df_diff.columns = [col.replace(" Proportion", "") for col in df_diff.columns]

    # Save output
    df_diff.reset_index(inplace=True)
    df_diff.to_csv(output, sep="\t", index=False)
    print(f"Saved output to: {output}")

def main():
    parser = argparse.ArgumentParser(description="Compute differences in TE proportions between two input files.")
    parser.add_argument("-i1", "--input1", required=True, help="First input TSV file")
    parser.add_argument("-i2", "--input2", required=True, help="Second input TSV file")
    parser.add_argument("-o", "--output", required=True, help="Output file with differences")
    args = parser.parse_args()

    compute_proportion_differences(args.input1, args.input2, args.output)

if __name__ == "__main__":
    main()

