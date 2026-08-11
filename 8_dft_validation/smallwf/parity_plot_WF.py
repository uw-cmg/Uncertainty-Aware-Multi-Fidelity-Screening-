import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# Read the data into pandas DataFrames
df_in = pd.read_csv('/scratch/jmeng43/photocathod/8v1_DFT/smallwf/workfunctions_match.csv')
df1 = df_in[df_in['Work_Function(eV)'] != 'None']

df1['Within_Ebar'] = df1.apply(
    lambda row: row['CONTCAR_m3gnet_WF'] - row['CONTCAR_m3gnet_Ebar'] <= row['Work_Function(eV)'] <= row['CONTCAR_m3gnet_WF'] + row['CONTCAR_m3gnet_Ebar'],
    axis=1
)

plt.figure(figsize=(6, 6))
# Plot all points with error bars
plt.errorbar(
    df1['Work_Function(eV)'], df1['CONTCAR_m3gnet_WF'], yerr=df1['CONTCAR_m3gnet_Ebar'],
    fmt='o', ecolor='gray', alpha=0.7, label='Prediction ± Ebar'
)

# Highlight points where lab WF falls within the predicted range
highlight = df1[df1['Within_Ebar']]
plt.scatter(
    highlight['Work_Function(eV)'], highlight['CONTCAR_m3gnet_WF'],
    color='red', label='DFT WF within Predicted ± Ebar', zorder=5
)
# Plot perfect parity line (y = x)
plt.plot([0, 10], [0, 10], 'r--', linewidth=2, label='Perfect Parity (y = x)')

# Formatting
plt.xlabel('DFT Work Function (eV)', fontsize=14, fontweight='bold')
plt.ylabel('ML Predicted Work Function (eV)', fontsize=14, fontweight='bold')
plt.title('DFT(PBE) Work Function vs. Predicted ± Ebar')
plt.xlim(1, 10)
plt.ylim(1, 10)
plt.grid(True, alpha=0.3)
plt.legend(fontsize=12)
plt.tight_layout()
plt.savefig('./WF_compare.jpg', dpi=100)

total_points = len(df1)
within_ebar_points = df1['Within_Ebar'].sum()
percentage_within = (within_ebar_points / total_points) * 100
print('within error range %.2f'%percentage_within)
