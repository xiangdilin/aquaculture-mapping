# Toward Global Aquaculture Mapping: Progress and Challenges

**Stanford University | ICME Xplore | Autumn 2026**

**Authors:** Iris Li, Dakota Lin, Astoria Li  
**Research Mentors:** Alex Wiebe, Sebastian Heilpern

## Overview

Where are aquaculture ponds located, and how much land do they occupy?

Aquaculture plays an increasingly important role in global food security, yet our understanding of its geographic footprint remains limited. National production statistics tell us how much seafood is produced, but provide little information about where production takes place or how it affects surrounding ecosystems.

Existing aquaculture maps vary considerably in geographic coverage, spatial resolution, and even the definition of a pond. These inconsistencies make it difficult to compare aquaculture activity across regions or track changes over time.

In this project, we developed and evaluated a machine learning pipeline for mapping aquaculture ponds at 10-meter resolution using satellite imagery. We combined four published aquaculture datasets, compared multiple feature representations and classifiers, and independently evaluated predictions across six continents.

## Project Highlights

- Harmonized four published aquaculture datasets into a common 2020 reference framework.
- Compared engineered Sentinel-1/2 features with 64-dimensional Google AlphaEarth embeddings.
- Trained and evaluated Random Forest and LightGBM classifiers using spatial cross-validation and leave-one-region-out evaluation.
- Created an independent evaluation dataset of 12 manually annotated sites across six continents.
- Investigated how label disagreement, geographic distribution, and negative sampling affect model generalization.

## Data Sources

### Aquaculture Labels

We combined four published datasets with complementary geographic coverage.

| Dataset | Geographic Coverage | Description |
|---|---|---|
| Wang et al. (2022) | Global | Aquaculture pond clusters |
| Jiang et al. (2024) | Coastal China and Southeast Asia | Historical aquaculture pond distribution |
| Chen et al. (2026) | China | Individual artificial ponds |
| Clark University CGA (2024) | 17 tropical countries | Coastal aquaculture and habitat mapping |

All datasets were aligned to a common 10-meter grid using 2020 as the reference year.

### Satellite Imagery and Environmental Data

| Data Source | Purpose |
|---|---|
| Sentinel-1 | Radar backscatter and seasonal variation |
| Sentinel-2 | Multispectral reflectance and spectral indices |
| Google AlphaEarth Foundations | 64-dimensional geospatial embeddings |
| HydroLAKES | Lake and reservoir negative samples |
| Global River Widths from Landsat (GRWL) | River and tidal river negative samples |

## Methodology

### 1. Label Harmonization

Combining existing maps introduces several challenges. Some datasets include pond embankments, while others identify only the water surface. A location missing from one dataset may also fall outside its geographic coverage.

To address these differences, we developed a coverage-aware label fusion approach that:

- Aligns source datasets to a common spatial grid.
- Records which datasets cover each pixel.
- Aggregates pond votes among available sources.
- Separates majority agreements, ties, minority votes, and boundary pixels.
- Evaluates how alternative labeling decisions affect downstream predictions.

Among the 83,857 km² identified as aquaculture by at least one source, only 44% received a majority pond vote, highlighting the extent of disagreement across existing maps.

### 2. Feature Engineering

We explored two main approaches to representing satellite observations.

**Engineered Features**

- Quarterly Sentinel-1 radar observations.
- Quarterly Sentinel-2 spectral bands and indices.
- Environmental variables including slope and water frequency.
- A full feature set containing 49 variables, alongside an imagery-only variant.

**AlphaEarth Embeddings**

- 64-dimensional learned representations for each pixel.
- Annual multisensor observations from 2020.
- Evaluation of their ability to generalize across geographically distinct regions.

We also experimented with combining engineered features and AlphaEarth embeddings.

### 3. Model Training

We trained two tree-based classifiers for binary pixel-level classification:

- **Random Forest**
- **LightGBM**

Both models predict the probability that a given pixel belongs to an aquaculture pond.

Classification thresholds were selected by maximizing F1 scores on out-of-fold predictions. We also conducted experiments with additional river and reservoir negative samples to investigate false positives in natural water bodies.

### 4. Spatial Validation

Neighboring pixels often share similar environmental and spectral characteristics. Random pixel-level splitting can therefore lead to overly optimistic performance estimates.

We evaluated model performance at multiple geographic scales.

| Evaluation Method | Objective |
|---|---|
| 5-Fold Spatial Cross-Validation | Measure performance on spatially separated blocks |
| Held-out Development Set | Evaluate predictions under realistic pond prevalence |
| Leave-One-Region-Out (LORO) | Assess generalization to unseen geographic regions |
| Independent Manual Evaluation | Measure agreement with human-annotated pond boundaries |

### 5. Independent Test Set

We manually annotated **12 tiles of 1 × 1 km each**, with two sites on each inhabited continent.

The test sites represent a range of aquaculture environments, including coastal pond systems, inland farms, and regions with limited existing map coverage.

Annotations were created using QGIS and satellite imagery. A 10 km exclusion buffer around each test site was applied to reduce spatial leakage during training.

We evaluated predictions using:

