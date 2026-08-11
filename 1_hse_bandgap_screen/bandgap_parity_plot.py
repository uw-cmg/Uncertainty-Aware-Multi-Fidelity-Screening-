import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

# Read the data into a DataFrame
df = pd.read_csv('combined_all.csv')

# Clamp negative predictions to zero
df['predict_PBE'] = df['predict_PBE'].clip(lower=0)
df['predict_HSE'] = df['predict_HSE'].clip(lower=0)

# Parity plot: Bandgap vs predict_PBE
plt.figure()
plt.scatter(df['Bandgap'], df['predict_PBE'])
min_val = min(df['Bandgap'].min(), df['predict_PBE'].min())
max_val = max(df['Bandgap'].max(), df['predict_PBE'].max())
plt.plot([0, 0.1], [0, 0.1])
plt.xlim(0, 0.1)
#plt.ylim(0, 0.1)
plt.xlabel('Bandgap (eV)')
plt.ylabel('Predicted PBE (eV)')
plt.title('Parity Plot: Bandgap vs Predicted PBE')
plt.tight_layout()
plt.savefig('DFTPBE_vs_MLPBE.jpg')

# Parity plot: Bandgap vs predict_HSE
plt.figure()
plt.scatter(df['Bandgap'], df['predict_HSE'])
min_val = min(df['Bandgap'].min(), df['predict_HSE'].min())
max_val = max(df['Bandgap'].max(), df['predict_HSE'].max())
plt.plot([0, 0.1], [0, 0.1])
plt.xlim(0, 0.1)
#plt.ylim(0, 0.1)
plt.xlabel('Bandgap (eV)')
plt.ylabel('Predicted HSE (eV)')
plt.title('Parity Plot: Bandgap vs Predicted HSE')
plt.tight_layout()
plt.savefig('DFTPBE_vs_MLHSE.jpg')
