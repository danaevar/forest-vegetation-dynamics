"""Download raw Sentinel-2 B04, B08, and SCL files for the study area."""

import json
import os
from pathlib import Path

import rasterio
from rasterio.session import AWSSession
from rasterio.shutil import copy as copy_raster


PROJECT_ROOT = Path(__file__).resolve().parents[1]
METADATA_FOLDER = PROJECT_ROOT / "metadata"
RAW_DATA_FOLDER = PROJECT_ROOT / "data" / "raw"
YEARS = [2019, 2025]
ASSET_NAMES = ["B04_10m", "B08_10m", "SCL_20m"]
S3_ENDPOINT = "eodata.dataspace.copernicus.eu"


def get_s3_settings():
    """Read the Copernicus S3 credentials from environment variables."""
    access_key = os.getenv("CDSE_S3_ACCESS_KEY")
    secret_key = os.getenv("CDSE_S3_SECRET_KEY")

    if not access_key or not secret_key:
        raise RuntimeError(
            "Set CDSE_S3_ACCESS_KEY and CDSE_S3_SECRET_KEY, then start a new terminal."
        )

    return AWSSession(
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        endpoint_url=f"https://{S3_ENDPOINT}",
    )


def s3_path(asset_url):
    """Turn an S3 asset URL into a path that Rasterio can read."""
    return "/vsis3/" + asset_url.removeprefix("s3://")


def download_scene_assets(feature, year):
    """Download B04, B08, and SCL files for one Sentinel-2 scene."""
    scene_id = feature["id"]
    scene_folder = RAW_DATA_FOLDER / str(year) / scene_id
    scene_folder.mkdir(parents=True, exist_ok=True)

    for asset_name in ASSET_NAMES:
        asset_url = feature["assets"][asset_name]["href"]
        output_path = scene_folder / f"{asset_name}.jp2"

        if output_path.exists():
            print(f"Already downloaded: {output_path.name}")
            continue

        print(f"Downloading {asset_name} for {scene_id}...")
        copy_raster(s3_path(asset_url), output_path)


def main():
    """Download the required raw Sentinel-2 files for both years."""
    s3_session = get_s3_settings()

    with rasterio.Env(session=s3_session, AWS_VIRTUAL_HOSTING="FALSE"):
        for year in YEARS:
            search_path = METADATA_FOLDER / f"sentinel2_search_{year}.json"
            print(f"Reading saved search results for {year}...")

            with search_path.open(encoding="utf-8") as json_file:
                search_results = json.load(json_file)

            features = search_results.get("features", [])
            print(f"Downloading required files for {len(features)} scenes in {year}...")

            for feature in features:
                download_scene_assets(feature, year)

    print("Raw Sentinel-2 downloads are complete.")


if __name__ == "__main__":
    main()
