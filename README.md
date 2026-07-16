# 🌲 Forest Vegetation Dynamics in Söderåsen National Park

### Sentinel-2 analysis of summer vegetation change between 2019 and 2025

This project examines summer vegetation greenness in Söderåsen National Park, southern Sweden, and its surrounding landscape using Sentinel-2 satellite imagery and Python.

**Research question:** How did summer vegetation greenness change in Söderåsen National Park and its 5 km surrounding buffer between 2019 and 2025?

The analysis uses summer Sentinel-2 composites and the Normalized Difference Vegetation Index (NDVI) to identify spatial patterns of vegetation change. Conditions inside the National Park are compared with a separate 5 km surrounding buffer ring to examine whether vegetation change within the protected area differs from the surrounding landscape.

The workflow includes Sentinel-2 data acquisition, cloud masking, image preprocessing, summer compositing, NDVI calculation, spatial change analysis, and visualization.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Sentinel-2](https://img.shields.io/badge/Sentinel--2-Level--2A-green)
![Remote Sensing](https://img.shields.io/badge/Remote%20Sensing-NDVI-orange)
![GIS](https://img.shields.io/badge/GIS-Geospatial%20Analysis-brightgreen)

## 🗺️ Study Area

The study focuses on Söderåsen National Park in Skåne, southern Sweden, together with a 5 km surrounding buffer ring used as a comparison area.

The buffer was created in SWEREF 99 TM (EPSG:3006), where distances are represented in metres, allowing a true 5 km distance to be defined around the park boundary. The National Park itself is excluded from the surrounding buffer ring, creating two separate and non-overlapping zones for comparison.

![Study area](outputs/maps/study_area_map.png)

*Study area showing Söderåsen National Park and the surrounding 5 km buffer ring.*

## 🛰️ Data & Main Processing Choices

- **Study-area boundary:** Official Swedish National Parks data from Naturvårdsverket, filtered to Söderåsen National Park.
- **Satellite data:** Sentinel-2 Level-2A imagery from the Copernicus Data Space Ecosystem.
- **Study periods:** 1 June–31 August in 2019 and 2025, with scene-level cloud cover ≤ 60%.
- **Spectral bands:** B04 (Red) and B08 (Near Infrared) at 10 m resolution for NDVI calculation.
- **Cloud and surface masking:** Sentinel-2 Scene Classification Layer (SCL). Only vegetation and not-vegetated pixels were retained; clouds, cloud shadows, cirrus, snow, water, missing data and other unsuitable classes were excluded.
- **SCL resampling:** The 20 m SCL layer was resampled to the 10 m analysis grid using nearest-neighbour resampling to preserve its categorical classes.
- **Summer composites:** Median composites were created separately for 2019 and 2025 from all valid summer observations.
- **Coordinate reference system:** SWEREF 99 TM (EPSG:3006), used for spatial analysis, the 5 km buffer and area calculations.

More detailed information is available in [`docs/data_sources.md`](docs/data_sources.md) and [`docs/methodology.md`](docs/methodology.md).

## ⚙️ Workflow

The analysis is organised as a reproducible six-step Python workflow:

1. **Prepare study area** — retrieve the Söderåsen National Park boundary and create the 5 km surrounding buffer ring.
2. **Query Sentinel-2 imagery** — search the Copernicus Data Space catalogue for suitable summer 2019 and 2025 Sentinel-2 Level-2A scenes.
3. **Download Sentinel-2 assets** — retrieve the required B04, B08 and SCL bands for the selected scenes.
4. **Create summer composites** — apply the SCL mask, resample where required, clip to the study area and create median summer composites for each year.
5. **Calculate NDVI** — calculate NDVI for 2019 and 2025 from the Red and Near Infrared composites.
6. **Analyse vegetation change** — calculate pixel-level NDVI difference, compare the National Park with the surrounding buffer ring, classify change and create the final maps, statistics and figures.

### Analysis pipeline

`Study area → Sentinel-2 search → Data acquisition → Cloud/surface masking → Summer composites → NDVI → Change analysis → Maps & statistics`

The corresponding scripts are available in [`scripts/`](scripts/) and are numbered `01`–`06` in execution order.

## 📊 Results

### Summer NDVI: 2019 vs 2025

The summer composites show generally high vegetation greenness across the study area in both years.

Within **Söderåsen National Park**, mean NDVI increased from **0.5605 in 2019** to **0.5896 in 2025**.

In the **5 km surrounding buffer ring**, mean NDVI increased from **0.4986 in 2019** to **0.5086 in 2025**.

| Area | Mean NDVI 2019 | Mean NDVI 2025 | Mean change |
|---|---:|---:|---:|
| Söderåsen National Park | 0.5605 | 0.5896 | +0.0291 |
| 5 km buffer ring | 0.4986 | 0.5086 | +0.0099 |

#### 2019

![Summer NDVI 2019](outputs/maps/summer_ndvi_2019_map.png)

#### 2025

![Summer NDVI 2025](outputs/maps/summer_ndvi_2025_map.png)

The National Park had higher mean summer NDVI than the surrounding landscape in both years. It also showed a larger increase between 2019 and 2025: **+0.0291 compared with +0.0099 in the buffer ring**.

Do not interpret the causes of this difference yet. A separate interpretation and limitations section will be added later.

### Spatial NDVI Change: 2025 − 2019

Pixel-level NDVI change was calculated as:

`NDVI change = NDVI 2025 − NDVI 2019`

Across the full study area, the mean NDVI difference was **+0.0115**, with a median of **+0.0185**.

![NDVI difference 2019–2025](outputs/maps/ndvi_difference_2019_2025_map.png)

To summarize the spatial patterns, NDVI differences were grouped into five change classes:

| Change class | NDVI difference | Area (ha) |
|---|---:|---:|
| Strong decline | ≤ -0.15 | 996.82 |
| Moderate decline | > -0.15 to -0.05 | 1,643.80 |
| Little/no change | > -0.05 to < 0.05 | 12,333.82 |
| Moderate increase | 0.05 to < 0.15 | 4,122.12 |
| Strong increase | ≥ 0.15 | 702.89 |

![NDVI change classes](outputs/maps/ndvi_change_classes_2019_2025_map.png)

The dominant class across the study area was **little/no change**, covering approximately **12,334 ha**. At the same time, the maps show spatially heterogeneous patterns, with areas of both increasing and decreasing summer vegetation greenness.

### National Park vs Surrounding Landscape

![Park and buffer NDVI comparison](outputs/figures/park_buffer_ndvi_comparison.png)

The National Park showed a mean NDVI increase of **+0.0291**, compared with **+0.0099** in the surrounding 5 km buffer ring. The observed increase inside the park was therefore approximately three times the mean increase measured in the surrounding landscape.

These values describe differences in observed summer vegetation greenness. Their ecological interpretation is discussed separately below.

## 🔎 Interpretation

The results indicate that summer vegetation greenness was generally higher in 2025 than in 2019 across the study area, although the magnitude and direction of change varied spatially.

Söderåsen National Park showed a mean NDVI increase of **+0.0291**, while the surrounding 5 km buffer ring showed a smaller mean increase of **+0.0099**. This means that the observed mean increase in summer greenness within the park was approximately three times that of the surrounding landscape.

The spatial change maps also show that vegetation change was not uniform. Most of the study area remained within the **little/no change** class, while areas of moderate or strong increase and decline occurred in different parts of the landscape.

These results should be interpreted as changes in **satellite-observed summer vegetation greenness**, rather than direct evidence of improved or declining forest condition.

## ⚠️ Limitations

NDVI is a useful indicator of vegetation greenness, but it does not directly measure forest health, biomass, biodiversity, species composition, or forest disturbance.

Differences between the 2019 and 2025 summer composites may also be influenced by factors such as vegetation phenology, weather conditions, soil and vegetation moisture, acquisition timing, land-cover differences, and the availability of cloud-free observations.

The analysis compares two summer periods rather than a continuous annual time series. Therefore, the observed NDVI differences should not be interpreted as a long-term vegetation trend or attributed to a specific ecological process without additional data and analysis.

The project is designed as a reproducible Earth Observation workflow for detecting and comparing spatial patterns of vegetation greenness change. Further analysis could incorporate additional years, vegetation indices, forest-specific land-cover information, disturbance datasets, or ecological observations.

## 📁 Repository Structure

- `scripts/` — six numbered Python scripts forming the complete analysis workflow.
- `metadata/` — study-area boundaries, Sentinel-2 search metadata and data documentation.
- `data/` — local raw, interim and processed data directories. Large raster datasets are excluded from GitHub.
- `notebooks/` — exploratory and quality-control checks.
- `outputs/maps/` — final study-area, NDVI and vegetation-change maps.
- `outputs/figures/` — final comparison figures.
- `outputs/tables/` — summary statistics and analysis results.
- `docs/` — detailed methodology and data-source documentation.
- `tests/` — basic workflow checks.

## 📦 Main Outputs

The repository includes the final portfolio outputs:

- Study-area map
- Summer NDVI maps for 2019 and 2025
- Continuous NDVI difference map
- Classified NDVI change map
- National Park vs 5 km buffer comparison figure
- Zone-level NDVI summary table

Large Sentinel-2 source files, intermediate composites and GeoTIFF outputs are intentionally excluded from GitHub.

## 🔄 Reproducing the Analysis

Create the project environment with:

```bash
conda env create -f environment.yml
conda activate forest-vegetation-dynamics
```

Copernicus Data Space S3 credentials must be stored locally as environment variables:

- `CDSE_S3_ACCESS_KEY`
- `CDSE_S3_SECRET_KEY`

Credential values must never be committed to the repository.

Run the numbered scripts in `scripts/` from `01` through `06` in order.

The workflow records Sentinel-2 search metadata and scene information so that the imagery selection can be reviewed and reproduced.

## 📄 License & Citation

This project is released under the MIT License. Citation information is provided in [`CITATION.cff`](CITATION.cff).
