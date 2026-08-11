import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import sys
import os
import textwrap
# Read the CSV file

file_path = sys.argv[1] # Replace with your actual CSV file path
folder_path = os.path.dirname(file_path)
df = pd.read_csv(file_path)
col = 'y_pred'
low_df = df[df[col] < 2].sort_values(by='y_pred').reset_index(drop=True)
high_df = df[df[col] > 10].sort_values(by='y_pred').reset_index(drop=True)


num_bins = 10
bins = np.linspace(1, 2, num_bins + 1)
plt.figure(figsize=(8, 6))
plt.hist(low_df['y_pred'], bins=bins, color='red', edgecolor='black', alpha=0.5, label='MAST-ML')
plt.hist(low_df['AFM_ML_WF'], bins=bins, color='blue', edgecolor='black', alpha=0.5, label='Schindler-model')
plt.xlabel('ML Predicted Work Function (eV)')
plt.ylabel('Data Count')
plt.legend()
plt.tight_layout()
plt.savefig(folder_path + '/MASTML_hist_compare_low_wf.png')

x=low_df.index
y=low_df['Predicted WF']
x_labels = []
for i, row in low_df.iterrows():
    label = f"{row['Composition']}{row['Miller_indice']}"
    x_labels.append(label)
num_labels = len(x_labels)
fig_width = max(8, num_labels * 0.3)  # scale figure width
fig, ax = plt.subplots(figsize=(fig_width, 6))
ax.scatter(x, low_df['AFM_ML_WF'], color='blue', label='AFM_ML_WF')
ax.errorbar(x, y, yerr=low_df['Ebar'], fmt='o', color='red', capsize=3, alpha=0.7, label='MAST-ML')
ax.set_xticks(range(len(low_df)))
ax.set_xticklabels(x_labels, rotation=60, ha='right', fontsize=8)
ax.set_ylabel("Predicted Work Function (eV)")
ax.legend()
plt.tight_layout()
plt.savefig(folder_path + '/wf_le_2.png', dpi=150)

num_bins = 20
bins = np.linspace(10, 12, num_bins + 1)
plt.figure(figsize=(8, 6))
plt.hist(high_df['y_pred'], bins=bins, color='red', edgecolor='black', alpha=0.5, label='MAST-ML')
plt.hist(high_df['AFM_ML_WF'], bins=bins, color='blue', edgecolor='black', alpha=0.5, label='Schindler-model')
plt.xlabel('ML Predicted Work Function (eV)')
plt.ylabel('Data Count')
plt.legend()
plt.tight_layout()
plt.savefig(folder_path + '/MASTML_hist_compare_high_wf.png')

x=high_df.index
y=high_df['Predicted WF']
x_labels = []
for i, row in high_df.iterrows():
    label = f"{row['Composition']}{row['Miller_indice']}"
    x_labels.append(label)
num_labels = len(x_labels)
fig_width = max(8, num_labels * 0.3)  # scale figure width
fig, ax = plt.subplots(figsize=(fig_width, 6))
ax.scatter(x, high_df['AFM_ML_WF'], color='blue', label='AFM_ML_WF')
ax.errorbar(x, y, yerr=high_df['Ebar'], fmt='o', color='red', capsize=3, alpha=0.7, label='MAST-ML')
ax.set_xticklabels(x_labels, rotation=60, ha='right', fontsize=8)
ax.xaxis.set_major_locator(plt.FixedLocator(range(len(x_labels))))
ax.set_ylabel("Predicted Work Function (eV)")
ax.legend()
plt.tight_layout()
plt.savefig(folder_path + '/wf_grt_10.png', dpi=150)