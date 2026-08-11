import pandas as pd
from mastml.mastml import Mastml
from mastml.datasets import LocalDatasets
import os
import sys
from pathlib import Path
import dill
import joblib
import numpy as np

start_num = sys.argv[1]
end_num = sys.argv[2]
file_name = str(start_num) + "_" + str(end_num)
SAVEPATH = '/scratch/jmeng43/photocathod/3v1_mastml_prediction/' + file_name
mastml_instance = Mastml(savepath=SAVEPATH)
savepath = mastml_instance.get_savepath

target1 = 'AFM_ML_WF'
extra_columns1 = ['bulk_index','Composition','Elements','Bandgap','Miller_indice','term_num','term_species','AFM_ML_WF']
d_test = LocalDatasets(file_path='/scratch/jmeng43/photocathod/2v1_gnome_featurization/data/%s.csv'%file_name, target=target1, extra_columns=extra_columns1, testdata_columns=None, as_frame=True)
# Load the data with the load_data() method
data_test = d_test.load_data()
X_test = data_test['X']
X_test_extra = data_test['X_extra']

target = 'WF'
extra_columns = ['mpid', 'miller_index', 'term', 'surface_elements', 'surface_elements_string', 'cleavage_energy', 'energy', 'bulk_energy', 'Fermi', 'convergence_parameters', 'nsites', 'nterm', 'thickness_n', 'thickness_A', 'area', 'sym', 'sym_vac', 'features', 'mlWF']
d = LocalDatasets(file_path='/scratch/jmeng43/photocathod/ML_training_data/WF-CE_database_58332_features_clean_expand.xlsx',
                  target=target,
                  extra_columns=extra_columns,
                  group_column='mpid',
                  testdata_columns=None,
                  as_frame=True)
# Load the data with the load_data() method
data_dict = d.load_data()
# Let's assign each data object to its respective name
X_train = data_dict['X']
y_train = data_dict['y']

path_fullfit = "/scratch/jmeng43/photocathod/ML_training_data/MASTML_codes/DOA/WF/AFMparameter/result/RandomForestRegressor_NoSplit_SklearnPreprocessor_NoSelect_2025_05_07_16_56_02"
model_path = os.path.join(path_fullfit, 'RandomForestRegressor.pkl')
preprocessor_path = os.path.join(path_fullfit, 'StandardScaler.pkl')
domain_path = list(map(str, Path(path_fullfit).rglob('model.dill')))[0]

X_test = X_test
def get_preds_ebars_domains(df_test, preprocessor_path, model_path):
    scaler = joblib.load(preprocessor_path)
    model = joblib.load(model_path)
    recal_params = pd.read_csv('./recal_dict.csv')

    features = df_test.columns.tolist()
    df_test = df_test[features]
    X = scaler.transform(df_test)

    # Make predictions
    preds = model.predict(X)

    # Get ebars and recalibrate them
    errs_list = list()
    a = recal_params['a'][0]
    b = recal_params['b'][0]
    for i, x in X.iterrows():
        preds_list = list()
        for pred in model.model.estimators_:
            preds_list.append(pred.predict(np.array(x).reshape(1, -1))[0])
        errs_list.append(np.std(preds_list))
    ebars = a * np.array(errs_list) + b 

    # Get domains
    with open(domain_path, 'rb') as f:
        model_domain = dill.load(f)

    domains = model_domain.predict(X)

    return preds, ebars, domains


preds, ebars, domains = get_preds_ebars_domains(
                          df_test = X_test,
                          preprocessor_path = preprocessor_path,
                          model_path=model_path
                          )
pred_dict = {'Predicted WF': preds, 'Ebar': ebars}
for d in domains.columns.tolist():
    pred_dict[d] = domains[d]

pred_df = pd.DataFrame(pred_dict)

df_combined = pd.concat([X_test_extra, pred_df], axis=1) 
df_combined.to_csv(SAVEPATH + "/pred_WF_newdomain_dill.csv", index=False)
