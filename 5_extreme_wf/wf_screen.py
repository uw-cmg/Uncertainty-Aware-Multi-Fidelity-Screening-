import sys
import os
import pandas as pd

input_file = sys.argv[1]
folder_path = './'
#folder_path = os.path.dirname(input_file)
d1 = float(sys.argv[2])
d2 = float(sys.argv[3])

df_in = pd.read_csv(input_file)
df_out = df_in[df_in["Predicted WF"] <= d1]
df_out.to_csv(folder_path + "/WFle%.1f.csv"%d1, index=False)
df_out1 = df_in[df_in["Predicted WF"] >= d2]
df_out1.to_csv(folder_path + "/WFgt%.1f.csv"%d2, index=False)
