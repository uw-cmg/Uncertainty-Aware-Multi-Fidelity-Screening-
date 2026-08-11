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

# Plot distribution with error bars
#plt.figure(figsize=(8, 6))
#plt.errorbar(x=range(len(df)), y=df['y_pred'], yerr=df['y_err'], fmt='o', ecolor='gray', capsize=3, alpha=0.7)
# plot hist

num_bins = 24*5
bins = np.linspace(0, 12, num_bins + 1)
plt.figure(figsize=(8, 6))
plt.hist(df['y_pred'], bins=bins, color='red', edgecolor='black', alpha=0.5, label='MAST-ML')
plt.hist(df['AFM_ML_WF'], bins=bins, color='blue', edgecolor='black', alpha=0.5, label='Schindler-model')

plt.xlabel('ML Predicted Work Function (eV)')
plt.ylabel('Data Count')
plt.legend()
plt.tight_layout()
plt.savefig(folder_path + '/MASTML_hist_compare.png')

# plot domain 
domain_cols = df.columns[-3:]  # last 3 domain prediction columns
fig, axes = plt.subplots(1, 3, figsize=(10, 5), sharey=True)
for i, col in enumerate(domain_cols):
    counts = df[col].value_counts()
    bars = axes[i].bar(counts.index,
                       counts.values,
                       color=['green' if x == 'ID' else 'red' for x in counts.index])
    # Add count labels on top of bars
    for bar in bars:
        height = bar.get_height()
        axes[i].text(bar.get_x() + bar.get_width() / 2,
                     height,
                     int(height),
                     ha='center',
                     va='bottom',
                     fontsize=8)
    # Wrap long column names
    wrapped_col = "\n".join(textwrap.wrap(col, width=30))
    axes[i].set_title(f'{wrapped_col}')
    axes[i].set_xlabel('Domain Classification')
    if i == 0:
        axes[i].set_ylabel('Frequency')

    
plt.tight_layout()
plt.savefig(folder_path + '/MASTML_domain.png')