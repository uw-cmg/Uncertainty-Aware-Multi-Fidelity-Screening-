import pandas as pd
import sys 
import os

file_name = sys.argv[1]
folder_path = os.path.dirname(file_name)
df = pd.read_csv(file_name)

mask_le = df["AFM_ML_WF"] >= 6.5
df_le     = df[mask_le]
df_other  = df[~mask_le]
df_le.to_csv(folder_path + "/mlWF_le_65.csv",      index=False)
