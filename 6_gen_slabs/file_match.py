import pandas as pd
import sys
import os
import shutil

# 1) Read input CSV
if len(sys.argv) < 2:
    print("Usage: python script.py <input_csv>", file=sys.stderr)
    sys.exit(1)

file_name = sys.argv[1]
folder_path = os.path.dirname(os.path.abspath(file_name))
df = pd.read_csv(file_name)

# 2) Ensure target directory exists
target_dir = os.path.join(folder_path, 'targeted_candidate')
os.makedirs(target_dir, exist_ok=True)

for idx, row in df.iterrows():
    cif_filename = '%s_%s_%s.cif'%(row['Composition'], row['Miller_indice'], row['term_num'])
    src = os.path.join(folder_path, cif_filename)
    
    if os.path.exists(src):
        shutil.move(src, target_dir)
    else:
        print(f"[Warning] File not found: {src}", file=sys.stderr)
