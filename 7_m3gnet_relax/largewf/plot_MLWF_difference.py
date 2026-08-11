import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data
file_path = "./work_function_predictions_batch_all_large_wf.csv"
df = pd.read_csv(file_path)

# Pivot the data to have file_type as columns for each folder_name
pivot_df = df.pivot_table(index='folder_name', columns='file_type', values='work_function')

# Drop entries that don't have all three file types
pivot_df = pivot_df.dropna(subset=['CIF', 'POSCAR', 'CONTCAR_m3gnet'])

# Calculate differences
pivot_df['POSCAR - CIF'] = pivot_df['POSCAR'] - pivot_df['CIF']
pivot_df['CONTCAR_m3gnet - POSCAR'] = pivot_df['CONTCAR_m3gnet'] - pivot_df['POSCAR']

# Basic statistics
stats_df = pivot_df[['POSCAR - CIF', 'CONTCAR_m3gnet - POSCAR']].describe().T
print(stats_df)
# Plotting
fig, axs = plt.subplots(2, 1, figsize=(6, 8))
xlim = (-1.2, 1.2)

sns.histplot(pivot_df['POSCAR - CIF'], bins=30, kde=True, ax=axs[0], color='skyblue')
axs[0].set_title('Difference: POSCAR - CIF')
axs[0].set_xlabel('Work Function Difference (eV)')
axs[0].set_xlim(xlim)

sns.histplot(pivot_df['CONTCAR_m3gnet - POSCAR'], bins=30, kde=True, ax=axs[1], color='salmon')
axs[1].set_title('Difference: CONTCAR_m3gnet - POSCAR')
axs[1].set_xlabel('Work Function Difference (eV)')
axs[1].set_xlim(xlim)

plt.tight_layout()
plt.savefig('MLWF_difference.jpg', dpi=200)

plt.figure(figsize=(6, 6))
plt.scatter(pivot_df['POSCAR'], pivot_df['CONTCAR_m3gnet'], alpha=0.7, edgecolors='k', label='Data points')
plt.plot([0, 10], [0, 10], 'r--', label='y = x (parity line)')

plt.xlabel('perfect surface')
plt.ylabel('relaxed surface')
plt.legend()
plt.grid(True)
plt.axis('equal')
plt.tight_layout()
plt.savefig('./parity_plot.jpg', dpi=100)


