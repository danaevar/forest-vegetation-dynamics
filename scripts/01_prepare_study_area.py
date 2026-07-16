"""Create the park boundary, 5 km buffer, and surrounding buffer ring."""

from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

import geopandas as gpd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_FOLDER = PROJECT_ROOT / "data" / "raw"
METADATA_FOLDER = PROJECT_ROOT / "metadata"

DATASET_URL = (
    "https://geodata.naturvardsverket.se/nedladdning/"
    "naturvardsregistret/NP.zip"
)
ZIP_PATH = RAW_DATA_FOLDER / "NP.zip"
EXTRACT_FOLDER = RAW_DATA_FOLDER / "NP"
SHAPEFILE_PATH = EXTRACT_FOLDER / "NP" / "NP_polygon.shp"
TARGET_CRS = "EPSG:3006"
BUFFER_DISTANCE_METRES = 5_000


def download_dataset_if_needed():
    """Download and unpack the official national parks dataset when needed."""
    if SHAPEFILE_PATH.exists():
        print("Using the national parks dataset already in data/raw.")
        return

    RAW_DATA_FOLDER.mkdir(parents=True, exist_ok=True)
    print("Downloading the official Swedish national parks dataset...")
    urlretrieve(DATASET_URL, ZIP_PATH)

    print("Unpacking the dataset...")
    with ZipFile(ZIP_PATH) as zip_file:
        zip_file.extractall(EXTRACT_FOLDER)


def find_soderasen_park(parks):
    """Find the Söderåsen National Park feature in the dataset."""
    text_columns = parks.select_dtypes(include="object").columns
    name_matches = parks[text_columns].astype(str).apply(
        lambda column: column.str.contains("Söderåsen", case=False, na=False)
    )
    matching_parks = parks[name_matches.any(axis=1)].copy()

    if matching_parks.empty:
        raise ValueError("Söderåsen National Park was not found in the dataset.")

    matching_parks["name"] = "Söderåsen National Park"
    return matching_parks[["name", "geometry"]].dissolve(
        by="name", as_index=False
    )


def main():
    """Prepare and save the park boundary, study area, and buffer ring."""
    download_dataset_if_needed()
    METADATA_FOLDER.mkdir(parents=True, exist_ok=True)

    print("Reading the national parks dataset...")
    national_parks = gpd.read_file(SHAPEFILE_PATH)
    park_boundary = find_soderasen_park(national_parks).to_crs(TARGET_CRS)

    print("Creating the 5 km study area...")
    study_area = park_boundary.copy()
    study_area["name"] = "Söderåsen National Park and 5 km buffer"
    study_area["geometry"] = park_boundary.buffer(BUFFER_DISTANCE_METRES)

    print("Creating the buffer ring outside the park...")
    buffer_ring = study_area.copy()
    buffer_ring["name"] = "5 km buffer ring"
    buffer_ring["geometry"] = study_area.geometry.difference(
        park_boundary.geometry.iloc[0]
    )

    park_path = METADATA_FOLDER / "park_boundary.geojson"
    study_area_path = METADATA_FOLDER / "study_area.geojson"
    buffer_ring_path = METADATA_FOLDER / "buffer_ring.geojson"

    park_boundary.to_file(park_path, driver="GeoJSON", index=False)
    study_area.to_file(study_area_path, driver="GeoJSON", index=False)
    buffer_ring.to_file(buffer_ring_path, driver="GeoJSON", index=False)

    print(f"Saved park boundary: {park_path}")
    print(f"Saved full study area: {study_area_path}")
    print(f"Saved buffer ring: {buffer_ring_path}")
    print("Study area preparation is complete.")


if __name__ == "__main__":
    main()
