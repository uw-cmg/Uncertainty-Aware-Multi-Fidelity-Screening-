import os
import sys
import pandas as pd
from pymatgen.io.vasp import Poscar
from pymatgen import Structure
from bandgap_model import run_bandgap

start_point = int(sys.argv[1])
end_point = int(sys.argv[2])
file_name = '/scratch/jmeng43/photocathod/01_gmd_bandgap_screen/bandgap_le_01.csv'
data = pd.read_csv(file_name)

cols = ['bulk_index', 'Composition', 'MaterialId','Reduced Formula','Elements', 'Bandgap', 'Crystal System','predict_PBE', 'predict_HSE']
data_write = pd.DataFrame(columns=cols)
data_write.iloc[0:0].to_csv("./%d_%d.csv"%(start_point, end_point), index=False, header=True)
#data_write.iloc[0:0].to_csv(file_name.rstrip(".csv") + "_HSEle01.csv", index=False, header=True)
data_out = pd.DataFrame(columns=cols)
data_out_index = 0
data = data[start_point:end_point]
for idx, row in data.iterrows():
    mp_index = row['Composition']
    struct = Structure.from_file('/home/jmeng43/gdm_materials_discovery/gnome_data/by_composition/%s.CIF'%mp_index)
    input_dict = {'structure_list': [struct, struct], 'fidelity_list': ['pbe', 'hse']}
    preds = run_bandgap(input_dict)
    pbe_wf = preds.loc[0, "Predicted bandgap (eV)"]
    hse_wf = preds.loc[1, "Predicted bandgap (eV)"]
    data_out.loc[data_out_index, "bulk_index"] = row["Unnamed: 0"]
    data_out.loc[data_out_index, "Composition"] = mp_index
    data_out.loc[data_out_index, "MaterialId"] = row["MaterialId"]
    data_out.loc[data_out_index, "Reduced Formula"] = row["Reduced Formula"]  
    data_out.loc[data_out_index, "Elements"] = row["Elements"]
    data_out.loc[data_out_index, "Bandgap"] = row["Bandgap"]
    data_out.loc[data_out_index, "Crystal System"] = row["Crystal System"]
    data_out.loc[data_out_index, 'predict_PBE'] = round(pbe_wf, 5)
    data_out.loc[data_out_index, 'predict_HSE'] = round(hse_wf, 5)
    data_out_index += 1
    
    try: 
        data_out.to_csv("./%d_%d.csv"%(start_point, end_point), mode='a', index=False, header=False)
        #data_out.to_csv(file_name.rstrip(".csv") + "_HSEle01.csv", mode='a', index=False, header=False)
        data_out = pd.DataFrame()
    except Exception as e:
        print('Appending data gone wrong: ', mp_index,"  ",e)

    
    
