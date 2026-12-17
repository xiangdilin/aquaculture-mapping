# Manual Annotations

This directory contains manually delineated aquaculture pond annotations for **12 test regions across six continents**, developed as an independent evaluation dataset for the Global Aquaculture Pond Mapping project.

Each test region consists of a **1 × 1 km tile** and its corresponding polygon labels. The dataset provides a common reference for evaluating model predictions across geographically diverse aquaculture landscapes.

## Dataset Overview

| Property | Description |
|---|---|
| Number of test regions | 12 |
| Geographic coverage | 6 inhabited continents |
| Tiles per continent | 2 |
| Tile dimensions | 1 × 1 km |
| Total annotated extent | 12 km² |
| Reference year | 2020 |
| Annotation type | Vector polygons |
| Annotation software | QGIS |
| Primary application | Independent model evaluation |

## Directory Contents

Each test region contains two primary components:

- **Tile:** A polygon defining the spatial extent of the 1 × 1 km evaluation area.
- **Label:** Manually delineated polygons identifying aquaculture ponds and other relevant features within the tile.

Tile boundaries define the evaluation extent, while label polygons provide the reference geometries for comparison with model predictions.

## Geographic Coverage

The dataset includes two test regions from each inhabited continent.

| Continent | Number of Tiles |
|---|---:|
| Africa | 2 |
| Asia | 2 |
| Europe | 2 |
| North America | 2 |
| South America | 2 |
| Oceania | 2 |
| **Total** | **12** |

Test regions were selected to capture variation in:

- Coastal and inland aquaculture environments.
- Pond size, shape, density, and spatial arrangement.
- Climate, surrounding land use, and environmental conditions.
- Availability and coverage of existing aquaculture maps.
- Presence of non-aquaculture water bodies that resemble aquaculture ponds.

The 12 tiles provide geographically diverse test cases for assessing model generalization. They are a pilot sample and are not statistically representative of global aquaculture distribution.

## Annotation Methodology

### 1. Tile Selection

Candidate regions were identified using existing aquaculture datasets, satellite imagery, and relevant literature.

Within each continent, the selection aimed to capture contrasting aquaculture landscapes and include regions where existing pond maps have limited coverage.

A consistent 1 × 1 km tile extent was used across all regions to facilitate comparison.

### 2. Imagery and Temporal Verification

The target reference year for annotation was **2020**, consistent with the satellite features and training labels used in the project.

The annotation protocol uses high-resolution imagery for boundary delineation and multi-temporal imagery to verify pond presence during the reference year.

Available imagery sources include:

- Google Satellite
- Esri World Imagery
- Sentinel-2
- Historical satellite imagery

Where imagery from different dates disagrees, annotators consider seasonal drainage, pond construction, land-use changes, and potential removal before assigning a label.

### 3. Positive Labels — Aquaculture Ponds

Individual aquaculture ponds are delineated according to their visible **water-surface boundaries**, excluding surrounding dikes, embankments, roads, and other infrastructure.

The following visual characteristics support pond identification:

- Regular or engineered geometric boundaries.
- Repeated pond arrangements and spatial clustering.
- Thin embankments separating adjacent ponds.
- Aerators and water management infrastructure.
- Nearby access roads and farming facilities.
- Consistent evidence across multiple acquisition dates.

Small or isolated ponds are evaluated individually based on their surrounding context.

Plastic-covered ponds require additional verification because their appearance may resemble greenhouses or other agricultural structures.

### 4. Negative Labels — Non-Aquaculture Features

The annotation protocol considers hard negatives, which are features that visually resemble aquaculture ponds but serve other functions.

Examples include:

| Feature | Common Source of Confusion |
|---|---|
| Swimming pools | Regular geometric boundaries |
| Flooded rice paddies | Repeated rectangular water surfaces |
| Natural ponds and lakes | Similar spectral characteristics |
| Reservoirs | Artificially constrained water boundaries |
| Irrigation ponds | Similar size and shape |
| Salt pans | Organized rectangular water systems |
| Rivers and canals | Water signatures and engineered edges |

Small size or geographic isolation alone is insufficient to classify a water body as a negative example.

### 5. Uncertain Features

Ambiguous features are flagged when available imagery does not provide sufficient evidence for a definitive classification.

Potential sources of uncertainty include:

- Low-resolution or obstructed imagery.
- Seasonal changes in water coverage.
- Inconsistent imagery acquisition dates.
- Difficulty distinguishing aquaculture from other agricultural activities.
- Covered ponds with unclear water-surface boundaries.

Uncertain and unlabeled features should not automatically be interpreted as confirmed negative examples.

## Annotation Attributes

The annotation protocol defines the following attributes for documenting polygon labels.

| Field | Description |
|---|---|
| `class` | Primary feature classification |
| `certain` | Confidence in the assigned classification |
| `notes` | Additional observations and sources of uncertainty |
| `method` | Method or visual evidence used for identification |
| `subtype` | More specific feature category, such as `rice_paddy`, `reservoir`, or `covered_pond` |

Additional metadata may include the tile location, coordinate reference system (CRS), imagery sources, acquisition dates, and reference year.

## Quality Control

The annotation workflow includes the following quality control procedures:

- Cross-checking pond presence using imagery from different acquisition dates.
- Reviewing small, isolated, and covered ponds.
- Inspecting potential confusion with non-aquaculture water bodies.
- Checking polygon validity and spatial alignment.
- Clipping annotation geometries to their corresponding tile boundaries.
- Reviewing annotation disagreements and documenting unresolved cases.

The independent annotation protocol compares polygon counts, total labeled area, spatial overlap, and Intersection over Union (IoU) to identify disagreements between annotators.

## Using the Dataset

### Model Evaluation

These annotations are intended to support independent evaluation of aquaculture mapping models.

A typical evaluation workflow consists of:

1. Load the tile boundary and corresponding annotation polygons.
2. Reproject geometries to a common coordinate reference system.
3. Align the reference labels with the model prediction grid.
4. Rasterize annotation polygons at the target spatial resolution.
5. Clip predictions and reference labels to the same evaluation extent.
6. Apply the appropriate masks for uncertain or excluded areas.
7. Compute evaluation metrics for each tile.
8. Aggregate results across geographic regions.

For this project, model predictions were evaluated at **10-meter spatial resolution**.

### Evaluation Metrics

| Metric | Definition | Interpretation |
|---|---|---|
| Recall | TP / (TP + FN) | Proportion of annotated pond pixels correctly identified |
| Specificity | TN / (TN + FP) | Proportion of confirmed non-pond pixels correctly rejected |
| IoU | TP / (TP + FP + FN) | Spatial overlap between predicted and annotated pond areas |

Intersection over Union (IoU) is particularly useful for assessing whether predictions accurately capture pond extent while penalizing both missed ponds and overprediction.

### Spatial Data Leakage

These tiles are reserved for independent testing.

In the original project, a **10 km exclusion buffer** was applied around the manually annotated test tiles to reduce spatial overlap between training and evaluation data.

When using this dataset for subsequent experiments, training and validation samples should remain geographically separated from the test regions.

## Limitations

- The dataset contains a limited number of geographically distributed test sites.
- Site selection prioritizes geographic and environmental diversity and does not reflect global pond prevalence.
- Annotation accuracy depends on the spatial resolution, availability, and acquisition dates of satellite imagery.
- Some aquaculture ponds are difficult to distinguish from other managed water bodies through visual interpretation alone.
- Rasterization at 10-meter resolution may introduce boundary discrepancies, particularly for small ponds and narrow embankments.

These considerations should be taken into account when interpreting model performance and comparing results across regions.
