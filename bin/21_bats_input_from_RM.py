import argparse
import gzip
import csv
import os

def load_replacement_table(filepath):
    replacements = {}
    with open(filepath, 'r') as f:
        for line in f:
            old, new = line.strip().split('\t')
            replacements[old] = new
    return replacements

def process_repeatmasker_file(input_file, output_file, order_replacements, superfamily_replacements):
    ignored_classes = {"Segmenta", "scRNA", "rRNA", "tRNA", "snRNA", "RNA"}

    temp_output = output_file + ".tmp"

    with gzip.open(input_file, 'rt') as infile, open(temp_output, 'w', newline='') as temp_outfile:
        writer = csv.writer(temp_outfile, delimiter='\t')
        writer.writerow(["Chromosome", "Start", "Stop", "Strand", "Order", "SuperFamily", "Length"])
        
        # Skip the first three lines
        for _ in range(3):
            next(infile)
        
        for line in infile:
            columns = line.split()
            if len(columns) < 15:
                continue
            
            chromosome = columns[4]
            start = int(columns[5])
            stop = int(columns[6])
            strand = '-' if columns[8] == 'C' else '+'
            length = stop - start + 1
            
            if length < 50:
                continue

            class_family = columns[10]
            if any(cls in class_family for cls in ignored_classes):
                continue
            
            try:
                order, superfamily = class_family.split('/')
                order = order_replacements.get(order, order)
                superfamily = superfamily_replacements.get(superfamily, superfamily)
            except ValueError:
                continue

            writer.writerow([chromosome, start, stop, strand, order, superfamily, length])
    
    # Final filtering step to remove "Unknown" lines and write compressed output
    compressed_output = output_file if output_file.endswith('.gz') else output_file + '.gz'
    with open(temp_output, 'r') as temp_infile, gzip.open(compressed_output, 'wt', newline='') as outfile:
        reader = csv.reader(temp_infile, delimiter='\t')
        writer = csv.writer(outfile, delimiter='\t')
    
        for row in reader:
            if "Unknown" not in row:
                writer.writerow(row)

    # Clean up temporary file
    os.remove(temp_output)

def main():
    parser = argparse.ArgumentParser(description="Process RepeatMasker .out.gz file into TE density input.")
    parser.add_argument('-i', '--input', required=True, help='Input RepeatMasker .out.gz file')
    parser.add_argument('-o', '--output', required=True, help='Output .tsv file (will be compressed)')
    parser.add_argument('-or', '--order_replacements', required=True, help='Order replacement table file')
    parser.add_argument('-s', '--superfamily_replacements', required=True, help='SuperFamily replacement table file')

    args = parser.parse_args()

    order_replacements = load_replacement_table(args.order_replacements)
    superfamily_replacements = load_replacement_table(args.superfamily_replacements)

    process_repeatmasker_file(args.input, args.output, order_replacements, superfamily_replacements)

if __name__ == "__main__":
    main()


