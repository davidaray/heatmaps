import argparse
import pandas as pd


def transform_table(input_file, output_file):
    # Read the file and split into two parts
    with open(input_file, 'r') as f:
        lines = f.read().split('\n')
    
    # Extract the top part of the table (before the blank line)
    top_lines = []
    for line in lines:
        if line.strip() == '':
            break
        top_lines.append(line)
    
    # Load the top part into a DataFrame
    from io import StringIO
    top_part = '\n'.join(top_lines)
    df = pd.read_csv(StringIO(top_part), sep='\t')
    
    # Multiply numerical values by 100 and round to 2 decimals
    df['Genome_proportion'] = (df['Genome_proportion'] * 100).round(2)
    
    # Initialize data for the output file
    output_lines = []
    
    # Genome-level data
    genome_total = df['Genome_proportion'].sum()
    repetitive_total = genome_total
    unmasked = 100 - genome_total  # Since proportions now represent percentages
    output_lines.append(f"Genome\t[{repetitive_total:.2f}]\tRepetitive")
    output_lines.append(f"Genome\t[{unmasked:.2f}]\tUnmasked")
    
    # Transposable Elements (TEs) vs Simple Repeats
    te_total = df[~df['Order'].isin(['Satellite', 'Simple_repeat'])]['Genome_proportion'].sum()
    satellite_total = df[df['Order'] == 'Satellite']['Genome_proportion'].sum()
    simple_total = df[df['Order'] == 'Simple_repeat']['Genome_proportion'].sum()
    output_lines.append(f"Repetitive\t[{te_total:.2f}]\tTransposable Element")
    if satellite_total > 0:
        output_lines.append(f"Repetitive\t[{satellite_total:.2f}]\tSatellite")
    if simple_total > 0:
        output_lines.append(f"Repetitive\t[{simple_total:.2f}]\tSimple")
    
    # Class I vs Class II
    class_i_total = df[df['Order'].isin(['LINE', 'SINE', 'LTR'])]['Genome_proportion'].sum()
    class_ii_total = df[df['Order'].isin(['DNA'])]['Genome_proportion'].sum()
    rolling_circle_total = df[df['Order'] == 'RC']['Genome_proportion'].sum()
    output_lines.append(f"Transposable Element\t[{class_i_total:.2f}]\tClass I")
    output_lines.append(f"Transposable Element\t[{class_ii_total + rolling_circle_total:.2f}]\tClass II")
    
    # Class I breakdown
    non_ltr_total = df[df['Order'].isin(['LINE', 'SINE'])]['Genome_proportion'].sum()
    ltr_total = df[df['Order'] == 'LTR']['Genome_proportion'].sum()
    output_lines.append(f"Class I\t[{non_ltr_total:.2f}]\tNon-LTR retrotransposon")
    output_lines.append(f"Class I\t[{ltr_total:.2f}]\tLTR retrotransposon")
    
    # Non-LTR retrotransposon breakdown
    non_ltr_df = df[df['Order'].isin(['LINE', 'SINE'])]
    for _, row in non_ltr_df.iterrows():
        output_lines.append(f"Non-LTR retrotransposon\t[{row['Genome_proportion']:.2f}]\t{row['SuperFamily']}")
    
    # LTR retrotransposon breakdown
    ltr_df = df[df['Order'] == 'LTR']
    for _, row in ltr_df.iterrows():
        output_lines.append(f"LTR retrotransposon\t[{row['Genome_proportion']:.2f}]\t{row['SuperFamily']}")
    
    # Class II breakdown
    tir_total = df[df['Order'] == 'DNA']['Genome_proportion'].sum()
    output_lines.append(f"Class II\t[{tir_total:.2f}]\tTIR TE")
    for _, row in df[df['Order'] == 'DNA'].iterrows():
        output_lines.append(f"TIR TE\t[{row['Genome_proportion']:.2f}]\t{row['SuperFamily']}")
    
    # Rolling Circle breakdown
    if rolling_circle_total > 0:
        for _, row in df[df['Order'] == 'RC'].iterrows():
            output_lines.append(f"Class II\t[{row['Genome_proportion']:.2f}]\tRolling Circle")
            output_lines.append(f"Rolling Circle\t[{row['Genome_proportion']:.2f}]\t{row['SuperFamily']}")
    
    # Write to output file
    with open(output_file, 'w') as f:
        f.write('\n'.join(output_lines))


def main():
    parser = argparse.ArgumentParser(description="Transform a genome proportion table into a hierarchical format with percentages.")
    parser.add_argument('-i', '--input', required=True, help="Input table file (tab-separated)")
    parser.add_argument('-o', '--output', required=True, help="Output file")
    args = parser.parse_args()
    
    transform_table(args.input, args.output)


if __name__ == '__main__':
    main()
