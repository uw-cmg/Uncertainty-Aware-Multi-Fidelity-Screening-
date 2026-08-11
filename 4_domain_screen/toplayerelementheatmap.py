import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import ast
from collections import Counter
import numpy as np
import sys
import os

# === Load and Parse Data ===
file_path = sys.argv[1] # Replace with your actual CSV file path
folder_path = os.path.dirname(file_path)

df = pd.read_csv(file_path)
df['Elements'] = [s.split('-') if '-' in s else [s] for s in df['term_species']]

element_list = [elem for sublist in df['Elements'] for elem in sublist]
element_counts = Counter(element_list)

# === Periodic Table Layout with (Symbol, Atomic Number) ===
periodic_layout = [
    [('H', 1),  None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, ('He', 2)],
    [('Li', 3), ('Be', 4), None, None, None, None, None, None, None, None, None, None, ('B', 5), ('C', 6), ('N', 7), ('O', 8), ('F', 9), ('Ne', 10)],
    [('Na', 11), ('Mg', 12), None, None, None, None, None, None, None, None, None, None, ('Al', 13), ('Si', 14), ('P', 15), ('S', 16), ('Cl', 17), ('Ar', 18)],
    [('K', 19), ('Ca', 20), ('Sc', 21), ('Ti', 22), ('V', 23), ('Cr', 24), ('Mn', 25), ('Fe', 26), ('Co', 27), ('Ni', 28), ('Cu', 29), ('Zn', 30),
     ('Ga', 31), ('Ge', 32), ('As', 33), ('Se', 34), ('Br', 35), ('Kr', 36)],
    [('Rb', 37), ('Sr', 38), ('Y', 39), ('Zr', 40), ('Nb', 41), ('Mo', 42), ('Tc', 43), ('Ru', 44), ('Rh', 45), ('Pd', 46), ('Ag', 47), ('Cd', 48),
     ('In', 49), ('Sn', 50), ('Sb', 51), ('Te', 52), ('I', 53), ('Xe', 54)],
    [('Cs', 55), ('Ba', 56), None, ('Hf', 72), ('Ta', 73), ('W', 74), ('Re', 75), ('Os', 76), ('Ir', 77), ('Pt', 78), ('Au', 79), ('Hg', 80),
     ('Tl', 81), ('Pb', 82), ('Bi', 83), ('Po', 84), ('At', 85), ('Rn', 86)],
    [('Fr', 87), ('Ra', 88), ('Rf', 104), ('Db', 105), ('Sg', 106), ('Bh', 107), ('Hs', 108), ('Mt', 109), ('Ds', 110), ('Rg', 111),
     ('Cn', 112), ('Nh', 113), ('Fl', 114), ('Mc', 115), ('Lv', 116), ('Ts', 117), ('Og', 118)],
    [None, None, ('La', 57), ('Ce', 58), ('Pr', 59), ('Nd', 60), ('Pm', 61), ('Sm', 62), ('Eu', 63), ('Gd', 64), ('Tb', 65), ('Dy', 66), ('Ho', 67), ('Er', 68),
     ('Tm', 69), ('Yb', 70), ('Lu', 71), None, None],
    [None, None, ('Ac', 89), ('Th', 90), ('Pa', 91), ('U', 92), ('Np', 93), ('Pu', 94), ('Am', 95), ('Cm', 96), ('Bk', 97), ('Cf', 98), ('Es', 99), ('Fm', 100),
     ('Md', 101), ('No', 102), ('Lr', 103), None, None],
]

# === Generate Data ===
n_rows = len(periodic_layout)
n_cols = max(len(row) for row in periodic_layout)

freq_matrix = np.full((n_rows, n_cols), np.nan)
symbol_matrix = [['' for _ in range(n_cols)] for _ in range(n_rows)]
atomic_matrix = [[None for _ in range(n_cols)] for _ in range(n_rows)]
zero_mask = np.full((n_rows, n_cols), False)

for i, row in enumerate(periodic_layout):
    for j, cell in enumerate(row):
        if cell is not None:
            symbol, atomic_number = cell
            freq = element_counts.get(symbol, 0)
            freq_matrix[i, j] = freq
            symbol_matrix[i][j] = symbol
            atomic_matrix[i][j] = atomic_number
            if freq == 0:
                zero_mask[i, j] = True

# === Plot ===
plt.figure(figsize=(18, 10))
# Default heatmap with NaN masking
data_min = np.nanmin(freq_matrix)
#data_max = np.nanmax(freq_matrix)
data_max = 28666 # gnome database maximum frequency of Si
# Option 1: Use a subset of the plasma colormap (0.1 to 0.9 to avoid extremes)
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

plasma = plt.cm.get_cmap('plasma')
colors = plasma(np.linspace(0, 1, 256))  # Use middle 80% of colormap
# Modify colors for saturation and transparency
modified_colors = []
for color in colors:
    # Convert to HSV to adjust saturation
    hsv = mcolors.rgb_to_hsv(color[:3])
    hsv[1] = hsv[1] * 0.7  # Reduce saturation to 70% of original
    rgb = mcolors.hsv_to_rgb(hsv)
    # Add transparency (alpha channel) - set to 0.9 for slight transparency
    modified_colors.append([rgb[0], rgb[1], rgb[2], 0.9])

custom_plasma = LinearSegmentedColormap.from_list('custom_plasma', modified_colors)

ax = sns.heatmap(
    freq_matrix,
    cmap=custom_plasma,  # Custom plasma avoiding dark extremes
    linewidths=0.5,
    cbar_kws={'label': 'Element Frequency', 'shrink': 0.6, 'pad': 0.01},
    mask=np.isnan(freq_matrix),
    annot=False,
    xticklabels=False,
    yticklabels=False,
    vmin=data_min,  # You can adjust these values to control color mapping
    vmax=data_max   # Higher vmax will make colors lighter, lower vmin will make them darker
)

# Increase colorbar label font size
cbar = ax.collections[0].colorbar
cbar.ax.tick_params(labelsize=16)
cbar.set_label('Element Frequency', fontsize=20, weight='bold')

# Overlay grey patches for zero-frequency elements
for i in range(n_rows):
    for j in range(n_cols):
        if zero_mask[i, j]:
            ax.add_patch(plt.Rectangle((j, i), 1, 1, fill=True, color='lightgrey', ec='black', lw=0.5))

# Add text: atomic number, symbol, and frequency
for i in range(n_rows):
    for j in range(n_cols):
        if not np.isnan(freq_matrix[i, j]):
            symbol = symbol_matrix[i][j]
            atomic = atomic_matrix[i][j]
            freq = int(freq_matrix[i, j])
            
            # Symbol - center
            ax.text(j + 0.5, i + 0.5, symbol, ha='center', va='center', 
                   fontsize=20, weight='bold', color='black')
            
            # Atomic number - top-left with white background
            ax.text(j + 0.1, i + 0.1, str(atomic), ha='left', va='top', 
                   fontsize=13, color='black', 
                   bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8, edgecolor='none'))
            
            # Frequency - bottom-center with white background
            freq_color = 'black'  # Always black text since we have white background
            ax.text(j + 0.5, i + 0.9, str(freq), ha='center', va='bottom', 
                   fontsize=12, color=freq_color,
                   bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8, edgecolor='none'))

# Title and layout
#plt.title('Periodic Table with Atomic Number, Symbol, and Frequency\n(Grey = Unused Elements)', fontsize=16)
plt.tight_layout()

plt.savefig(folder_path + '/TopLayerElementHeatMap.png')
