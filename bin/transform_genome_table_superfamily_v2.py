import argparse
import csv

def main():
    parser = argparse.ArgumentParser(description="Convert TE table into detailed percentage format by Order/SuperFamily.")
    parser.add_argument("-i", "--input", required=True, help="Input TSV file with TE data.")
    parser.add_argument("-o", "--output", required=True, help="Output TSV file with percentage values.")

    args = parser.parse_args()

    # Will store { "Order/SuperFamily": percentage }
    data = {}

    with open(args.input, newline='') as infile:
        reader = csv.DictReader(infile, delimiter="\t")
        for row in reader:
            order = row["Order"]
            superfamily = row["SuperFamily"]
            try:
                genome_prop = float(row["Genome_proportion"])
            except ValueError:
                continue  # skip empty/malformed rows

            # Skip "all-" summary lines
            if superfamily.startswith("all-"):
                continue

            header = f"{order}/{superfamily}"

            # Merge DNA DNA? into DNA DNA
            if order == "DNA" and superfamily == "DNA?":
                data["DNA/DNA"] = data.get("DNA/DNA", 0) + genome_prop * 100
                continue

            # Merge SINE Other-LINE into SINE Other-SINE
            if order == "SINE" and superfamily == "Other-LINE":
                data["SINE/Other-SINE"] = data.get("SINE/Other-SINE", 0) + genome_prop * 100
                continue

            # Otherwise, just add as-is
            data[header] = data.get(header, 0) + genome_prop * 100

    # Define output header order
    output_headers = [
        "DNA/DNA", "DNA/Other-DNA", "DNA/TcMariner", "DNA/hAT", "DNA/piggyBac",
        "LINE/I", "LINE/L1", "LINE/Other-LINE", "LINE/Penelope",
        "LTR/Copia", "LTR/ERV", "LTR/Gypsy", "LTR/Other-LTR", "LTR/Unknown",
        "RC/Helitron", "RC/RC",
        "SINE/Meg", "SINE/Other-SINE", "SINE/Rhin", "SINE/Ves",
        "Unknown/Unknown"
    ]

    with open(args.output, "w", newline="") as outfile:
        writer = csv.writer(outfile, delimiter="\t")
        writer.writerow(output_headers)
        writer.writerow([f"{data.get(col, 0):.7f}" for col in output_headers])

if __name__ == "__main__":
    main()

