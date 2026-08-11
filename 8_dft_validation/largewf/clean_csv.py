import pandas as pd

# Input and output file paths
input_file = "./workfunctions_match.csv"
output_file = "./workfunctions_match_clean.csv"

# Read CSV, treating 'None' as missing values
df = pd.read_csv(input_file, na_values=["None"])

# Drop rows where any column has NaN (from 'None')
df_clean = df.dropna()

# Save cleaned DataFrame to new CSV
df_clean.to_csv(output_file, index=False)

print(f"Original rows: {len(df)}")
print(f"Cleaned rows: {len(df_clean)}")
print(f"Cleaned file saved to: {output_file}")
