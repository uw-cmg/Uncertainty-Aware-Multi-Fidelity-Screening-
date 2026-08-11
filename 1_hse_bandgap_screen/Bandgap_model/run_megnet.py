import os
import pickle
#from megnet.callbacks import ReduceLRUponNan, ManualStop
from megnet.callbacks import ManualStop
from megnet.data.crystal import CrystalGraph
from megnet.data.graph import GraphBatchDistanceConvert, GaussianDistance
from megnet.models import MEGNetModel
from sklearn.model_selection import train_test_split
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

ALL_FIDELITIES = ['pbe','pbe1','mbj', 'gllb-sc', 'hse','gw','exp']
TRAIN_FIDELITIES= ['pbe','pbe1','mbj', 'gllb-sc', 'hse', 'gw','exp']
VAL_FIDELITIES = ['mbj','gllb-sc', 'hse', 'gw','exp']
TEST_FIDELITIES= ['pbe','pbe1','mbj', 'gllb-sc', 'hse', 'gw','exp']

EPOCHS = 500
SEED = 11742

with open('final_graphs.pickle', 'rb') as f:
    final_graphs = pickle.load(f)
with open('final_targets.pickle', 'rb') as f:
    final_targets = pickle.load(f)

crystal_graph = CrystalGraph(
        bond_converter=GaussianDistance(centers=np.linspace(0, 6, 100),
                                        width=0.5),
        cutoff=5.0)
model = MEGNetModel(nfeat_edge=100, nfeat_global=None, ngvocal=len(TRAIN_FIDELITIES),
                    global_embedding_dim=16,  nblocks=3, nvocal=95,
                    npass=2, graph_converter=crystal_graph, lr=1e-3)

##  train:val:test = 8:1:1
indexs = list(final_targets.keys())
train_ids = indexs

fidelity_list = [i.split('_')[1] for i in indexs]

#train_val_ids, test_ids = train_test_split(indexs, stratify=fidelity_list,
#                                           test_size=0.1, random_state=SEED)
#fidelity_list = [i.split('_')[1] for i in train_val_ids]
#train_ids, val_ids = train_test_split(train_val_ids, stratify=fidelity_list,
#                                      test_size=0.1/0.9, random_state=SEED)

##  remove pbe from validation
#val_ids = [i for i in val_ids if not i.endswith('pbe')]

#print("Train, val and test data sizes are ", len(train_ids), len(val_ids), len(test_ids))

## Get the train, val and test graph-target pairs
def get_graphs_targets(ids, final_graphs):
    """
    Get graphs and targets list from the ids

    Args:
        ids (List): list of ids

    Returns:
        list of graphs and list of target values
    """
    ids = [i for i in ids if i in final_graphs]
    return [final_graphs[i] for i in ids], [final_targets[i] for i in ids]

train_graphs, train_targets = get_graphs_targets(train_ids, final_graphs)
#val_graphs, val_targets = get_graphs_targets(val_ids, final_graphs)
#test_graphs, test_targets = get_graphs_targets(test_ids, final_graphs)

#callbacks = [ReduceLRUponNan(patience=500), ManualStop()]
callbacks = [ManualStop()]
dirname = os.getcwd()

# Load the latest model weights
#model.load_weights('val_mae_00136_0.200482.hdf5')
#model.load_weights('val_mae_00062_0.194778.hdf5')
#model.load_weights('val_mae_00206_0.193622.hdf5')

#model.train_from_graphs(train_graphs, train_targets, val_graphs, val_targets,
#                        epochs=EPOCHS, verbose=2, initial_epoch=0, callbacks=callbacks,
#                        dirname=dirname)

model.train_from_graphs(train_graphs, train_targets,
                        epochs=EPOCHS, verbose=2, initial_epoch=0, callbacks=callbacks,
                        dirname=dirname)

preds = model.predict_graphs(train_graphs)
mae = mean_absolute_error(preds, train_targets)
rmse = np.sqrt(mean_squared_error(preds, train_targets))
print('Full-fit MAE, RMSE', mae, rmse)

