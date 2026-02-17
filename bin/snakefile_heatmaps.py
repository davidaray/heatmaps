# Establish bash shell
shell.prefix(
    'source ~/.bashrc 2>/dev/null || true; '
    '. ~/miniforge3/etc/profile.d/conda.sh; '
    'conda activate insurveyor-env 2>/dev/null || true; '
)

# Imports
import os

# Fetch config values
configfile: 'config.yaml'
WORKINGDIR = config['WORKINGDIR']
BIN = config['BIN']
RESULTS = config['RESULTS']
WORKINGFILES = config['WORKINGFILES']

# Rules
rule all:
	intput:
        'RESULTS/te_class_heatmap_v3.png'
	
rule generate_heatmap:
	input: 
		'WORKINGFILES/te_delta_proportions_v3.tsv'
	output:
		'RESULTS/te_class_heatmap.png
	log: 
        'RESULTS/logs/generate_heatmap.log'        
    shell:
        'python bin/te_heatmap_v4.py \
            -it te_delta_proportions_v3.tsv \
            -p te_class_heatmap_v3.png
            
