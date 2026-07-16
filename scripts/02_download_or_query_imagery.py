"""Find Sentinel-2 Level-2A summer scenes for the study area."""

import csv
import json
from pathlib import Path
from urllib.request import Request, urlopen

import geopandas as gpd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STUDY_AREA_PATH = PROJECT_ROOT / "metadata" / "study_area.geojson"
METADATA_FOLDER = PROJECT_ROOT / "metadata"
STAC_SEARCH_URL = "https://catalogue.dataspace.copernicus.eu/stac/search"
YEARS = [2019, 2025]
MAX_CLOUD_COVER = 60


def search_scenes(year, study_area_geometry):
    """Search the Copernicus STAC catalogue for one summer."""
    search_data = {
        "collections": ["sentinel-2-l2a"],
        "intersects": study_area_geometry,
        "datetime": f"{year}-06-01T00:00:00Z/{year}-08-31T23:59:59Z",
        "query": {"eo:cloud_cover": {"lte": MAX_CLOUD_COVER}},
        "limit": 100,
    }

    request = Request(
        STAC_SEARCH_URL,
        data=json.dumps(search_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request) as response:
        return json.load(response)


def save_scene_table(features, year):
    """Save a simple CSV table with one row for each scene."""
    csv_path = METADATA_FOLDER / f"sentinel2_scenes_{year}.csv"
    field_names = ["scene_id", "datetime", "cloud_cover", "platform", "processing_baseline"]

    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=field_names)
        writer.writeheader()

        for feature in features:
            properties = feature.get("properties", {})
            writer.writerow(
                {
                    "scene_id": feature.get("id"),
                    "datetime": properties.get("datetime"),
                    "cloud_cover": properties.get("eo:cloud_cover"),
                    "platform": properties.get("platform"),
                    "processing_baseline": properties.get("processing:baseline"),
                }
            )

    return csv_path


def main():
    """Search for Sentinel-2 scenes and save the search metadata."""
    print("Reading the study area...")
    study_area = gpd.read_file(STUDY_AREA_PATH)
    study_area_wgs84 = study_area.to_crs("EPSG:4326")
    study_area_geometry = study_area_wgs84.geometry.iloc[0].__geo_interface__

    for year in YEARS:
        print(f"Searching for Sentinel-2 scenes in summer {year}...")
        search_results = search_scenes(year, study_area_geometry)
        features = search_results.get("features", [])

        json_path = METADATA_FOLDER / f"sentinel2_search_{year}.json"
        with json_path.open("w", encoding="utf-8") as json_file:
            json.dump(search_results, json_file, indent=2)

        csv_path = save_scene_table(features, year)
        print(f"Found {len(features)} scenes for {year}.")
        print(f"Saved search results: {json_path}")
        print(f"Saved scene table: {csv_path}")


if __name__ == "__main__":
    main()
