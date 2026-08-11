import pandas as pd

# Input and output file paths
input_file = "./workfunctions_match.csv"
output_file = "./workfunctions_match_clean.csv"

# Read CSV, treating 'None' as missing values
df = pd.read_csv(input_file, na_values=["None"])

# Drop rows where any column has NaN (from 'None')
df_clean = df.dropna()

df_sort = df_clean.sort_values(by="Work_Function(eV)", ascending=True)
# Save cleaned DataFrame to new CSV
greater_than_7 = (df_sort["Work_Function(eV)"] >= 7).sum()
less_than_2 = (df_sort["Work_Function(eV)"] <= 2).sum()

print(f"Rows with Work_Function(eV) => 7: {greater_than_7}")
print(f"Rows with Work_Function(eV) <= 2: {less_than_2}")

df_sort.to_csv(output_file, index=False)

print(f"Original rows: {len(df)}")
print(f"Cleaned rows: {len(df_clean)}")
print(f"Cleaned file saved to: {output_file}")
