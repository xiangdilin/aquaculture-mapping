# Toward Global Aquaculture Mapping: Progress and Challenges

**Stanford University | ICME Xplore (CME 290) | Autumn 2026**

Iris Li, Dakota Lin, Astoria Li  
Research Mentors: Alex Wiebe, Sebastian Heilpern

📄 [Full Project Report](./report.pdf)

## Overview

Where are aquaculture ponds located, and how much land do they occupy?

Aquaculture plays an important role in global food security, yet national production statistics reveal little about its geographic footprint. Existing aquaculture maps vary in spatial resolution, geographic coverage, and definitions of what constitutes a pond, making it difficult to compare regions or track changes over time.

This project explores whether satellite imagery and machine learning can be used to consistently identify aquaculture ponds across diverse geographic regions, including areas where existing maps are unavailable.

We developed a geospatial machine learning pipeline that integrates four published aquaculture datasets, extracts satellite-derived features, trains pixel-level classifiers, and evaluates their generalization against independently annotated sites across six continents.

The project focuses on three research questions:

- How can we combine existing aquaculture maps with inconsistent coverage and labeling criteria?
- How well do satellite-derived features and geospatial embeddings generalize to unseen regions?
- What limits the accuracy of pixel-level aquaculture mapping?

## Table of Contents

