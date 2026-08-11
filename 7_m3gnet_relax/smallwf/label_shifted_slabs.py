import sys
import os
import csv
import numpy as np
from pathlib import Path
from collections import Counter

def get_highest_z_element_from_cif_text(cif_file_path):
    """
    Read CIF file as text and extract the element with highest fractional z-coordinate.
    
    Args:
        cif_file_path: path to CIF file
        
    Returns:
        str: element symbol of the atom with highest z-coordinate
    """
    try:
        with open(cif_file_path, 'r') as file:
            lines = file.readlines()
        
        # Find the start of the atom site loop
        atom_data_start = -1
        for i, line in enumerate(lines):
            if '_atom_site_fract_z' in line:
                atom_data_start = i + 1
                break
        
        if atom_data_start == -1:
            raise ValueError("Could not find atom site data in CIF file")
        
        # Parse atom data
        max_z = -1
        highest_z_element = None
        
        for i in range(atom_data_start, len(lines)):
            line = lines[i].strip()
            if not line or line.startswith('#') or line.startswith('loop_') or line.startswith('_'):
                continue
            
            # Split the line into columns
            parts = line.split()
            if len(parts) < 7:  # Need at least 7 columns for element, label, mult, x, y, z, occ
                continue
            
            try:
                element = parts[0]  # First column is element
                fract_z = float(parts[5])  # 6th column is fractional z
                
                if fract_z > max_z:
                    max_z = fract_z
                    highest_z_element = element
            except (ValueError, IndexError):
                continue
        
        return highest_z_element
    
    except Exception as e:
        print(f"Error reading CIF file {cif_file_path}: {e}")
        return None

def get_highest_z_element_from_poscar_text(poscar_file_path):
    """
    Read POSCAR file as text and extract the element with highest fractional z-coordinate.
    
    Args:
        poscar_file_path: path to POSCAR file
        
    Returns:
        str: element symbol of the atom with highest z-coordinate
    """
    try:
        with open(poscar_file_path, 'r') as file:
            lines = file.readlines()
        
        # Parse POSCAR structure
        # Line 0: comment
        # Line 1: scaling factor
        # Lines 2-4: lattice vectors
        # Line 5: element symbols
        # Line 6: element counts
        # Line 7: coordinate type (Direct/Cartesian) or "Selective dynamics"
        # Line 8+: atomic coordinates
        
        elements = lines[5].split()
        element_counts = [int(x) for x in lines[6].split()]
        
        # Find where coordinates start
        coord_start = 7
        if 'selective' in lines[7].lower() or 'dynamics' in lines[7].lower():
            coord_start = 8
        
        # Check if coordinates are Direct or Cartesian
        coord_type = lines[coord_start].strip().lower()
        if coord_type.startswith('d'):  # Direct
            coord_start += 1
        elif coord_type.startswith('c'):  # Cartesian
            coord_start += 1
        
        # Parse atomic coordinates
        max_z = -1
        highest_z_element = None
        atom_index = 0
        
        for element, count in zip(elements, element_counts):
            for i in range(count):
                line_idx = coord_start + atom_index
                if line_idx >= len(lines):
                    break
                
                line = lines[line_idx].strip()
                if not line:
                    continue
                
                parts = line.split()
                if len(parts) < 3:
                    continue
                
                try:
                    fract_z = float(parts[2])  # z-coordinate is 3rd column
                    
                    if fract_z > max_z:
                        max_z = fract_z
                        highest_z_element = element
                except (ValueError, IndexError):
                    continue
                
                atom_index += 1
        
        return highest_z_element
    
    except Exception as e:
        print(f"Error reading POSCAR file {poscar_file_path}: {e}")
        return None

def compare_structures(cif_file_path, poscar_file_path):
    """
    Compare the highest z-coordinate elements from CIF and POSCAR text files.
    
    Args:
        cif_file_path: path to CIF file
        poscar_file_path: path to POSCAR file
        
    Returns:
        tuple: (is_normal, cif_element, poscar_element)
    """
    cif_top_element = get_highest_z_element_from_cif_text(cif_file_path)
    poscar_top_element = get_highest_z_element_from_poscar_text(poscar_file_path)
    
    # Compare the elements
    is_normal = (cif_top_element == poscar_top_element) if (cif_top_element is not None and poscar_top_element is not None) else False
    
    return is_normal, cif_top_element, poscar_top_element

def main():
    current_dir = Path('./')
    subdirs = [d for d in current_dir.iterdir() if d.is_dir()]
    
    results = []
    
    print(f"Found {len(subdirs)} subdirectories to process")
    
    for dir in subdirs:
        print(f"\nProcessing directory: {dir.name}")
        
        # Find CIF and POSCAR files
        cif_files = list(dir.glob('*.cif'))
        poscar_files = list(dir.glob('POSCAR*')) + list(dir.glob('poscar*'))
        
        if not cif_files:
            print(f"  No CIF files found in {dir.name}")
            continue
            
        if not poscar_files:
            print(f"  No POSCAR files found in {dir.name}")
            continue
        
        # Use the first CIF and POSCAR file found
        cif_file = cif_files[0]
        poscar_file = poscar_files[0]
        
        print(f"  Processing: {cif_file.name} and {poscar_file.name}")
        
        try:
            # Compare highest z-coordinate elements from both text files
            is_normal, cif_element, poscar_element = compare_structures(
                str(cif_file), str(poscar_file)
            )
            
            classification = "normal" if is_normal else "shifted"
            
            print(f"    CIF highest z element: {cif_element}")
            print(f"    POSCAR highest z element: {poscar_element}")
            print(f"    Classification: {classification.upper()}")
            
            results.append({
                'directory': dir.name,
                'type': classification,
                'cif_highest_z_element': cif_element,
                'poscar_highest_z_element': poscar_element,                
            })
            
        except Exception as e:
            print(f"    Error processing files in {dir.name}: {e}")
            results.append({
                'directory': dir.name,
                'type': 'error',
                'cif_highest_z_element': 'ERROR',
                'poscar_highest_z_element': 'ERROR',
            })
    
    # Save results to CSV
    output_file = 'highest_z_comparison_results.csv'
    
    if results:
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['directory', 'type', 'cif_highest_z_element', 'poscar_highest_z_element']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(results)
        
        print(f"\nResults saved to {output_file}")
        
if __name__ == "__main__":
    main()