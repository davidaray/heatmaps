import argparse
import pandas as pd

def add_te_proportions(input_file, output_file):
    # Load the input TSV file
    df = pd.read_csv(input_file, sep="\t")

    # Identify TE columns (all except the first column 'Assembly')
    te_columns = df.columns[1:]

    # Calculate the total TE accumulation per row
    df["TE_Total"] = df[te_columns].sum(axis=1)

    # For each TE column, add a new column for its proportion
    for col in te_columns:
        proportion_col = f"{col} Proportion"
        df[proportion_col] = (df[col] / df["TE_Total"]).round(3)

    # Drop the TE_Total column (optional)
    df.drop(columns=["TE_Total"], inplace=True)

    # Save to output
    df.to_csv(output_file, sep="\t", index=False)
    print(f"Saved output to: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Add TE proportions to input TSV.")
    parser.add_argument("-i", "--input", required=True, help="Input TSV file with TE data")
    parser.add_argument("-o", "--output", required=True, help="Output TSV file with proportions added")
    args = parser.parse_args()

    add_te_proportions(args.input, args.output)

if __name__ == "__main__":
    main()