- [Repository Structure](#repository-structure)
- [Workflow](#workflow)
- [Data](#data)
- [Methodology](#methodology)
- [Selected Results](#selected-results)
- [Key Findings](#key-findings)
- [Tools & Technologies](#tools--technologies)
- [Future Work](#future-work)
- [Acknowledgments](#acknowledgments)

## Repository Structure

| Directory | Description |
|---|---|
| [`data_processing/`](./data_processing/) | Source data preprocessing, spatial alignment, and rasterization |
| [`label_fusion/`](./label_fusion/) | Coverage-aware label harmonization and voting strategies |
| [`feature_extraction/`](./feature_extraction/) | Sentinel-1/2 feature engineering and AlphaEarth embedding extraction |
| [`sampling/`](./sampling/) | Training sample generation, negative sampling, and spatial data splitting |
| [`models/`](./models/) | Random Forest and LightGBM training, validation, and inference |
| [`evaluation/`](./evaluation/) | Performance metrics, regional generalization, and independent test evaluation |
| [`manual_annotations/`](./manual_annotations/) | Manually delineated pond polygons and annotation methodology |
| [`visualization/`](./visualization/) | Prediction maps, geographic comparisons, and experimental figures |
| [`report.pdf`](./report.pdf) | Full research report, methodology, experiments, and references |

## Workflow

```mermaid
flowchart TD
    A[Published Aquaculture Maps] --> B[Spatial Alignment & Label Fusion]
    B --> C[Training Sample Generation]
    D[Sentinel-1 & Sentinel-2] --> E[Feature Engineering]
    F[AlphaEarth Foundations] --> G[Geospatial Embeddings]
    E --> H[Feature Extraction at Sample Locations]
    G --> H
    C --> H
    H --> I[Spatial Train-Validation Split]
    I --> J[Random Forest]
    I --> K[LightGBM]
    J --> L[Model Evaluation]
    K --> L
    M[Independent Manual Annotations] --> L
    L --> N[Prediction Maps & Error Analysis]
```

## Data

### Aquaculture Label Sources

We harmonized four published datasets onto a common 10-meter grid using 2020 as the reference year.

| Dataset | Geographic Coverage | Description |
|---|---|---|
| Wang et al. (2022) | Global | Aquaculture pond clusters |
| Jiang et al. (2024) | Coastal China and Southeast Asia | Historical aquaculture pond distribution |
| Chen et al. (2026) | China | Individual artificial ponds |
| Clark University CGA (2024) | 17 tropical countries | Coastal aquaculture and habitat mapping |

Our label fusion approach accounts for differences in geographic coverage by recording which sources cover each pixel and calculating the proportion of available sources identifying it as a pond.

### Satellite Imagery and Auxiliary Data

| Data Source | Application |
|---|---|
| Sentinel-1 | Radar backscatter and seasonal variation |
| Sentinel-2 | Multispectral imagery and spectral indices |
| Google AlphaEarth Foundations | 64-dimensional geospatial embeddings |
| HydroLAKES | Lake and reservoir negative samples |
| Global River Widths from Landsat (GRWL) | River and tidal river negative samples |

### Independent Evaluation Dataset

We manually delineated aquaculture ponds in **12 individual 1 × 1 km tiles across six continents**, covering both inland and coastal aquaculture systems.

The annotations serve as an independent reference for evaluating model predictions beyond existing published maps. A 10 km exclusion buffer was applied around each test site to prevent spatial leakage during training.

## Methodology

### 1. Label Harmonization

Existing aquaculture datasets differ in spatial resolution, geographic coverage, and labeling criteria. Some include pond embankments, while others identify only the water surface. Missing labels may also reflect gaps in geographic coverage.

To address these differences, we developed a coverage-aware label fusion approach that:

- Aligns source datasets to a common spatial grid.
- Records the geographic coverage of each source.
- Aggregates pond votes among available sources.
- Separates majority agreements, ties, minority votes, and boundary pixels.
- Evaluates how alternative labeling decisions affect downstream predictions.

### 2. Feature Representations

We compared multiple feature configurations to investigate how different representations of satellite observations affect classification performance.

- **Engineered features:** Quarterly Sentinel-1 and Sentinel-2 observations, spectral indices, slope, and water frequency, totaling 49 features.
- **Imagery-only features:** Engineered features excluding ancillary environmental variables.
- **AlphaEarth embeddings:** 64-dimensional learned representations of annual multisensor observations.
- **Combined features:** AlphaEarth embeddings supplemented with engineered features.

### 3. Model Training

We trained two binary classifiers to estimate the probability of each pixel belonging to an aquaculture pond.

- Random Forest
- LightGBM

Classification thresholds were selected by maximizing F1 scores on pooled out-of-fold predictions.

Additional experiments examined the effects of label selection, geographic coordinates, feature combinations, and targeted negative sampling.

### 4. Evaluation Framework

To account for spatial autocorrelation and geographic distribution shifts, we evaluated model performance at multiple scales.

| Evaluation | Purpose |
|---|---|
| 5-Fold Spatial Cross-Validation | Performance on spatially separated blocks |
| Held-out Development Set | Performance under realistic pond prevalence |
| Leave-One-Region-Out (LORO) | Generalization to unseen geographic regions |
| Independent Manual Evaluation | Agreement with manually delineated pond boundaries |

Evaluation metrics include precision, recall, specificity, F1 score, PR-AUC, and Intersection over Union (IoU).

## Selected Results

### Model Comparison

Performance using AlphaEarth embeddings under the same labeling and spatial splitting configuration.

| Metric | Random Forest | LightGBM |
|---|---:|---:|
| Spatial CV F1 | 0.9300 | **0.9335** |
| Development F1 | 0.9509 | **0.9525** |
| LORO F1 | **0.8749** | 0.8644 |
| Mean IoU on Manual Tiles | **0.43** | 0.41 |

LightGBM achieved slightly higher spatial cross-validation and development scores, while Random Forest generalized better to held-out regions and independently annotated sites.

### Negative Sampling Experiment

In Rondônia, Brazil, introducing additional river negative samples into LightGBM training produced the following trade-off.

| Metric | Baseline | With River Negatives |
|---|---:|---:|
| River and Reservoir Specificity | 0.75 | **0.95** |
| Pond Recall | **0.67** | 0.38 |

Although additional negative samples reduced false positives in natural water bodies, they also increased the number of missed aquaculture ponds.

## Key Findings

- **Label quality matters.** Only 44% of the area identified as aquaculture by at least one published source received a majority pond vote.
- **Geographic generalization remains challenging.** Performance declined when entire regions were excluded from training.
- **High validation scores can obscure mapping errors.** Models achieved F1 scores of approximately 0.93 in spatial cross-validation while averaging below 0.45 IoU against independent manual annotations.
- **Classifier choice had a relatively small impact.** Random Forest and LightGBM produced broadly similar results across evaluation settings.
- **Spatial context is essential.** Individual pond pixels often resemble other water bodies. Pond geometry, embankments, neighboring ponds, and surrounding infrastructure provide additional information that pixel-level classifiers cannot directly capture.

## Tools & Technologies

| Category | Technologies |
|---|---|
| Programming | Python |
| Machine Learning | scikit-learn, LightGBM |
| Remote Sensing | Google Earth Engine, Sentinel-1, Sentinel-2 |
| Geospatial Embeddings | Google AlphaEarth Foundations |
| GIS & Annotation | QGIS |
| Computing | Stanford FarmShare, Google Colab |

## Future Work

- Explore patch-based semantic segmentation models such as U-Net to incorporate spatial context.
- Improve label quality and negative sampling strategies.
- Expand independent evaluation across additional geographic regions.
- Extend the 2020 mapping framework to multiple years to monitor pond expansion and abandonment.
- Integrate pond area estimates with regional aquaculture production records to study land-use efficiency and environmental impacts.
- Investigate the relationship between aquaculture expansion, mangrove loss, and watershed changes.

## Acknowledgments

This project was conducted through Stanford University's ICME Xplore program in collaboration with researchers at the Stanford Doerr School of Sustainability.

We thank our mentors, Alex Wiebe and Sebastian Heilpern, for their research guidance, domain expertise, and support in accessing aquaculture datasets.

For detailed methodology, additional experiments, and complete references, please see the [full project report](./report.pdf).
