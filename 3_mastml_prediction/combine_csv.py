import pandas as pd
import os

path = os.getcwd()
df_lst = []
for i in range(0, 145000, 5000):
    j = i+5000
    file_i = path + "/%s_%s"%(i, j) + "/pred_WF_newdomain_dill.csv"
    df_i = pd.read_csv(file_i)
    df_lst.append(df_i)

# Concatenate
df_combined = pd.concat(df_lst, ignore_index=True)

# Save to output file
df_combined.to_csv(path + "/pred_WF_newdomain_dill.csv", index=True)