- **Recall** — How much of the annotated pond area was identified?
- **Specificity** — How effectively did the model reject non-pond areas?
- **Intersection over Union (IoU)** — How closely did predicted pond boundaries overlap with manual annotations?

## Results

### Model Comparison

The following results compare Random Forest and LightGBM using the same AlphaEarth features, training labels, and spatial splits.

| Evaluation Metric | Random Forest | LightGBM |
|---|---:|---:|
| Spatial CV F1 | 0.9300 | **0.9335** |
| Development F1 | 0.9509 | **0.9525** |
| Leave-One-Region-Out F1 | **0.8749** | 0.8644 |
| Mean IoU on 12 Manual Tiles | **0.43** | 0.41 |

LightGBM slightly outperformed Random Forest in spatial cross-validation and on the development set. Random Forest performed better when evaluated on entirely unseen regions and independently annotated sites.

The relatively high F1 scores against fused labels did not consistently translate into accurate pond boundaries on manually annotated imagery.

### Effect of River Negative Sampling

One recurring source of error was the classification of natural water bodies as aquaculture ponds.

We investigated whether introducing additional river negative samples could reduce these false positives.

**Case study — Rondônia, Brazil (LightGBM)**

| Metric | Baseline | With River Negatives |
|---|---:|---:|
| River and Reservoir Specificity | 0.75 | **0.95** |
| Pond Recall | **0.67** | 0.38 |

Adding river negatives substantially improved the model's ability to reject natural water bodies, but also caused it to miss more actual ponds.

This trade-off illustrates how difficult it is to distinguish different types of water bodies using individual pixel observations.

## Key Findings

### Agreement with existing maps can overestimate real-world performance

Models achieved F1 scores above 0.93 in spatial cross-validation, yet their average IoU on independently annotated sites remained below 0.45. Evaluating against labels derived from existing maps can obscure errors shared by both the training data and predictions.

### Geographic generalization remains challenging

Performance declined when entire regions were excluded from training. Differences in pond design, surrounding land use, and environmental conditions affected how well models transferred to new locations.

### More complex classifiers offered limited improvements

Random Forest and LightGBM produced broadly similar results. Neither engineered features nor AlphaEarth embeddings consistently outperformed the other across all test sites.

### Spatial context matters

At the pixel level, an aquaculture pond can look remarkably similar to a river, lake, or reservoir.

Many of the visual cues humans use to identify aquaculture ponds are spatial:

- Regular geometric boundaries.
- Repeated pond arrangements.
- Narrow embankments separating adjacent ponds.
- Nearby roads and farming infrastructure.

These characteristics are difficult to capture through independent pixel-level classification.

## Limitations

- Published aquaculture datasets contain inconsistent definitions and geographic coverage.
- Some negative samples derived from existing water datasets may contain actual aquaculture ponds.
- The 12 manually annotated sites provide an independent benchmark but cannot represent the full diversity of global aquaculture systems.
- Pixel-level classifiers have limited access to object shape and surrounding landscape context.
- The current analysis focuses on a single reference year, 2020.

## Future Work

### Spatially Aware Segmentation

Extend the pipeline to patch-based semantic segmentation models such as U-Net, allowing predictions to incorporate pond geometry, neighboring pixels, and surrounding infrastructure.

### Improved Training Labels

Refine negative sampling strategies, investigate disagreements between source datasets, and expand independent annotations to additional geographic regions.

### Multi-Year Aquaculture Mapping

Apply the mapping framework across multiple years to identify pond expansion, abandonment, and land-use change. Seasonal observations could help distinguish temporarily drained ponds from permanent changes in land use.

### Food Systems and Environmental Applications

Combine spatial pond estimates with regional production records to investigate whether increases in aquaculture production are associated with expanding pond area, higher productivity per hectare, or both.

Reliable multi-year maps could also support research on mangrove conversion, watershed impacts, and coastal resource management.

## Tech Stack

| Category | Tools & Technologies |
|---|---|
| Programming | Python |
| Machine Learning | scikit-learn, LightGBM |
| Remote Sensing | Google Earth Engine, Sentinel-1, Sentinel-2 |
| Geospatial Embeddings | Google AlphaEarth Foundations |
| GIS & Annotation | QGIS |
| Computing | Stanford FarmShare, Google Colab |

## Acknowledgments

This project was conducted as part of the **ICME Xplore (CME 290)** program at Stanford University in Autumn 2026, in collaboration with researchers at the Stanford Doerr School of Sustainability.

We thank our research mentors, **Alex Wiebe** and **Sebastian Heilpern**, for their guidance, domain expertise, and support in accessing aquaculture datasets.

## References

- Wang et al. (2022). Global aquaculture pond cluster mapping.
- Jiang et al. (2024). Historical mapping of coastal aquaculture ponds in China and Southeast Asia.
- Chen et al. (2026). Artificial pond mapping in China.
- Clark University Center for Geospatial Analytics (2024). Coastal habitat mapping.
- Brown et al. (2025). AlphaEarth Foundations.
- Messager et al. (2016). HydroLAKES.

Full bibliographic references and detailed experimental results are available in the project report.
