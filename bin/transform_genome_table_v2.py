import argparse
import csv

def main():
    parser = argparse.ArgumentParser(description="Convert summary TE table into single-line percentage format.")
    parser.add_argument("-i", "--input", required=True, help="Input TSV file with TE class summary at the bottom.")
    parser.add_argument("-o", "--output", required=True, help="Output TSV file with percentage values.")

    args = parser.parse_args()

    # Mapping from original Order to desired column headers
    order_map = {
        "LINE": "LINE",
        "SINE": "SINE",
        "LTR": "LTR",
        "DNA": "DNA",
        "RC": "RC",
        "Unknown": "Unknown",
        "Satellite": "Satellite",
        "Simple_repeat": "Simple Repeat",
    }

    # Initialize dictionary to hold the values
    percentages = {v: 0.0 for v in order_map.values()}

    with open(args.input, newline='') as infile:
        reader = csv.DictReader(infile, delimiter="\t")
        for row in reader:
            order = row["Order"]
            superfamily = row["SuperFamily"]
            genome_prop = row["Genome_proportion"]

            # Use only the "all-" rows in SuperFamily
            if superfamily.startswith("all-") and order in order_map:
                try:
                    percent = float(genome_prop) * 100
                    header = order_map[order]
                    percentages[header] = round(percent, 2)
                except ValueError:
                    continue  # skip malformed entries

    # Define output header in desired order
    output_headers = [
        "LINE", "SINE", "LTR", "DNA", "RC", "Unknown", "Satellite", "Simple Repeat"
    ]

    with open(args.output, "w", newline="") as outfile:
        writer = csv.writer(outfile, delimiter="\t")
        writer.writerow(output_headers)
        writer.writerow([percentages.get(col, 0.0) for col in output_headers])

if __name__ == "__main__":
    main()

"""
Input table with this format:

Order	SuperFamily	Total_bp	Genome_proportion
DNA	DNA	19469398	0.009175972
DNA	DNA?	2194	1.03E-06
DNA	Other-DNA	6444596	0.003037353
DNA	TcMariner	40204420	0.018948436
DNA	hAT	78062882	0.036791217
DNA	piggyBac	791778	0.000373167
LINE	I	167189	7.88E-05
LINE	L1	423024754	0.199372549
LINE	Other-LINE	36979829	0.017428679
LINE	Penelope	357492	0.000168487
LTR	Copia	660642	0.000311362
LTR	ERV	113738546	0.053605241
LTR	Gypsy	9312999	0.004389238
LTR	Other-LTR	44423357	0.020936831
LTR	Unknown	835417	0.000393734
RC	Helitron	241805558	0.113963521
RC	RC	11199254	0.005278234
SINE	Meg	5734	2.70E-06
SINE	Other-LINE	558	2.63E-07
SINE	Other-SINE	25862919	0.012189254
SINE	Rhin	20020	9.44E-06
SINE	Ves	143231908	0.067505531
Satellite	Satellite	16928	7.98E-06
Simple_repeat	Satellite	849289	0.000400272
Simple_repeat	Simple_repeat	19290574	0.009091692
Unknown	Unknown	10008494	0.004717026
			
DNA	all-DNA	144975268	0.06832718
LINE	all-LINE	460529264	0.217048511
LTR	all-LTR	168970961	0.079636406
RC	all-RC	253004812	0.119241755
SINE	all-SINE	169121139	0.079707185
Satellite	all-Satellite	16928	7.98E-06
Simple_repeat	all-Simple_repeat	20139863	0.009491964
Unknown	all-Unknown	10008494	0.004717026

Using only the bottom portion, generate a new table with this format. Note the converssion to percentages.
LINE	SINE	LTR	DNA	RC Unknown	Satellite	Simple Repeat
21.70	7.97	7.96	6.83	11.92	0.00	0.95	0.47

Use python with two intputs using argparse: the input table (-i), and the output table (-o).
"""