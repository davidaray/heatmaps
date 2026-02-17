#!/bin/sh
#SBATCH --job-name=gt10_table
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
TABLEDIR=$WORKDIR/rm_tables_lt10
BIN=$WORKDIR/bin
BEDS=/lustre/scratch/daray/bat1k_TE_analyses/bed_files/lt10
SUMMARIES=/lustre/scratch/daray/bat1k_TE_analyses/bed_files
LIST=/lustre/scratch/daray/bat1k_TE_analyses/primary_assemblies_all.txt
OUTTABLE=$WORKDIR/21_bats_table_lt10_superfamily.tsv
PROPTABLE=$WORKDIR/21_bats_table_prop_lt10_superfamily.tsv

mkdir -p $TABLEDIR
cd $WORKDIR

[ -f "$OUTTABLE" ] && rm "$OUTTABLE"

echo -e "Assembly\tLINE\tSINE\tLTR\tDNA\tRC\tUnknown\tSatellite\tSimple Repeat" > $OUTTABLE

cat $LIST | while read i; do
    GENOME=$i
    # Transform the table
    python $BIN/transform_genome_table_superfamily_v1.py \
        -i $TABLEDIR/${GENOME}_te_occupancy_table.tsv \
        -o $TABLEDIR/${GENOME}_superfamily_data.tsv

    # Append to table
    SPECIES_LINE=$(tail -1 $TABLEDIR/${GENOME}_superfamily_data.tsv)
    SPECIES_DATA="${GENOME}\t${SPECIES_LINE}"
    echo -e "$SPECIES_DATA" >> $OUTTABLE
done

python $BIN/add_te_proportions.py \
	-i $OUTTABLE \
	-o $PROPTABLE
	


