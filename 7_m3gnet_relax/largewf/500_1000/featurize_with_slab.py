import time
from wfrfmodel import WFRFModel
from pymatgen.core import Structure
from pymatgen.io.cif import CifWriter
from sys import argv
import numpy as np
import pandas as pd
import ast 
import sys 

start_point = int(sys.argv[1])
end_point = int(sys.argv[2])
data = pd.read_csv('/home/mengjun/gnome_featurization/6v1_gen_slabs/largewf/WFgt5.5.csv')
data = data[start_point:end_point]
WFModel = WFRFModel()
for idx, row in data.iterrows():
    mp_index = row['Composition']
    struct = Structure.from_file('/home/mengjun/gnome_featurization/gnome_data/by_composition/%s.CIF'%mp_index)
    millier_indices = ast.literal_eval(row['Miller_indice'])
    #print(mp_index, millier_indices)
    slabs = WFModel.generate_slabs_from_bulk(struct, millier_indices, 0.4)
    slab = slabs[int(row['term_num'])]
    cif_writer = CifWriter(slab)
    #cif_writer.write_file("%s_%s_%s.cif"%(row['Composition'], row['Miller_indice'], row['term_num']))
    cif_writer.write_file("%s_%s%s%s_%d.cif"%(row['Composition'], millier_indices[0], millier_indices[1], millier_indices[2], int(row['term_num'])))
