from wfrfmodel import WFRFModel
from pymatgen.core import Structure
from pymatgen.io.cif import CifWriter
import numpy as np
import pandas as pd
import sys
import os
from pathlib import Path
import glob

WFModel = WFRFModel()

def find_structure_files(base_dir="."):
    structure_files = []
    # Get all subdirectories
    for root, dirs, files in os.walk(base_dir):
        # Skip the base directory itself
        if root == base_dir:
            continue
            
        folder_name = os.path.basename(root)
        
        # Look for CIF files
        cif_files = glob.glob(os.path.join(root, "*.cif"))
        for cif_file in cif_files:
            structure_files.append((folder_name, "CIF", cif_file))
        
        # Look for POSCAR
        poscar_path = os.path.join(root, "POSCAR")
        if os.path.exists(poscar_path):
            structure_files.append((folder_name, "POSCAR", poscar_path))
        
        # Look for CONTCAR_m3gnet
        contcar_path = os.path.join(root, "CONTCAR_m3gnet")
        if os.path.exists(contcar_path):
            structure_files.append((folder_name, "CONTCAR_m3gnet", contcar_path))
    
    return structure_files

def predict_work_function(structure_file):
    try:
        struct = Structure.from_file(structure_file)
        features, mlWF = WFModel.predict_work_function_from_slab(struct, 0.4)
        return features, mlWF
    except Exception as e:
        error_msg = f"Error processing {structure_file}: {str(e)}"
        print(error_msg)
        return None, None

def main():
    structure_files = find_structure_files()
  
    if not structure_files:
        print("No structure files found in subdirectories.")
        sys.exit(1)
    
    print(f"Found {len(structure_files)} structure files to process.")
    
    # Process each structure file
    results = []
    
    for i, (folder_name, file_type, file_path) in enumerate(structure_files, 1):
      
        features, mlWF = predict_work_function(file_path)
        
        # Create result record
        result = {
            'folder_name': folder_name,
            'file_type': file_type,
            'file_path': file_path,
            'work_function': mlWF if mlWF is not None else 'N/A',
        }
        
        # Add features if available
        if features is not None:
            if isinstance(features, (list, np.ndarray)):
                # If features is an array, add as a single column
                result['features'] = str(features.tolist()) if hasattr(features, 'tolist') else str(features)
            elif isinstance(features, dict):
                # If features is a dict, add each feature as a separate column
                for key, value in features.items():
                    result[f'feature_{key}'] = value
        else:
            result['features'] = 'N/A'
        
        results.append(result)
        
    # Save results to CSV
    if results:
        df = pd.DataFrame(results)
        output_file = "work_function_predictions_batch.csv"
        df.to_csv(output_file, index=False)
        print(f"\n{'='*50}")
        print(f"Results saved to {output_file}")
                
if __name__ == "__main__":
    main()