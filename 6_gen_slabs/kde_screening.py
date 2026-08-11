import pandas as pd
import sys 
import os
import ast

file_name = sys.argv[1]
folder_path = os.path.dirname(file_name)
df = pd.read_csv(file_name)

mask_le = df["d_pred"] <= 0.92
df_le     = df[mask_le]
df_other  = df[~mask_le]
df_sorted = df_le.sort_values(by='y_pred', ascending=True)
df_sorted.to_csv(file_name.rstrip(".csv") + "_dle092.csv",      index=False)
