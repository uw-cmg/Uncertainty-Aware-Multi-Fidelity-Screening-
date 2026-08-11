import pandas as pd

df = pd.read_csv('/scratch/jmeng43/photocathod/1_element_screen/gmd_stable_noradio.csv')

mask_le = df["Bandgap"] <= 0.1
df_le     = df[mask_le]
df_other  = df[~mask_le]
df_le.to_csv("bandgap_le_01.csv",      index=False)
df_other.to_csv("bandgap_gt_01_or_nan.csv", index=False)
