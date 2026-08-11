import pandas as pd
import os
from sys import argv

path = os.getcwd()
file_i = argv[1]
required_columns = ['bulk_index','Composition','Elements','Bandgap']

df_i = pd.read_csv(file_i)
df_selected = df_i[required_columns]
df_no_duplicates = df_selected.drop_duplicates()

# Save to output file
df_no_duplicates.to_csv(path + "/gnome_outdomain.csv", index=False)
