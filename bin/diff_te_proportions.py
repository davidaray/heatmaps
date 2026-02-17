import argparse
import pandas as pd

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

    # Rename columns to remove " Proportion"
    df_diff.columns = [col.replace(" Proportion", "") for col in df_diff.columns]

    # Reset index and save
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

