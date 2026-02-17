# Bat1k heatmaps

Had to regenerate the input files because I revised the TE library and re-ran RepeatMasker.

New files have the same names as previous files and all filtering was performed as before. 

### Prep by running all of the filtering scripts in the bed_files directory. In particular, need to run *gt_filter.sh* and *lt_filter.sh* to get the ranges described below. 

### 1. Calculate proportions for less than 10% divergence and greater than 10% divergence (10-25%).
Generate the relevant files using  
```
cd /lustre/scratch/daray/bat1k_TE_analyses/plotting/21_bats_table/bin
sbatch 21_bats_gt10_v2.sh
sbatch 21_bats_lt10_v2.sh
```
### Note that the scripts above use *summary_te_v1.py*, which calculates the TE proportions only from the repetitive content that accumulated in the time range specified (<10 or 10-25). This is important, as I want to determine only what the relative accumulation of each TE class/subfamily is compared to each of the other TE classes/subfamilies, not to the entire genome. Doing it using proportions compared to the entire genome wouldn't provide realistic deltas of relative TE accumulation.  

Output: *21_bats_table_prop_lt10_v2.tsv* and *21_bats_table_prop_gt10_v2.tsv*

### 2. Calculate proportion deltas
Use diff_te_proportions.py to calculate differences between *21_bats_table_gt10.tsv* and *21_bats_table_lt10.tsv*.
```
cd /lustre/scratch/daray/bat1k_TE_analyses/plotting/21_bats_table
python bin/diff_te_proportions_v3.py \
    -i1 21_bats_table_prop_lt10_v2.tsv \
    -i2 21_bats_table_prop_gt10_v2.tsv \
    -o 21_bats_lt10-gt10_v2.tsv
```

## 2.5 Create delta table
*create_delta_table*.py*
```
#!/usr/bin/env python3

import argparse
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description="Merge TE deltas with taxonomic mapping."
    )
    parser.add_argument("--diffs", required=True, help="Input table with TE deltas")
    parser.add_argument("--mapping", required=True, help="Mapping table linking assemblies to species/families")
    parser.add_argument("--output", required=True, help="Output TSV file")
    args = parser.parse_args()

    # Read input files
    diffs = pd.read_csv(args.diffs, sep="\t")
    mapping = pd.read_csv(args.mapping, sep="\t")

    # Merge diffs with mapping (Assembly ↔ Species_ID)
    merged = mapping.merge(diffs, left_on="Species_ID", right_on="Assembly", how="inner")

    # Select required columns
    te_cols = ["LINE", "SINE", "LTR", "DNA", "RC", "Unknown"]
    out_cols = ["Taxonomic_Family", "Binomial_Species_Name"] + [
        f"{col} (Δ Proportional Accum.)" for col in te_cols
    ]

    merged.rename(columns={c: f"{c} (Δ Proportional Accum.)" for c in te_cols}, inplace=True)

    # Write to output
    merged[out_cols].to_csv(args.output, sep="\t", index=False)


if __name__ == "__main__":
    main()
```
```
cd /lustre/scratch/daray/bat1k_TE_analyses/plotting/21_bats_table
python bin/create_delta_table_v3.py \
    --diffs 21_bats_lt10-gt10_v2.tsv \
    --mapping ../../species_mapping_full.tsv \
    --output te_delta_proportions_v3.tsv

```
Automatically sorts on taxonomic family.
### 3. Generated a primary class-based heatmap using data.

Used a python script, *te_heatmap_v3.py*

```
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
        "SINE (Δ Proportional Accum.)",
        "LTR (Δ Proportional Accum.)",
        "DNA (Δ Proportional Accum.)",
        "RC (Δ Proportional Accum.)",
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
```
```
conda activate plotting
python bin/te_heatmap_v4.py \
    -it te_delta_proportions_v3.tsv \
    -p te_class_heatmap_v3.png
```
This looks very nice.
![te_class_heatmap_v3](https://hackmd.io/_uploads/BJH9eov9gl.png)

## Notice that there seems to be a huge increase in LINE-Other in CraTho.

What are these? 

Converted the data to .bed and did some calculations. Found that the #LINE/Unknown category is quite high in the recent RM output.

Saved flagged consensus sequences as a file, *LINE2check.txt*, and extracted using:
```
cd /lustre/scratch/daray/bat1k_TE_analyses/mCraTho_LINE_check
python ~/gitrepositories/bioinfo_tools/pull_seqs.py \
    -f ../bat1k_named_20250805.fa \
    -l LINE2check.txt \
    -o LINEs2check.fa
```


Notice that ALL of them are from our manual curations from Zoonomia. So, they've never been run through TEClass.

Copied the output and ran through TEClass2 (https://www.bioinformatics.uni-muenster.de/tools/teclass2/index.pl?lang=en)

Downloaded results in three batches. 
*TEclass2_CraTho_batch1.txt*
*TEclass2_CraTho_batch1.txt*
*TEclass2_CraTho_batch3.txt*

I bet a lot of them are actually L1.

Results from TEClass2 confirm this. 

Rename them and replace the headers in the library. Then re-run RepeatMasker again.... crap. It takes FOREVER.

```
cd /lustre/scratch/daray/bat1k_TE_analyses/mCraTho_LINE_check
(cat TEclass2_CraTho_batch1.txt; tail -n +2 -q TEclass2_CraTho_batch2.txt TEclass2_CraTho_batch3.txt TEclass2_CraTho_batch4.txt TEclass2_CraTho_batch5.txt) > TEclass2_CraTho_combined.txt

CURATIONDIRECTORY=/lustre/scratch/daray/bat1k_TE_analyses/curation_templates

python convert_TEclass_output.py \
    -i TEclass2_CraTho_combined.txt \
    -o1 TEclass2_CraTho_output1_probabilities.tsv \
    -o2 TEclass2_CraTho_output1_converstion_table.tsv

python replace_fasta_headers_teclass2_v2.py \
	-f LINEs2check.fa \
	-i TEclass2_CraTho_output1_conversion_table.tsv \
	-o LINEs2check_teclass.fa

LIBRARY=/lustre/scratch/daray/bat1k_TE_analyses/bat1k_named_20250805.fa
python ${CURATIONDIRECTORY}/replace_original_headers.py \
	-f1 $LIBRARY \
	-f2 LINEs2check_teclass.fa \
	-o bat1k_named_20250905.fa
    
cp bat1k_named_20250905.fa ..
```

New library with the corrected headers is *bat1k_named_20250905.fa*

Need to re-run RepeatMasker.

```
cd /lustre/scratch/daray/bat1k_TE_analyses/repeatmasker
for FILE in *_RM.sh; do sed -i "s/bat1k_named_20250805.fa/bat1k_named_20250905.fa/g" $FILE; rm -rf ${FILE%.sh}/ ; sbatch $FILE; done
```

### 09/15/2025 Re-ran repeatmasker and all downstream analyses. Took a full week.







