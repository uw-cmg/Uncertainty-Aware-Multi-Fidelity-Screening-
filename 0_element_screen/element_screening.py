import pandas as pd
import sys 
import os
import ast

file_name = "/home/jmeng43/gdm_materials_discovery/gnome_data/stable_materials_summary.csv"

df = pd.read_csv(file_name)

radioactive_elements = [
    "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf",
    "Es", "Fm", "Md", "No", "Lr",
    "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds", "Rg", "Cn",
    "Nh", "Fl", "Mc", "Lv", "Ts", "Og",
    "Tc", "Pm", "Po", "At", "Rn", "Fr", "Ra"
]

def contains_radioactive(element_entry):
    for el in ast.literal_eval(element_entry):
        if el in radioactive_elements:  
            return True
    return False

df_filtered = df[~df['Elements'].apply(contains_radioactive)]
df_filtered.to_csv("gmd_stable_noradio.csv", index=False)
