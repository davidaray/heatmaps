#!/bin/sh
#SBATCH --job-name=15-20_table
#SBATCH --output=%x.%j.out
#SBATCH --error=%x.%j.err
#SBATCH --partition=nocona
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --time=04:00:00

. ~/miniforge3/etc/profile.d/conda.sh
conda activate plotting

# Define variables
WORKDIR=/lustre/scratch/daray/bat1k_TE_analyses/plotting/21_bats_table
TABLEDIR=$WORKDIR/rm_tables_15-20
BIN=$WORKDIR/bin
BEDS=/lustre/scratch/daray/bat1k_TE_analyses/bed_files/15-20
SUMMARIES=/lustre/scratch/daray/bat1k_TE_analyses/bed_files
LIST=/lustre/scratch/daray/bat1k_TE_analyses/primary_assemblies_all.txt
OUTTABLE=$WORKDIR/21_bats_table_15-20.tsv
PROPTABLE=$WORKDIR/21_bats_table_prop_15-20.tsv

mkdir -p $TABLEDIR
cd $WORKDIR

[ -f "$OUTTABLE" ] && rm "$OUTTABLE"

echo -e "Assembly\tLINE\tSINE\tLTR\tDNA\tRC\tUnknown\tSatellite\tSimple Repeat" > $OUTTABLE

cat $LIST | while read i; do
    GENOME=$i
    # Create pre-data table from RepeatMasker output file.
    python $BIN/21_bats_input_from_RM_v3.py \
        -i $BEDS/${GENOME}.fa.out.gz \
        -o $TABLEDIR/${GENOME}_te_occupancy.tsv.gz \
        -or $BIN/order_replacements.txt \
        -s $BIN/superfamily_replacements.txt

    # Generate proportions file
    python $BIN/sum_te_lengths_with_proportions_v2.py \
        -i $TABLEDIR/${GENOME}_te_occupancy.tsv.gz \
        -s $SUMMARIES/${GENOME}.summary.gz \
        -o $TABLEDIR/${GENOME}_te_occupancy_table.tsv
	
    # Transform the table
    python $BIN/transform_genome_table_v2.py \
        -i $TABLEDIR/${GENOME}_te_occupancy_table.tsv \
        -o $TABLEDIR/${GENOME}_data.tsv

    # Append to table
    SPECIES_LINE=$(tail -1 $TABLEDIR/${GENOME}_data.tsv)
    SPECIES_DATA="${GENOME}\t${SPECIES_LINE}"
    echo -e "$SPECIES_DATA" >> $OUTTABLE
done

python $BIN/add_te_proportions.py \
	-i $OUTTABLE \
	-o $PROPTABLE
	


