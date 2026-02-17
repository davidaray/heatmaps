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
TABLEDIR=$WORKDIR/rm_tables_gt10
BIN=$WORKDIR/bin
BEDS=/lustre/scratch/daray/bat1k_TE_analyses/bed_files/gt10
SUMMARIES=/lustre/scratch/daray/bat1k_TE_analyses/bed_files
LIST=/lustre/scratch/daray/bat1k_TE_analyses/primary_assemblies_all.txt
OUTTABLE=$WORKDIR/21_bats_table_gt10_v2.tsv
PROPTABLE=$WORKDIR/21_bats_table_prop_gt10_v2.tsv

mkdir -p $TABLEDIR
cd $WORKDIR

[ -f "$OUTTABLE" ] && rm "$OUTTABLE"

# echo -e "Assembly\tLINE\tSINE\tLTR\tDNA\tRC\tUnknown\tSatellite\tSimple Repeat" > $OUTTABLE
echo -e "Assembly\tLINE_Proportion\tLINE-I_Proportion\tLINE-L1_Proportion\tLINE-Penelope_Proportion\tOther-LINE_Proportion\tSINE_Proportion\tSINE-Meg_Proportion\tSINE-Rhin_Proportion\tSINE-Ves_Proportion\tOther-SINE_Proportion\tLTR_Proportion\tLTR-Copia_Proportion\tLTR-ERV_Proportion\tLTR-Gypsy_Proportion\tLTR-Unknown_Proportion\tOther-LTR_Proportion\tDNA_Proportion\tDNA-DNA_Proportion\tDNA-hAT_Proportion\tDNA-piggyBac_Proportion\tDNA-TcMariner_Proportion\tOther-DNA_Proportion\tRC_Proportion\tRC-Helitron_Proportion\tRC-RC_Proportion\tUnknown_Proportion" > $PROPTABLE


cat $LIST | while read i; do
    GENOME=$i
	echo "Processing "${GENOME}"" "$(date)"
    echo "Create pre-data table from RepeatMasker output file."
    python $BIN/21_bats_input_from_RM_v3.py \
        -i $BEDS/${GENOME}.fa.out.gz \
        -o $TABLEDIR/${GENOME}_te_occupancy.tsv.gz \
        -or $BIN/order_replacements.txt \
        -s $BIN/superfamily_replacements.txt

    echo "Generate proportions file"
    python $BIN/sum_te_lengths_with_proportions_v2.py \
        -i $TABLEDIR/${GENOME}_te_occupancy.tsv.gz \
        -s $SUMMARIES/${GENOME}.summary.gz \
        -o $TABLEDIR/${GENOME}_te_occupancy_table.tsv
	
    echo "Transform the table"
    python $BIN/summarize_te_v1.py \
        -i $TABLEDIR/${GENOME}_te_occupancy_table.tsv \
        -o $TABLEDIR/${GENOME}_data_v2.tsv

    echo "Append to table"
    SPECIES_LINE=$(tail -1 $TABLEDIR/${GENOME}_data_v2.tsv)
    SPECIES_DATA="${GENOME}\t${SPECIES_LINE}"
    echo -e "$SPECIES_DATA" >> $PROPTABLE
done



