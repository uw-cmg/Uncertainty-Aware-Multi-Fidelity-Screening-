import pandas as pd
import shutil
import os

def find_and_copy_folder_python(foldername, destination, search_root="/scratch/jmeng43/photocathod/7v1_m3gnet/smallwf"):
    """
    Python-only approach to find and copy folders
    """
    for root, dirs, files in os.walk(search_root):
        if foldername in dirs:
            source_path = os.path.join(root, foldername)
            dest_path = os.path.join(destination, foldername)
            
            try:
                shutil.copytree(source_path, dest_path, dirs_exist_ok=True)
                print(f"✓ Successfully copied: {foldername} from {source_path}")
                return True
            except Exception as e:
                print(f"✗ Error copying {foldername}: {str(e)}")
                return False
    
    print(f"✗ Folder not found: {foldername}")
    return False

# Load the data
file_path = "/scratch/jmeng43/photocathod/7v2_contcar_screen/contcar_wf_below_2.2.csv"
df = pd.read_csv(file_path)
for filename in df['folder_name']:
    find_and_copy_folder_python(filename, './')
