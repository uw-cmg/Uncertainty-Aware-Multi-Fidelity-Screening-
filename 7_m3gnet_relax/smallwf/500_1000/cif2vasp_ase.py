import math
import sys
import os
import numpy as np
from ase.io import read, write
from ase import Atoms
from ase.constraints import FixAtoms

def cif_to_poscar_freeze_layers_centered(
    cif_path: str,
    poscar_path: str = "POSCAR",
    freeze_layer_fraction: float = 2/3,
    vacuum_angstrom: float = 40.0,
    shift_threshold: float = 0.5,
    layer_tol: float = 0.1
):
    # Read CIF
    try:
        atoms = read(cif_path)
    except:
        atoms = read(cif_path, format='cif')
    
    print(f"Read {len(atoms)} atoms from {cif_path}")
    # Sort atoms by z-coordinate
    positions = atoms.get_positions()
    z_coords = positions[:, 2]
    sorted_indices = np.argsort(z_coords)
    atoms = atoms[sorted_indices]
    
    # Handle periodic boundaries
    scaled_pos = atoms.get_scaled_positions()
    scaled_pos[:, 2] = scaled_pos[:, 2] % 1.0
    atoms.set_scaled_positions(scaled_pos)
    
    # Fix split slabs across periodic boundary
    z_frac = atoms.get_scaled_positions()[:, 2]
    if z_frac.max() - z_frac.min() > 0.5:
        sorted_z = np.sort(z_frac)
        gaps = np.diff(sorted_z)
        max_gap_idx = np.argmax(gaps)
        shift_point = sorted_z[max_gap_idx] + gaps[max_gap_idx] / 2
        new_scaled_pos = scaled_pos.copy()
        new_scaled_pos[:, 2] = (new_scaled_pos[:, 2] - shift_point) % 1.0
        atoms.set_scaled_positions(new_scaled_pos)
        print("Fixed slab split across periodic boundary")
    
    # Shift slab to bottom
    z_frac = atoms.get_scaled_positions()[:, 2]
    if z_frac.min() > shift_threshold:
        shift_amount = z_frac.min() - 0.01
        new_scaled_pos = atoms.get_scaled_positions()
        new_scaled_pos[:, 2] -= shift_amount
        atoms.set_scaled_positions(new_scaled_pos)
        print(f"Shifted slab down by {shift_amount:.3f}")
    
    # Calculate slab thickness
    cart_pos = atoms.get_positions()
    cart_z = cart_pos[:, 2]
    z_min, z_max = cart_z.min(), cart_z.max()
    slab_thickness = z_max - z_min
    print(f"Slab thickness: {slab_thickness:.3f} Å")
    
    # Create new cell with vacuum
    old_cell = atoms.get_cell()
    v1, v2, v3 = old_cell
    c_length = np.linalg.norm(v3)
    unit_c = v3 / c_length
    new_c_len = slab_thickness + vacuum_angstrom
    new_v3 = unit_c * new_c_len
    new_cell = np.array([v1, v2, new_v3])
    
    # Identify layers and determine which to freeze
    z_rounded = np.round(cart_z / layer_tol) * layer_tol
    unique_layers = sorted(set(z_rounded))
    nlayers = len(unique_layers)
    n_freeze_layers = max(1, math.floor(nlayers * freeze_layer_fraction))
    freeze_layers = set(unique_layers[:n_freeze_layers])
    
    print(f"Found {nlayers} layers, freezing bottom {n_freeze_layers}")
    
    # Center slab in new cell
    slab_center_current = (z_max + z_min) / 2
    new_cell_center = new_c_len / 2
    centering_offset = new_cell_center - slab_center_current
    
    # Apply centering and create new structure
    new_positions = atoms.get_positions().copy()
    new_positions[:, 2] += centering_offset
    
    new_atoms = Atoms(
        symbols=atoms.get_chemical_symbols(),
        positions=new_positions,
        cell=new_cell,
        pbc=atoms.get_pbc()
    )
    
    # Set up selective dynamics
    freeze_indices = [i for i, z in enumerate(z_rounded) if z in freeze_layers]
    if freeze_indices:
        constraint = FixAtoms(indices=freeze_indices)
        new_atoms.set_constraint(constraint)
    
    # Verify result
    final_z = new_atoms.get_positions()[:, 2]
    vacuum_below = final_z.min()
    vacuum_above = new_c_len - final_z.max()
    
    print(f"Final: vacuum below = {vacuum_below:.3f} Å, above = {vacuum_above:.3f} Å")
    print(f"Frozen: {len(freeze_indices)} atoms, Free: {len(new_atoms) - len(freeze_indices)} atoms")
    
    # Write POSCAR
    write(poscar_path, new_atoms, format='vasp', vasp5=True, direct=False)
    print(f"Wrote {poscar_path}")
    
    return new_atoms

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cif_to_poscar_layers_centered.py input.cif [output_POSCAR]")
        sys.exit(1)
    
    cif_file = sys.argv[1]
    #cif_file = '/scratch/jmeng43/photocathod/7_m3gnet_strutopt/python_m3gnet/small_wf/0_100/Cu1Na1Pt3Sr1_101_7/Cu1Na1Pt3Sr1_101_7.cif'
    poscar_file = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(cif_file), "POSCAR")
    #poscar_file = os.path.join(os.path.dirname(cif_file), "POSCAR")
    cif_to_poscar_freeze_layers_centered(cif_file, poscar_file)