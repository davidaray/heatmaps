import argparse
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(
        description="Generate a heatmap of Δ proportional TE accumulation by species."
    )
    parser.add_argument("-it", "--input_table", required=True, help="Input table file")
    parser.add_argument("-p", "--png_output", required=True, help="Output .png filename")
    args = parser.parse_args()

    # Read the table
    df = pd.read_csv(args.input_table, sep="\t")

    # Keep relevant columns
    te_classes = [
        "LINE (Δ Proportional Accum.)",
        "LINE/I (Δ Proportional Accum.)",
        "LINE/L1 (Δ Proportional Accum.)",
        "LINE/Other-LINE (Δ Proportional Accum.)",
        "LINE/Penelope (Δ Proportional Accum.)",
        "SINE (Δ Proportional Accum.)",
        "SINE/Meg (Δ Proportional Accum.)",
        "SINE/Other-SINE (Δ Proportional Accum.)",
        "SINE/Rhin (Δ Proportional Accum.)",
        "SINE/Ves (Δ Proportional Accum.)",
        "LTR (Δ Proportional Accum.)",
        "LTR/Copia (Δ Proportional Accum.)",
        "LTR/ErRV (Δ Proportional Accum.)",
        "LTR/Gypsy (Δ Proportional Accum.)",
        "LTR/Other-LTR (Δ Proportional Accum.)",
        "LTR/Unknown (Δ Proportional Accum.)",
        "DNA (Δ Proportional Accum.)",
        "DNA/DNA (Δ Proportional Accum.)",
        "DNA/Other-DNA (Δ Proportional Accum.)",
        "DNA/TcMariner (Δ Proportional Accum.)",
        "DNA/hAT (Δ Proportional Accum.)",
        "DNA/piggyBac (Δ Proportional Accum.)",
        "RC (Δ Proportional Accum.)",
        "RC/Helitron (Δ Proportional Accum.)",
        "RC/RC (Δ Proportional Accum.)",
        "Unknown (Δ Proportional Accum.)"
    ]

    # Set species name as index
    df.set_index("Binomial_Species_Name", inplace=True)

    # Extract only TE class columns
    te_data = df[te_classes]

    # Rename columns for clarity
    te_data.columns = [c.split()[0] for c in te_data.columns]

    # Create heatmap (no annotations)
    plt.figure(figsize=(10, 12))
    sns.heatmap(te_data, cmap="coolwarm", center=0, cbar=True, annot=False, yticklabels=True, xticklabels=True)

    # Labels and title
    plt.title("Δ Proportional TE Accumulation by Species")
    plt.yticks(fontsize=8)
    plt.xticks(fontsize=8)
    plt.ylabel("Species")
    plt.xlabel("TE Class")

    # Save heatmap
    plt.tight_layout()
    plt.savefig(args.png_output, dpi=300)


if __name__ == "__main__":
    main()

