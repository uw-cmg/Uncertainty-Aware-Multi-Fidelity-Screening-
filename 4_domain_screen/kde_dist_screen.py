import sys
import os
import pandas as pd

input_file = sys.argv[1]
folder_path = './'
#folder_path = os.path.dirname(input_file)
d = float(sys.argv[2])
df_in = pd.read_csv(input_file)
df_out = df_in[df_in["d_pred"] <= d]
df_out.to_csv(folder_path + "/d%.2f.csv"%d, index=False)
df_out1 = df_in[df_in["d_pred"] > d]
df_out1.to_csv(folder_path + "/gtd%.2f.csv"%d, index=False)
