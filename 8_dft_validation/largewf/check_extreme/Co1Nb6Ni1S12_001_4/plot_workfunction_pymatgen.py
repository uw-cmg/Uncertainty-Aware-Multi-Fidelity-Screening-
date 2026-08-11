from pymatgen.analysis.surface_analysis import WorkFunctionAnalyzer
import matplotlib.pyplot as plt

poscar_filename = './POSCAR'
locpot_filename = './LOCPOT'
outcar_filename = './OUTCAR'
WFA = WorkFunctionAnalyzer.from_files(poscar_filename, locpot_filename, outcar_filename, shift=0, blength=3.5)
fig = WFA.get_locpot_along_slab_plot(label_energies=True, plt=plt, label_fontsize=12)
fig.tight_layout()
fig.savefig('./fig_pymatgen.png')