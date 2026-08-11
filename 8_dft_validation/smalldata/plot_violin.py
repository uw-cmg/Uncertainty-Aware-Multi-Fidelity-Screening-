# Generate two separate figures:
# (1) Residual Distribution with Coverage (violin shape centered at 0)
# (2) Parity with Typical ±Ebar Band
#
# Uses ./workfunctions_match.csv if present; otherwise synthetic demo.

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

CSV = "./workfunctions_match.csv"

def load_data():
    if os.path.exists(CSV):
        df = pd.read_csv(CSV)
        df["Work_Function(eV)"] = pd.to_numeric(df["Work_Function(eV)"], errors="coerce")
        df["CONTCAR_m3gnet_WF"] = pd.to_numeric(df["CONTCAR_m3gnet_WF"], errors="coerce")
        df["CONTCAR_m3gnet_Ebar"] = pd.to_numeric(df["CONTCAR_m3gnet_Ebar"], errors="coerce")
        df = df.dropna(subset=["Work_Function(eV)", "CONTCAR_m3gnet_WF", "CONTCAR_m3gnet_Ebar"]).copy()
        return df, True
    else:
        rng = np.random.default_rng(0)
        n = 300
        pred = rng.uniform(1.6, 2.6, n)
        dft = pred + rng.normal(0.0, 0.08, n)
        ebar = np.clip(rng.normal(0.18, 0.05, n), 0.06, 0.35)
        df = pd.DataFrame(
            {"Work_Function(eV)": dft, "CONTCAR_m3gnet_WF": pred, "CONTCAR_m3gnet_Ebar": ebar}
        )
        return df, False

def residual_violin(df, outfile="./residual_violin.png"):
    dft = df["Work_Function(eV)"].to_numpy()
    pred = df["CONTCAR_m3gnet_WF"].to_numpy()
    ebar = df["CONTCAR_m3gnet_Ebar"].to_numpy()

    residual = dft - pred
    coverage = float(np.mean(np.abs(residual) <= ebar))

    fig, ax = plt.subplots(figsize=(5.5, 5))
    vp = ax.violinplot([residual], positions=[0], showmeans=True, showextrema=False, widths=0.6)
    med_ebar = float(np.median(ebar))
    ax.fill_between([-0.5, 0.5], -med_ebar, med_ebar, alpha=0.15)
    ax.axhline(0, linestyle="--", linewidth=1)
    ax.set_xlim(-0.6, 0.6)
    ax.set_xticks([0])
    ax.set_xticklabels(["Residual (DFT − Pred)"])
    ax.set_ylabel("Residual (eV)")
    ax.set_title("Residual Distribution with Coverage")
    ax.text(0.0, ax.get_ylim()[1]*0.9, f"Coverage = {coverage*100:.1f}%", ha="center", va="top")
    plt.tight_layout()
    fig.savefig(outfile, dpi=150)
    plt.show()
    return outfile, coverage

def parity_with_band(df, nbins=12, outfile="./parity_band.png"):
    dft = df["Work_Function(eV)"].to_numpy()
    pred = df["CONTCAR_m3gnet_WF"].to_numpy()
    ebar = df["CONTCAR_m3gnet_Ebar"].to_numpy()

    residual = dft - pred
    coverage = float(np.mean(np.abs(residual) <= ebar))

    xmin, xmax = float(np.min(pred)), float(np.max(pred))
    ymin, ymax = float(np.min(dft)), float(np.max(dft))
    lo, hi = min(xmin, ymin), max(xmax, ymax)
    xs = np.linspace(lo, hi, 300)

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.plot(xs, xs, linestyle="--", linewidth=1)

    edges = np.linspace(xmin, xmax, nbins + 1)
    x_centers, med_ebin = [], []
    for i in range(nbins):
        m = (pred >= edges[i]) & (pred < edges[i+1]) if i < nbins - 1 else (pred >= edges[i]) & (pred <= edges[i+1])
        if np.any(m):
            x_centers.append(0.5*(edges[i]+edges[i+1]))
            med_ebin.append(float(np.median(ebar[m])))
    if x_centers:
        x_centers = np.asarray(x_centers)
        med_ebin = np.asarray(med_ebin)
        ax.fill_between(x_centers, x_centers - med_ebin, x_centers + med_ebin, alpha=0.15, step="mid")

    ax.scatter(pred, dft, s=18, alpha=0.5)
    ax.set_xlabel("ML Predicted Work Function (eV)")
    ax.set_ylabel("DFT Work Function (eV)")
    ax.set_title("Parity with Typical ±Ebar Band")
    pad = 0.05*(hi-lo+1e-9)
    ax.set_xlim(lo-pad, hi+pad)
    ax.set_ylim(lo-pad, hi+pad)
    ax.text(0.02, 0.98, f"Coverage = {coverage*100:.1f}%", transform=ax.transAxes, ha="left", va="top")
    plt.tight_layout()
    fig.savefig(outfile, dpi=150)
    plt.show()
    return outfile, coverage

df, is_real = load_data()
residual_path, cov1 = residual_violin(df)
parity_path, cov2 = parity_with_band(df)

print("Saved:")
print(residual_path)
print(parity_path)
print(f"Coverage from residual plot: {cov1*100:.2f}%")
print(f"Coverage from parity band: {cov2*100:.2f}%")
