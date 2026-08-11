import sys
from pathlib import Path

potcar_labels_dict = {
    "Li": "Li_sv", "Na": "Na_pv", "K": "K_sv", "Cs": "Cs_sv", "Rb": "Rb_sv",
    "Be": "Be_sv", "Mg": "Mg_pv", "Ca": "Ca_sv", "Sr": "Sr_sv", "Ba": "Ba_sv",
    "Sc": "Sc_sv", "Y": "Y_sv", "Ti": "Ti_sv", "Zr": "Zr_sv", "Hf": "Hf_pv",
    "V": "V_sv", "Nb": "Nb_pv", "Ta": "Ta_pv", "Cr": "Cr_pv", "Mo": "Mo_pv",
    "W": "W_pv", "Mn": "Mn_pv", "Tc": "Tc_pv", "Re": "Re_pv", "Fe": "Fe_pv",
    "Co": "Co", "Ni": "Ni_pv", "Cu": "Cu_pv", "Zn": "Zn", "Ru": "Ru_pv",
    "Rh": "Rh_pv", "Pd": "Pd", "Ag": "Ag", "Cd": "Cd", "Hg": "Hg",
    "Au": "Au", "Ir": "Ir", "Pt": "Pt", "Os": "Os_pv", "Ga": "Ga_d",
    "Ge": "Ge_d", "Al": "Al", "As": "As", "Se": "Se", "In": "In_d",
    "Sn": "Sn_d", "Tl": "Tl_d", "Pb": "Pb_d", "Bi": "Bi_d", "Po": "Po",
    "At": "At_d", "La": "La", "Ce": "Ce", "Pr": "Pr_3", "Nd": "Nd_3",
    "Pm": "Pm_3", "Sm": "Sm_3", "Eu": "Eu", "Gd": "Gd_3", "Tb": "Tb_3",
    "Dy": "Dy_3", "Ho": "Ho_3", "Er": "Er_3", "Tm": "Tm_3", "Yb": "Yb",
    "Lu": "Lu_3", "B": "B", "C": "C", "N": "N", "F": "F",
    "Cl": "Cl", "I": "I", "Br": "Br", "O": "O", "H": "H",
    "P": "P", "Sb": "Sb", "Si": "Si", "S": "S", "Te": "Te"
}

def read_elements_from_poscar(poscar_path: Path):
    lines = poscar_path.read_text().splitlines()
    if len(lines) < 6:
        raise ValueError(f"{poscar_path} is too short to be a valid POSCAR")
    elems = lines[5].split()
    if any(tok.isdigit() for tok in elems):
        raise ValueError("POSCAR line 6 does not look like element symbols")
    return elems

def main():
    cwd = Path.cwd()
    poscar = cwd / "POSCAR"
    if not poscar.exists():
        print("Error: POSCAR not found in current directory.", file=sys.stderr)
        sys.exit(1)

    try:
        elements = read_elements_from_poscar(poscar)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    ggapbe_dir = Path.home() / "GGAPBE"
    out_pot = cwd / "POTCAR"
    with out_pot.open("w") as fout:
        for el in elements:
            if el not in potcar_labels_dict:
                print(f"Error: No POTCAR label for element '{el}' in dictionary.", file=sys.stderr)
                sys.exit(1)
            label = potcar_labels_dict[el]
            potcar_path = ggapbe_dir / label / "POTCAR"
            if not potcar_path.exists():
                print(f"Error: {potcar_path} not found.", file=sys.stderr)
                sys.exit(1)
            fout.write(potcar_path.read_text())

    print(f"✅  Successfully wrote concatenated POTCAR → {out_pot}")

if __name__ == "__main__":
    main()


