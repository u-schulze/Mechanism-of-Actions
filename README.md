# Mechanism of Action Prediction from Cell Imaging

Predicting the mechanism of action (MOA) of chemical compounds from fluorescence microscopy images of treated cells, using both classical image features and pretrained CNN representations.

## Dataset

[BBBC021](https://bbbc.broadinstitute.org/BBBC021) from the Broad Bioimage Benchmark Collection.

MCF-7 breast cancer cells were treated with 113 compounds at multiple concentrations for 24 hours. Cells were stained for three targets: DNA (DAPI), F-actin (phalloidin), and B-tubulin (anti-tubulin). A subset of 103 compound-concentrations (38 compounds) has been annotated with one of 12 mechanisms of action.

## Setup

```bash
pip install -r requirements.txt
```

## Data download

Run the download script to fetch metadata and all plates that contain MOA-labelled images:

```bash
python download_data.py
```

This downloads only the plates needed for the analysis (~15-20 GB). To remove unlabelled images and free disk space:

```bash
python cleanup_data.py          # preview
python cleanup_data.py --delete  # delete
```

## Project structure

```
├── README.md
├── requirements.txt
├── download_data.py                       # Download only relevant plates
├── cleanup_data.py                        # Remove unlabelled images
├── 01_explore_data.ipynb                  # Dataset exploration and visualisation
├── 02_feature_extraction_cnn.ipynb        # ResNet18 feature extraction
├── 02b_feature_extraction_classical.ipynb # Classical features + batch correction
├── 03_umap_visualisation.ipynb            # UMAP comparison of feature sets
├── 04_classification.ipynb                # MOA classification with leave-one-compound-out CV
├── data/                                  # Downloaded images and extracted features
└── figures/                               # Generated plots
```

## Notebooks

### 01: Explore data

Loads the metadata, summarises the dataset structure, and displays example fluorescence images for each MOA class. Also visualises compound structures from SMILES strings using RDKit.

### 02: CNN feature extraction

Extracts 512-dimensional feature vectors from each image using a ResNet18 pretrained on ImageNet. The three fluorescence channels are mapped to the RGB input channels. Despite never seeing microscopy data during training, the CNN captures useful spatial features. Includes a PCA sanity check and visualisation of intermediate feature maps.

### 02b: Classical feature extraction

Extracts 51 hand-crafted features per image: intensity statistics (mean, std, percentiles, skewness, kurtosis), GLCM texture features (contrast, correlation, energy, homogeneity), and pairwise channel correlations. Includes discovery and correction of a plate-level batch effect using per-plate DMSO normalisation. Compares classical and CNN feature spaces via PCA.

### 03: UMAP visualisation

Non-linear dimensionality reduction comparing classical and CNN features side by side. Classical features produce tighter clusters while CNN features show more continuous structure. Includes a sensitivity analysis for the `n_neighbors` parameter.

### 04: Classification

MOA classification using leave-one-compound-out cross validation. This is the correct evaluation protocol for this dataset: the model must predict the mechanism of a compound it has never seen, not just a new image of a known compound. Compares three feature sets (classical, CNN, combined) with logistic regression and random forest classifiers. Reports per-image and per-compound (majority vote) accuracy, confusion matrices, and per-class F1 scores.

## Key findings

1. **Pretrained CNN features** extract useful representations from fluorescence microscopy despite being trained on natural images. They are robust to plate-level batch effects.

2. **Classical features** capture strong phenotypes well but are sensitive to batch effects. Per-plate DMSO normalisation removes this artefact.

3. **Batch awareness matters.** Colouring PCA plots by plate revealed a clear plate effect in the classical features that was absent from CNN features.

4. **Evaluation protocol matters.** Leave-one-compound-out cross validation is essential. A naive image-level split would overestimate accuracy due to compound-level correlations.

## Evaluation note

MOA classification uses leave-one-compound-out cross validation as specified by the BBBC021 dataset authors. In each fold, all images from one compound are held out. The model is trained on the remaining compounds and tested on the held-out compound. Per-compound predictions are made by majority vote across all images of that compound.
