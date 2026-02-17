import argparse
import pandas as pd

def process_table(input_file, output_file):
    # Read input
    df = pd.read_csv(input_file, sep="\t")

    # --- Step 1: Merge "DNA DNA?" into "DNA DNA" ---
    dna_mask = (df["Order"] == "DNA") & (df["SuperFamily"] == "DNA")
    dna_q_mask = (df["Order"] == "DNA") & (df["SuperFamily"] == "DNA?")
    if dna_mask.any() and dna_q_mask.any():
        df.loc[dna_mask, ["Total_bp","Genome_proportion"]] += df.loc[dna_q_mask, ["Total_bp","Genome_proportion"]].values
        df = df[~dna_q_mask]

    # --- Step 2: Merge "SINE Other-LINE" into "SINE Other-SINE" ---
    sine_other_line = (df["Order"] == "SINE") & (df["SuperFamily"] == "Other-LINE")
    sine_other_sine = (df["Order"] == "SINE") & (df["SuperFamily"] == "Other-SINE")
    if sine_other_line.any() and sine_other_sine.any():
        df.loc[sine_other_sine, ["Total_bp","Genome_proportion"]] += df.loc[sine_other_line, ["Total_bp","Genome_proportion"]].values
        df = df[~sine_other_line]

    # --- Step 3: Filter out the "all-*" summary lines ---
    df = df[~df["SuperFamily"].str.startswith("all-")]

    # --- Step 4: Reformat headers and values ---
    df["Header"] = df["Order"] + "/" + df["SuperFamily"]
    headers = df["Header"].tolist()
    values = (df["Genome_proportion"] * 100).tolist()

    # --- Step 5: Write output ---
    with open(output_file, "w") as out:
        out.write("\t".join(headers) + "\n")
        out.write("\t".join(f"{v:.7f}" for v in values) + "\n")

def main():
    parser = argparse.ArgumentParser(description="Process TE summary table into percentage format.")
    parser.add_argument("-i", required=True, help="Input TSV file")
    parser.add_argument("-o", required=True, help="Output TSV file")
    args = parser.parse_args()

    process_table(args.i, args.o)

if __name__ == "__main__":
    main()

"""
I have multiple data files with this format:
Order	SuperFamily	Total_bp	Genome_proportion
DNA	DNA	14983753	0.007061878
DNA	DNA?	993	4.68E-07
DNA	Other-DNA	4574957	0.002156188
DNA	TcMariner	28741406	0.013545891
DNA	hAT	44118229	0.020793024
DNA	piggyBac	459580	0.000216601
LINE	I	102216	4.82E-05
LINE	L1	241363464	0.113755161
LINE	Other-LINE	12211473	0.005755296
LINE	Penelope	196211	9.25E-05
LTR	Copia	452363	0.0002132
LTR	ERV	68294770	0.032187484
LTR	Gypsy	5523458	0.002603219
LTR	Other-LTR	11946191	0.005630268
LTR	Unknown	665802	0.000313794
RC	Helitron	198231768	0.093427092
RC	RC	9455758	0.004456521
SINE	Meg	4664	2.20E-06
SINE	Other-LINE	337	1.59E-07
SINE	Other-SINE	8446298	0.00398076
SINE	Rhin	13392	6.31E-06
SINE	Ves	85789579	0.040432828
Satellite	Satellite	9306	4.39E-06
Simple_repeat	Satellite	510795	0.000240739
Simple_repeat	Simple_repeat	8155896	0.003843893
Unknown	Unknown	8452322	0.003983599
			
DNA	all-DNA	92878918	0.04377405
LINE	all-LINE	253873364	0.119651106
LTR	all-LTR	86882584	0.040947964
RC	all-RC	207687526	0.097883613
SINE	all-SINE	94254270	0.044422256
Satellite	all-Satellite	9306	4.39E-06
Simple_repeat	all-Simple_repeat	8666691	0.004084632
Unknown	all-Unknown	8452322	0.003983599

1. add the numerical values from the line with "DNA DNA?" to the line with "DNA DNA" and remove the "DNA DNA?" line.

2. add the numerical values from the line with "SINE	Other-LINE" to the line with "SINE	Other-SINE" and remove the "SINE	Other-LINE" line.

3. Using only the top portion, generate a new table with this format. Note the converssion to percentages. 

DNA/DNA	DNA/Other-DNA	DNA/TcMariner	DNA/hAT	DNA/piggyBac	LINE/I	LINE/L1	LINE/Other-LINE	LINE/Penelope	LTR/Copia	LTR/ErRV	LTR/Gypsy	LTR/Other-LTR	LTR/Unknown	RC/Helitron	RC/RC	SINE/Meg	SINE/Other-SINE	SINE/Rhin	SINE/Ves	Unknown
0.7062346	0.2156188	1.3545891	2.0793024	0.0216601	0.00482	11.3755161	0.5755296	0.00925	0.02132	3.2187484	0.2603219	0.5630268	0.0313794	9.3427092	0.4456521	0.00022	0.3980919	0.000631	4.0432828	0.3983599
 
Use python with two intputs using argparse: the input table (-i), and the output table (-o).
"""
