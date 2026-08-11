import pandas as pd

# Read the data into pandas DataFrames
df1 = pd.read_csv('/scratch/jmeng43/photocathod/8v1_DFT/largewf/workfunction_results.csv', dtype={'Surface_Index': str})
df2 = pd.read_csv('/scratch/jmeng43/photocathod/7v2_contcar_screen/contcar_wf_above_5.8_withEbar.csv')

# Function to parse folder_name to extract components
def parse_folder_name(folder_name):
    """
    Parse folder name like 'Ag1Al5Au4Ba2_010_2' to extract:
    - composition: 'Ag1Al5Au4Ba2'
    - surface_index: '010'
    - surface_number: 2
    """
    try:
        parts = folder_name.split('_')
        if len(parts) >= 3:
            composition = parts[0]
            surface_index = parts[1]
            surface_number = int(parts[2])
            return composition, surface_index, surface_number
        else:
            return None, None, None
    except:
        return None, None, None

# Parse folder_name in df2 to extract matching components
df2[['Composition_Parsed', 'Surface_Index_Parsed', 'Surface_Number_Parsed']] = df2['folder_name'].apply(
    lambda x: pd.Series(parse_folder_name(x))
)

# Initialize new columns in df1 with NaN values
df1['CONTCAR_m3gnet_WF'] = pd.NA  
df1['CONTCAR_m3gnet_Ebar'] = pd.NA

# Debug: Show some examples of parsed data
print("Sample of parsed df2 data:")
print(df2[['folder_name', 'Composition_Parsed', 'Surface_Index_Parsed', 'Surface_Number_Parsed']].head())
print("\nSample of df1 data:")
print(df1[['Composition', 'Surface_Index', 'Surface_Number']].head())
print("\n" + "="*80)

# Loop through each row in df1
matched_count = 0
for idx1, row1 in df1.iterrows():
    composition1 = row1['Composition']
    surface_index1 = row1['Surface_Index']
    surface_number1 = row1['Surface_Number']
    
    print(f"Processing row {idx1}: {composition1}, Surface Index: {surface_index1}, Surface Number: {surface_number1}")
    
    # Look for matching rows in df2
    matches = df2[
        (df2['Composition_Parsed'] == composition1) &
        (df2['Surface_Index_Parsed'] == surface_index1) &
        (df2['Surface_Number_Parsed'] == surface_number1)
    ]
    
    if not matches.empty:
        # If matches found, take the first match
        match = matches.iloc[0]
        df1.at[idx1, 'CONTCAR_m3gnet_WF'] = match['CONTCAR_m3gnet_WF']
        df1.at[idx1, 'CONTCAR_m3gnet_Ebar'] = match['CONTCAR_m3gnet_Ebar']
        
        print(f" -> Match found! Folder: {match['folder_name']}")
        print(f"    CONTCAR_m3gnet_WF: {match['CONTCAR_m3gnet_WF']:.4f}, CONTCAR_m3gnet_Ebar: {match['CONTCAR_m3gnet_Ebar']:.4f}")
        matched_count += 1
    else:
        print(f" -> No match found")

print(f"\n" + "="*80)
print(f"Summary: {matched_count} out of {len(df1)} rows matched successfully")

# Save the merged data
output_file = '/scratch/jmeng43/photocathod/8v1_DFT/largewf/workfunctions_match.csv'
df1.to_csv(output_file, index=False)
print(f"\nData saved to: {output_file}")
print("Data merging completed!")