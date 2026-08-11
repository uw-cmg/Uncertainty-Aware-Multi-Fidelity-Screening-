#!/usr/bin/env python3
"""
Simplified M3GNet structure optimization with selective dynamics support
Uses M3GNet's built-in relaxer with ASE constraints
"""

import numpy as np
import warnings
import os
from pymatgen.core import Structure
from pymatgen.io.vasp.inputs import Poscar
from pymatgen.io.ase import AseAtomsAdaptor
from ase.constraints import FixAtoms
from m3gnet.models import Relaxer

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
warnings.filterwarnings('ignore')

def read_poscar_with_selective_dynamics(poscar_file):
    """Read POSCAR and extract selective dynamics"""
    poscar = Poscar.from_file(poscar_file)
    structure = poscar.structure
    
    # Try to get selective dynamics
    selective_dynamics = getattr(poscar, 'selective_dynamics', None)
    
    # If not found, try manual parsing
    if selective_dynamics is None:
        try:
            with open(poscar_file, 'r') as f:
                lines = f.readlines()
            
            selective_line = -1
            for i, line in enumerate(lines):
                if line.strip().lower().startswith('s'):
                    selective_line = i
                    break
            
            if selective_line != -1:
                # Find coordinate section
                coord_start = selective_line + 2  # Skip selective and direct/cartesian
                selective_dynamics = []
                
                for i in range(coord_start, min(coord_start + len(structure), len(lines))):
                    parts = lines[i].strip().split()
                    if len(parts) >= 6:
                        flags = [p.upper() == 'T' for p in parts[3:6]]
                        selective_dynamics.append(flags)
                
                if len(selective_dynamics) != len(structure):
                    selective_dynamics = None
        except:
            selective_dynamics = None
    
    return structure, selective_dynamics

def get_fixed_atoms_indices(selective_dynamics):
    """Get indices of atoms that should be fixed (F F F)"""
    if selective_dynamics is None:
        return []
    
    fixed_indices = []
    for i, flags in enumerate(selective_dynamics):
        if not any(flags):  # All False means F F F - completely fixed
            fixed_indices.append(i)
    
    return fixed_indices

def relax_with_m3gnet(poscar_file="POSCAR", output_file="CONTCAR_relaxed", 
                      fmax=0.1, steps=1000, verbose=True):
    """
    Relax structure using M3GNet with selective dynamics constraints
    """
    print(f"Reading structure from {poscar_file}")
    
    # Read structure and selective dynamics
    structure, selective_dynamics = read_poscar_with_selective_dynamics(poscar_file)
    print(f"Structure contains {len(structure)} atoms")
    
    # Get fixed atom indices
    fixed_indices = get_fixed_atoms_indices(selective_dynamics)
    
    if fixed_indices:
        print(f"Fixed atoms (indices): {fixed_indices}")
        print(f"Number of fixed atoms: {len(fixed_indices)}")
    else:
        print("No atoms are fixed - all will be relaxed")
    
    # Initialize M3GNet relaxer
    print("Initializing M3GNet relaxer...")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            relaxer = Relaxer()
        print("M3GNet relaxer initialized successfully")
    except Exception as e:
        print(f"Error initializing relaxer: {e}")
        return None
    
    # Convert to ASE atoms for constraint handling
    adaptor = AseAtomsAdaptor()
    atoms = adaptor.get_atoms(structure)
    
    # Apply constraints if needed
    if fixed_indices:
        constraint = FixAtoms(indices=fixed_indices)
        atoms.set_constraint(constraint)
        print(f"Applied FixAtoms constraint to {len(fixed_indices)} atoms")
    
    # Perform relaxation
    print("Starting structure relaxation...")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            
            # Set up calculator
            atoms.calc = relaxer.calculator
            
            # Use ASE optimizer for better control
            from ase.optimize import BFGS
            optimizer = BFGS(atoms, logfile='optimization.log' if verbose else None)
            
            if verbose:
                print(f"Running optimization: fmax={fmax}, max_steps={steps}")
            
            optimizer.run(fmax=fmax, steps=steps)
            
            # Get results
            energy = atoms.get_potential_energy()
            forces = atoms.get_forces()
            max_force = np.max(np.linalg.norm(forces, axis=1))
            
            print(f"\nOptimization completed!")
            print(f"Final energy: {energy:.6f} eV")
            print(f"Max force: {max_force:.6f} eV/Å")
            print(f"Converged: {max_force < fmax}")
            
    except Exception as e:
        print(f"Error during relaxation: {e}")
        return None
    
    # Convert back to pymatgen and save
    try:
        final_structure = adaptor.get_structure(atoms)
        
        # Create POSCAR with original selective dynamics
        final_poscar = Poscar(final_structure)
        if selective_dynamics is not None:
            final_poscar.selective_dynamics = selective_dynamics
        
        final_poscar.write_file(output_file)
        print(f"Relaxed structure saved to {output_file}")
        
        return {
            'structure': final_structure,
            'energy': energy,
            'forces': forces,
            'max_force': max_force,
            'converged': max_force < fmax
        }
        
    except Exception as e:
        print(f"Error saving results: {e}")
        return None

def main():
    """Main execution"""
    print("M3GNet Structure Relaxation with Selective Dynamics")
    print("=" * 50)
    
    try:
        result = relax_with_m3gnet(
            poscar_file="POSCAR",
            output_file="CONTCAR_m3gnet",
            fmax=0.05,
            steps=500,
            verbose=True
        )
        
        if result:
            print("\n" + "=" * 50)
            print("RELAXATION SUMMARY")
            print("=" * 50)
            print(f"Final energy: {result['energy']:.6f} eV")
            print(f"Max force: {result['max_force']:.6f} eV/Å")
            print(f"Converged: {result['converged']}")
        else:
            print("Relaxation failed!")
            
    except FileNotFoundError:
        print("Error: POSCAR file not found")
        print("Please ensure POSCAR exists in the current directory")
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("\nTroubleshooting:")
        print("1. Install M3GNet: pip install m3gnet")
        print("2. Update packages: pip install --upgrade m3gnet pymatgen ase")
        print("3. Check POSCAR format")

if __name__ == "__main__":
    main()