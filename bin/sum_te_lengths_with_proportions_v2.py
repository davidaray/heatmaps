import argparse
import pandas as pd
import gzip
import re

def get_genome_size(summary_file):
    """Extract genome size from the compressed summary.gz file."""
    with gzip.open(summary_file, 'rt') as f:
        for line in f:
            if "Total Length:" in line:
                genome_size = int(re.search(r"Total Length:\s+(\d+)", line).group(1))
                return genome_size
    raise ValueError("Genome size not found in the summary file.")

def process_data(input_file, summary_file, output_file):
    """Process input data to compute Total_bp, Genome_proportion, and summarize Orders."""
    # Load the input data
    df = pd.read_csv(input_file, sep='\t', dtype={0: str})
    
    # Group by unique combinations of Order and SuperFamily, summing the Length
    grouped = df.groupby(['Order', 'SuperFamily'], as_index=False)['Length'].sum()
    grouped.rename(columns={'Length': 'Total_bp'}, inplace=True)
    
    # Get the genome size
    genome_size = get_genome_size(summary_file)
    
    # Calculate genome proportion
    grouped['Genome_proportion'] = grouped['Total_bp'] / genome_size
    
    # Sort by the 'Order' column alphabetically
    grouped.sort_values(by=['Order', 'SuperFamily'], inplace=True)
    
    # Compute totals for each Order
    order_totals = grouped.groupby('Order', as_index=False)['Total_bp'].sum()
    order_totals['Genome_proportion'] = order_totals['Total_bp'] / genome_size
    order_totals['SuperFamily'] = 'all-' + order_totals['Order']
    
    # Add a blank row for visual separation
    blank_row = pd.DataFrame([['', '', '', '']], columns=grouped.columns)
    
    # Combine the grouped table with order totals
    final_df = pd.concat([grouped, blank_row, order_totals], ignore_index=True)
    
    # Save the final table to output file
    final_df.to_csv(output_file, sep='\t', index=False)

def main():
    """Main function to parse arguments and process data."""
    parser = argparse.ArgumentParser(description="Summarize TE lengths and calculate genome proportions.")
    parser.add_argument('-i', '--input', required=True, help="Input file with TE data (tab-separated).")
    parser.add_argument('-s', '--summary', required=True, help="Compressed summary.gz file with genome size.")
    parser.add_argument('-o', '--output', required=True, help="Output file for summarized table.")
    args = parser.parse_args()
    
    # Process the data
    process_data(args.input, args.summary, args.output)

if __name__ == "__main__":
    main()

