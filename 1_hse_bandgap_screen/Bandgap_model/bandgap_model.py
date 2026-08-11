import numpy as np
import pandas as pd
from megnet.data.crystal import CrystalGraph
from megnet.data.graph import GraphBatchDistanceConvert, GaussianDistance
from megnet.models import MEGNetModel

def run_bandgap(input_dict):
    fidelity_dict = {'pbe': 0,
                     'pbe1': 1,
                     'mbj': 2,
                     'gllb-sc': 3,
                     'hse': 4,
                     'gw': 5,
                     'exp': 6}

    TRAIN_FIDELITIES = ['pbe','pbe1','mbj', 'gllb-sc', 'hse', 'gw','exp']

    crystal_graph = CrystalGraph(bond_converter=GaussianDistance(centers=np.linspace(0, 6, 100), width=0.5), cutoff=5.0)

    model = MEGNetModel(nfeat_edge=100, nfeat_global=None, ngvocal=len(TRAIN_FIDELITIES),
                        global_embedding_dim=16,  nblocks=3, nvocal=95,
                        npass=2, graph_converter=crystal_graph, lr=1e-3)

    #model.load_weights('val_mae_00206_0.193622.hdf5')
    #model.load_weights('/scratch/jmeng43/photocathod/1_hse_bangap_screen/Bandgap_model/val_mae_00206_0.193622.hdf5')
    model.load_weights('/home/jmeng43/miniconda3/envs/py36/lib/python3.6/site-packages/Bandgap_model/val_mae_00206_0.193622.hdf5')

    # Convert the input pymatgen structure to the crystal graph object
    fidelity_list = input_dict['fidelity_list'] # PBE
    structure_list = input_dict['structure_list']

    graphs_list = list()
    comps_list = list()
    for s in structure_list:
        graph = crystal_graph.convert(s)
        graphs_list.append(graph)
        comps_list.append(s.formula)

    for fidelity, graph in zip(fidelity_list, graphs_list):
        graph['state'] = [fidelity_dict[fidelity]]

    print("Number of graphs to predict:", len(graphs_list))
    if len(graphs_list) == 0:
        raise ValueError("❌ graphs_list is empty! Check your input_dict → graph conversion.")
    g = graphs_list[0]
    for k, v in g.items():
        print(f"{k:15s} →", v.shape if hasattr(v, 'shape') else (len(v) if hasattr(v, '__len__') else type(v)))


    preds = model.predict_graphs(graphs_list, batch_size=1, pbar=False)
    preds_round = [round(p[0], 3) for p in preds]
    preds_df = pd.DataFrame({'Formula': comps_list,
                             'Fidelity level': fidelity_list,
                             'Predicted bandgap (eV)': preds_round})

    return preds_df
