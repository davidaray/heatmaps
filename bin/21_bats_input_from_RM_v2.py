import argparse
import gzip
import csv
import shutil
import os

def load_replacement_table(file_path):
    replacements = {}
    with open(file_path) as f:
        for line in f:
            if line.strip():
                old, new = line.strip().split()
                replacements[old] = new
    return replacements

def parse_class_family(class_family):
    if '/' in class_family:
        order, superfamily = class_family.split('/')
    else:
        order, superfamily = class_family, "Unknown"
    return order.strip(), superfamily.strip()

def main():
    parser = argparse.ArgumentParser(description="Transform RepeatMasker .out.gz to formatted .tsv.")
    parser.add_argument("-i", "--input", required=True, help="Input RepeatMasker .out.gz file")
    parser.add_argument("-o", "--output", required=True, help="Output .tsv.gz file")
    parser.add_argument("-or", "--order_table", required=True, help="Order replacement table")
    parser.add_argument("-s", "--superfamily_table", required=True, help="SuperFamily replacement table")
    args = parser.parse_args()

    ignore_terms = {"Segmenta", "rRNA", "scRNA", "snRNA", "tRNA"}
    order_replace = load_replacement_table(args.order_table)
    sfam_replace = load_replacement_table(args.superfamily_table)

    with gzip.open(args.input, "rt") as infile, open(args.output, "w", newline='') as outfile:
        writer = csv.writer(outfile, delimiter='\t')
        writer.writerow(["Chromosome", "Start", "Stop", "Strand", "Order", "SuperFamily", "Length"])

        # Skip header
        for _ in range(3):
            next(infile)

        for line in infile:
            fields = line.strip().split()
            if len(fields) < 15:
                continue  # skip malformed lines

            rep_class = fields[10]
            if any(term in rep_class for term in ignore_terms):
                continue

            chrom = fields[4]
            start = int(fields[5])
            stop = int(fields[6])
            strand = '-' if fields[9] == 'C' else '+'
            length = stop - start + 1
            if length < 50:
                continue

            order, superfamily = parse_class_family(rep_class)
            order = order_replace.get(order, order)
            superfamily = sfam_replace.get(superfamily, superfamily)

            writer.writerow([chrom, start, stop, strand, order, superfamily, length])

    with open(args.output, 'rb') as f_in:
        with gzip.open(f"{args.output}.gz", 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)

    # Optionally remove the original .tsv file
    os.remove(args.output)

if __name__ == "__main__":
    main()

