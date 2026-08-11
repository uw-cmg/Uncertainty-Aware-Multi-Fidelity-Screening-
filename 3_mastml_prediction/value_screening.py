import pandas as pd
import sys 
import os

file_name = sys.argv[1]
folder_path = os.path.dirname(file_name)
df = pd.read_csv(file_name)

mask_le = df["y_pred"] <= 2
df_le     = df[mask_le]
df_other  = df[~mask_le]
df_le.to_csv(folder_path + "/mlWF_le_2.csv",      index=False)
