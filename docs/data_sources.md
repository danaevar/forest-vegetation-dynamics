# Data sources and access decisions

## 1. Official park boundary

**Selected source:** Swedish Environmental Protection Agency (Naturvårdsverket), *Naturvårdsregistret - Nationalparker* (`NP.zip`).

- Download: <https://geodata.naturvardsverket.se/nedladdning/naturvardsregistret/NP.zip>
- Catalogue: <https://geodata.naturvardsverket.se/nedladdning/naturvardsregistret/>
- Provider: Naturvårdsverket, the national authority responsible for Sweden's protected-area register.
- Use: filter the national-park layer to the Söderåsen National Park feature. This park polygon is used to create the 5 km buffer and non-overlapping buffer ring.
- Reproducibility rule: retain the downloaded archive unchanged in `data/raw/`, record its retrieval date and checksum, and export the selected polygon to `metadata/park_boundary.geojson`.

## 2. Sentinel-2 imagery

**Selected source and access method:** Copernicus Data Space Ecosystem (CDSE) STAC catalogue and authenticated product download for the `sentinel-2-l2a` collection.

- STAC endpoint: <https://catalogue.dataspace.copernicus.eu/stac/>
- STAC documentation: <https://documentation.dataspace.copernicus.eu/APIs/STAC.html>
- Mission information: <https://dataspace.copernicus.eu/data-collections/copernicus-sentinel-missions/sentinel-2>
- Product: Sentinel-2 Level-2A surface reflectance, including Bands 4 and 8 (10 m) and the Scene Classification Layer (SCL, 20 m).
- Query: full study-area extent; 1 June-31 August in 2019 and 2025; `eo:cloud_cover <= 60` percent.
- Authentication: create a free CDSE account and use OAuth credentials stored only in local environment variables. Credentials and downloaded imagery must never be committed to Git.
- Why this method: it uses the official Copernicus distribution platform, exposes searchable scene metadata through an open STAC standard, and lets the workflow record exact product identifiers and search parameters.

## 3. Coordinate reference system

**Selected analysis CRS:** SWEREF 99 TM, EPSG:3006.

- Authority: Lantmäteriet identifies SWEREF 99 as Sweden's official positioning reference system and SWEREF 99 TM as its national map projection: <https://www.lantmateriet.se/en/geodata/gps-geodesy-and-swepos/swedish-reference-systems/>.
- Use: reproject the study-area polygons and final raster grid to EPSG:3006 before buffering, area calculation, zonal summaries, and map export.
- Rationale: this projected, metre-based Swedish national CRS makes the 5 km buffer and reported areas unambiguous. It also avoids calculating distances or areas in geographic degrees.

## Dataset register

| Dataset | Provider | Purpose | Access / licence | Reproducibility record |
|---|---|---|---|---|
| Naturvårdsregistret - Nationalparker | Naturvårdsverket | Official park boundary | Public download | URL, retrieval date, checksum, selected feature identifier |
| Sentinel-2 Level-2A | Copernicus Data Space Ecosystem | B04, B08, and SCL for summer composites | Free account and authenticated download | STAC query JSON, item IDs, acquisition dates, processing baseline, retrieval date |
