#!/usr/bin/env python3

import argparse
import gzip
import csv

def load_replacement_table(path):
    """Load a two-column replacement table into a dictionary."""
    replacements = {}
    with open(path, 'r') as f:
        for line in f:
            if line.strip():
                key, val = line.strip().split('\t')
                replacements[key] = val
    return replacements

def parse_repeatmasker_line(fields):
    """Parse a line from RepeatMasker output into a structured dictionary."""
    try:
        chrom = fields[4]
        start = int(fields[5])
        end = int(fields[6])
        strand = '-' if fields[8] == 'C' else '+'
        class_family = fields[10]
        order, superfamily = class_family.split('/') if '/' in class_family else (class_family, class_family)
        length = end - start + 1
        return {
            'Chromosome': chrom,
            'Start': start,
            'Stop': end,
            'Strand': strand,
            'Order': order,
            'SuperFamily': superfamily,
            'Length': length
        }
    except Exception:
        return None

def should_skip_line(fields, min_length, skip_keywords):
    """Determine whether a line should be skipped based on criteria."""
    if len(fields) < 15:
        return True
    class_family = fields[10]
    if any(keyword in class_family for keyword in skip_keywords):
        return True
    try:
        start = int(fields[5])
        end = int(fields[6])
        length = end - start + 1
        if length < min_length:
            return True
    except ValueError:
        return True
    return False

def main():
    parser = argparse.ArgumentParser(description="Parse RepeatMasker .out.gz file and output filtered annotations.")
    parser.add_argument('-i', '--input', required=True, help='Input RepeatMasker .out.gz file')
    parser.add_argument('-o', '--output', required=True, help='Output gzipped TSV file')
    parser.add_argument('-or', '--order_replacements', required=True, help='Order replacement table (tab-delimited)')
    parser.add_argument('-s', '--superfamily_replacements', required=True, help='SuperFamily replacement table (tab-delimited)')
    args = parser.parse_args()

    # Load replacement tables
    order_replacements = load_replacement_table(args.order_replacements)
    superfamily_replacements = load_replacement_table(args.superfamily_replacements)

    skip_keywords = {'Segmenta', 'scRNA', 'rRNA', 'tRNA', 'snRNA', 'RNA'}
    min_length = 50

    with gzip.open(args.input, 'rt') as infile, gzip.open(args.output, 'wt', newline='') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=['Chromosome', 'Start', 'Stop', 'Strand', 'Order', 'SuperFamily', 'Length'], delimiter='\t')
        writer.writeheader()

        # Skip the first three header lines
        for _ in range(3):
            next(infile)

        for line in infile:
            if not line.strip():
                continue
            fields = line.strip().split()
            if should_skip_line(fields, min_length, skip_keywords):
                continue
            entry = parse_repeatmasker_line(fields)
            if not entry:
                continue
            # Apply replacements
            entry['Order'] = order_replacements.get(entry['Order'], entry['Order'])
            entry['SuperFamily'] = superfamily_replacements.get(entry['SuperFamily'], entry['SuperFamily'])
            writer.writerow(entry)

if __name__ == '__main__':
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
1. Ignore all input lines with Segmenta, scRNA, rRNA, tRNA, or snRNA in them. 

2. Split the class/family column to obtain the Order and SuperFamily, respectively.

4. For the SuperFamily column, use a replacement table (-s). Replace the values on the left in the table with values on the right.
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

4. After performing the Superfamily replacements, replace values in the Order column as using the information from an input replacement table (-or). Replace the values on the left in the table with values on the right.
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

5. Explicitly skip the first three lines of the .out.gz input file.

6. Ignore any lines with Length <50 bp.

7. Use python and argparse to take in the .out.gz file, the name of the output file, and the two tables.
"""
