# Photocathode Multi-Fidelity Screening Workflow (GNoME)

This repository contains the scripts and a demonstration dataset for the photocathode materials screening workflow. This branch of the workflow utilizes structural relaxations and predictions based on GNoME and Alexandria database.

## Detailed Screening Process Details

For a complete description of the entire multi-fidelity screening process, underlying methodologies, and scientific rationale, please refer to the attached paper manuscript: [DOI]

The document details the theoretical background behind each of the screening steps found in this repository.

## Important Notice

> [!WARNING]
> This repository is a **demo-only** version of the full screening pipeline. All large model files (`.pkl`, `.h5`) and full `.csv` datasets have been excluded to keep the repository clean. Included `.csv` files are truncated to the first 50 lines as **demo examples**.

## Pipeline Overview

1. **`0_element_screen`**: Initial screening of chemical spaces.
2. **`1_hse_bandgap_screen`**: Screening candidates based on bandgap predictors.
3. **`2_gnome_featurization`**: Calculating properties and creating representations.
4. **`3_mastml_prediction`**: Using the MAST-ML framework to generate predictions for material properties.
5. **`4_domain_screen`**: Filtering candidates by acceptable applicability domain constraints.
6. **`5_extreme_wf`**: Selecting extreme work function candidates.
7. **`6_gen_slabs`**: Generating appropriate slab geometries from bulk primitives for surface calculations.
8. **`7_m3gnet_relax`**: Utilizing M3GNet Universal Machine Learning potential to pre-relax slabs.
9. **`8_dft_validation`**: Final stage scripts to process and prepare directories for VASP DFT validations.
