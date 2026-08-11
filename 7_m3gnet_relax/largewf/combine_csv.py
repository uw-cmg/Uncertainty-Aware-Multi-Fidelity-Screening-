import pandas as pd
import os

path = os.getcwd()
df_lst = []
for i in range(0, 4500, 500):
    j = i+500
    file_i = path + "/%s_%s"%(i, j) + "/work_function_predictions_batch.csv"
    df_i = pd.read_csv(file_i, dtype={'Surface_Index': str})
    df_lst.append(df_i)

# Concatenate
df_combined = pd.concat(df_lst, ignore_index=True)

# Save to output file
df_combined.to_csv(path + "/work_function_predictions_batch_all_large_wf.csv", index=False)
