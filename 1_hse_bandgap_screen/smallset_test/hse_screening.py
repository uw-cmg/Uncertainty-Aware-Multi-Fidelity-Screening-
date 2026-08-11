import pandas as pd
import sys 
import os
import ast

file_name = sys.argv[1]
folder_path = os.path.dirname(file_name)
df = pd.read_csv(file_name)

hse_le = df["predict_HSE"] <= 0.1
df_le     = df[hse_le]
df_other  = df[~hse_le]
df_le.to_csv(file_name.rstrip(".csv") + "_HSEle01.csv",      index=False)
