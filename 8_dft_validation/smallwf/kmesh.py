import numpy as np
import os

from pymatgen.core import Lattice, Structure, Molecule
from pymatgen.io.vasp.inputs import Kpoints


def gen_kmesh(proj_dir, resolution = 0.04, mode = 'g'):
    '''
    Accuracy Levels: (1) Low: 0.08~0.05 * (2 * pi)
                     (2) Medium: 0.04~0.03 * (2 * pi)          
                     (3) Fine: 0.02-0.01 * (2 * pi)            
    0.04 * (2 * pi) is Generally Precise Enough!                
    
    Input KP-Resolved Value (unit: 2*PI/Angstrom): '
    '''
    outfile_name = 'KPOINTS'
    assert 'POSCAR'in os.listdir(proj_dir), 'POSCAR *NOT FOUND* in {}'.format(proj_dir)
    if mode[0].lower() == 'm':
        grid_type = 'Monkhorst-Pack' # standard Monkhorst-Pack
    elif mode[0].lower() == 'g':
        grid_type = 'Gamma' # gamma centered Monkhorst-Pack
    with open(os.path.join(proj_dir, 'POSCAR'), 'r') as fp:
        lines = fp.readlines()
    scaling = float(lines[1])
    lattice_vectors = np.zeros((3, 3), dtype = np.float32)
    for i in range(3):
        lattice_vectors[i] = np.array(list(map(float, lines[i + 2].split())))
    lattice_vectors *= scaling
    lattice_vectors = lattice_vectors.T  # each col represent one lattice vector
    reciprocal_lattice_vectors = np.linalg.inv(lattice_vectors) * np.pi * 2 # each row represent one reciprocal lattice vector
    print(reciprocal_lattice_vectors)
    reciprocal_lattice_vectors_norms = np.linalg.norm(reciprocal_lattice_vectors, axis=1)
    kmesh_vecs = np.round(reciprocal_lattice_vectors_norms / resolution).astype(int)
    for i in range(len(kmesh_vecs)):
        if kmesh_vecs[i] == 0:
            kmesh_vecs[i] = 1
    with open(os.path.join(proj_dir, outfile_name), 'w') as fp:
        fp.write('kpoints resolution : {:.3f}\n'.format(resolution))
        fp.write('0\n')
        fp.write(grid_type + '\n')
        fp.write('{:10d}{:10d}{:10d}\n'.format(kmesh_vecs[0], kmesh_vecs[1], kmesh_vecs[2]))
        fp.write('{:10d}{:10d}{:10d}\n'.format(0, 0, 0))
    return


def automatic_density(structure, kppa, force_gamma=False):
    """
    Returns an automatic Kpoint object based on a structure and a kpoint
    density. Uses Gamma centered meshes for hexagonal cells and
    Monkhorst-Pack grids otherwise.
    Algorithm:
        Uses a simple approach scaling the number of divisions along each
        reciprocal lattice vector proportional to its length.
    Args:
        structure (Structure): Input structure
        kppa (int): Grid density
        force_gamma (bool): Force a gamma centered mesh (default is to
            use gamma only for hexagonal cells or odd meshes)
    Returns:
        Kpoints
    """
    if np.fabs((np.floor(kppa ** (1 / 3) + 0.5)) ** 3 - kppa) < 1:
        kppa += kppa * 0.01
    latt = structure.lattice
    lengths = latt.abc
    ngrid = kppa / structure.num_sites
    mult = (ngrid * lengths[0] * lengths[1] * lengths[2]) ** (1 / 3)
    num_div = [int(np.floor(max(mult / l, 1))) for l in lengths]
    is_hexagonal = latt.is_hexagonal()
    has_odd = any([i % 2 == 1 for i in num_div])
    if has_odd or is_hexagonal or force_gamma:
        style = Kpoints.supported_modes.Gamma
    else:
        style = Kpoints.supported_modes.Monkhorst
    return num_div


def automatic_density_by_vol(structure, kppvol, force_gamma=False):
    """
    Returns an automatic Kpoint object based on a structure and a kpoint
    density per inverse Angstrom^3 of reciprocal cell.
    Algorithm:
        Same as automatic_density()
    Args:
        structure (Structure): Input structure
        kppvol (int): Grid density per Angstrom^(-3) of reciprocal cell
        force_gamma (bool): Force a gamma centered mesh
    Returns:
        Kpoints
    """
    vol = structure.lattice.reciprocal_lattice.volume
    kppa = kppvol * vol * structure.num_sites
    return automatic_density(structure, kppa, force_gamma=force_gamma)

if __name__ == "__main__":
    proj_dir = './'

    resolution  = 0.04 * np.pi * 2  # this is the resolution of unit 2 * PI / Angstrom
    gen_kmesh(proj_dir, resolution)

    density = (1.0 / resolution) ** 3  # this is the density of scale 
    structure = Structure.from_file(os.path.join(proj_dir, 'POSCAR'))
    # kpoints = Kpoints.automatic_density_by_vol(structure, 1000000)
    kpoints = automatic_density_by_vol(structure, density)
    print(kpoints)
    print('end')