"""
Transform data from a compressed RepeatMasker out file (-i).

   SW  perc perc perc  query      position in query           matching       repeat              position in  repeat
score  div. del. ins.  sequence    begin     end    (left)    repeat         class/family         begin  end (left)   ID

   19  17.2  0.0  0.0  manual_scaffold_1    1401    1433 (213207054) +  A-rich         Low_complexity           1   33    (0)      1
   33   2.9  0.0  0.0  manual_scaffold_1    5777    5811 (213202676) +  (TGC)n         Simple_repeat            1   35    (0)      2
   18   0.0  0.0  0.0  manual_scaffold_1    9348    9367 (213199120) +  (G)n           Simple_repeat            1   20    (0)      3
   41   8.0  0.0  0.0  manual_scaffold_1   10312   10364 (213198123) +  (AC)n          Simple_repeat            1   53    (0)      4
   15   5.5  0.0  0.0  manual_scaffold_1   12666   12684 (213195803) +  (GT)n          Simple_repeat            1   19    (0)      5
  267  26.7  2.4  9.5  manual_scaffold_1   12857   12980 (213195507) C  nHeliBat1_NHu_mEptNil2.1.pri-7 RC/Helitron         (1300)  116      1      6
 1165  17.6  1.2  3.6  manual_scaffold_1   12882   13135 (213195352) C  LasBor-1.248_mPipNat1.1.hap1-2 DNA/TcMar-Mariner    (157) 1361   1114      7
 1297  13.7  0.4  2.6  manual_scaffold_1   12909   13140 (213195347) C  LasBor-5.32_mAntPal2.1.pri-7 SINE/Ves              (63)  433    207      8
 1259  18.9  1.1  2.9  manual_scaffold_1   12913   13190 (213195297) +  LasBor-5.32_mVesMur1.1.pri-10 SINE/Ves                 2  274  (215)      9
   14  18.8  0.0  0.0  manual_scaffold_1   13976   14006 (213194481) +  (ACAG)n        Simple_repeat            1   31    (0)     10
   12  23.8  1.4  9.2  manual_scaffold_1   14244   14313 (213194174) +  (ACAA)n        Simple_repeat            1   65    (0)     11
   16   0.0  0.0  0.0  manual_scaffold_1   14750   14766 (213193721) +  (A)n           Simple_repeat            1   17    (0)     12
   31   3.0  0.0  0.0  manual_scaffold_1   15649   15682 (213192805) +  (AATGC)n       Simple_repeat            1   34    (0)     13
 1614   8.5  1.0  1.7  manual_scaffold_1   16102   16372 (213192115) +  LasBor-5.32_mPipPyg1.1.pri-4 SINE/Ves               173  475    (5)     14
 1343  15.2  4.3  5.1  manual_scaffold_1   16135   16151 (213192336) +  MegLyr-1.203_mDasEga1.1.hap1-2 DNA/hAT-Charlie        307  445  (268)     15
 1515   9.7  1.2  3.7  manual_scaffold_1   16152   16398 (213192089) +  MyoBra-1.63_mDasEga1.1.hap1 RC/Helitron            287  527  (423)     16
 1343  15.2  4.3  5.1  manual_scaffold_1   16399   16412 (213192075) +  MegLyr-1.203_mDasEga1.1.hap1-2 DNA/hAT-Charlie        446  582  (131)     15

Output should look like this (-o) and be saved as a .tsv file.
Chromosome	Start	Stop	Strand	Order	SuperFamily	Length
manual_scaffold_1	12857	12980	-	RC	Helitron	124
manual_scaffold_1	12882	13135	-	DNA	TcMariner	254
manual_scaffold_1	12909	13140	-	SINE	Ves	232
manual_scaffold_1	12913	13190	+	SINE	Ves	278
manual_scaffold_1	16102	16372	+	SINE	Ves	271
manual_scaffold_1	16135	16151	+	DNA	hAT	17
manual_scaffold_1	16152	16398	+	RC	Helitron	247
manual_scaffold_1	16399	16412	+	DNA	hAT	14

Several rules to follow:
1. Ignore all input lines with Segmenta, Unknown, Low_complexity, Satellite, scRNA, rRNA, tRNA, snRNA, or Simple_repeat in them. 

2. Split the class/family column to obtain the Order and SuperFamily, respectively.

3. For all lines, replace values in the Order column as using the information from an input replacement table (-or). Replace the values on the left in the table with values on the right.
Example table:
DIRS	DIRS
DNA	DNA
DNA?	DNA
LINE	LINE
Low_complexity	Low_complexity
LTR	LTR
NonLTR	Unknown
RC	RC
Retrogene	Unknown
Retroposon	Unknown
... and so on.

4. Similarly, for the SuperFamily column, use a replacement table (-s). Replace the values on the left in the table with values on the right.
Example table:
DIRS	DIRS
Academ-1	Other-DNA
CACTA	Other-DNA
CMC-Chapaev-3	Other-DNA
CMC-EnSpm	Other-DNA
Crypton	Other-DNA
Crypton-A	Other-DNA
Crypton-V	Other-DNA
Dada	Other-DNA
DNA	DNA
Ginger	Other-DNA
Harbinger	Other-DNA
hAT	hAT
hAT?	hAT
hAT-Ac	hAT
hAT-Blackjack	hAT
hAT-Charlie	hAT
... and so on.

5. Explicitly skip the first three lines of the .out.gz input file.

6. Ignore any lines with Length <50 bp.

7. Use python and argparse to take in the .out.gz file, the name of the output file, and the two tables.
"""
