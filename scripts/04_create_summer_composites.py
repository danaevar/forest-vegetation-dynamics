"""Create cloud-masked summer B04 and B08 composites for 2019 and 2025."""

import json
import warnings
from math import ceil
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from rasterio.warp import reproject


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_FOLDER = PROJECT_ROOT / "data" / "raw"
METADATA_FOLDER = PROJECT_ROOT / "metadata"
INTERIM_FOLDER = PROJECT_ROOT / "data" / "interim"
STUDY_AREA_PATH = METADATA_FOLDER / "study_area.geojson"
YEARS = [2019, 2025]
TARGET_CRS = "EPSG:3006"
RESOLUTION_METRES = 10
VALID_SCL_CLASSES = [4, 5]


def make_target_grid(study_area):
    """Create a 10 m grid that covers the study area."""
    min_x, min_y, max_x, max_y = study_area.total_bounds
    width = ceil((max_x - min_x) / RESOLUTION_METRES)
    height = ceil((max_y - min_y) / RESOLUTION_METRES)
    transform = from_origin(min_x, max_y, RESOLUTION_METRES, RESOLUTION_METRES)
    return transform, width, height


def read_scene_files(scene_id, year):
    """Return the three downloaded files needed for one scene."""
    scene_folder = RAW_DATA_FOLDER / str(year) / scene_id
    return (
        scene_folder / "B04_10m.jp2",
        scene_folder / "B08_10m.jp2",
        scene_folder / "SCL_20m.jp2",
    )


def reproject_band(source_path, transform, width, height):
    """Reproject a 10 m Sentinel-2 band onto the project grid."""
    output = np.full((height, width), np.nan, dtype="float32")

    with rasterio.open(source_path) as source:
        reproject(
            source=rasterio.band(source, 1),
            destination=output,
            src_transform=source.transform,
            src_crs=source.crs,
            dst_transform=transform,
            dst_crs=TARGET_CRS,
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
        )

    return output


def reproject_scl(source_path, transform, width, height):
    """Reproject the 20 m SCL layer using nearest-neighbour resampling."""
    output = np.zeros((height, width), dtype="uint8")

    with rasterio.open(source_path) as source:
        reproject(
            source=rasterio.band(source, 1),
            destination=output,
            src_transform=source.transform,
            src_crs=source.crs,
            dst_transform=transform,
            dst_crs=TARGET_CRS,
            dst_nodata=0,
            resampling=Resampling.nearest,
        )

    return output


def write_composite(array, output_path, transform, width, height):
    """Save one composite band as a GeoTIFF file."""
    profile = {
        "driver": "GTiff",
        "height": height,
        "width": width,
        "count": 1,
        "dtype": "float32",
        "crs": TARGET_CRS,
        "transform": transform,
        "nodata": np.nan,
        "compress": "lzw",
    }

    with rasterio.open(output_path, "w", **profile) as destination:
        destination.write(array, 1)


def create_composite(year, transform, width, height, study_area_mask):
    """Mask scenes with SCL and calculate median B04 and B08 composites."""
    search_path = METADATA_FOLDER / f"sentinel2_search_{year}.json"
    features = json.loads(search_path.read_text(encoding="utf-8"))["features"]
    red_layers = []
    nir_layers = []
    failed_scenes = []

    for feature in features:
        scene_id = feature["id"]
        red_path, nir_path, scl_path = read_scene_files(scene_id, year)

        try:
            red = reproject_band(red_path, transform, width, height)
            nir = reproject_band(nir_path, transform, width, height)
            scl = reproject_scl(scl_path, transform, width, height)

            valid_pixels = np.isin(scl, VALID_SCL_CLASSES)
            valid_pixels &= study_area_mask
            valid_pixels &= np.isfinite(red) & np.isfinite(nir)

            red[~valid_pixels] = np.nan
            nir[~valid_pixels] = np.nan
            red_layers.append(red)
            nir_layers.append(nir)
            print(f"Processed {scene_id}")
        except Exception as error:
            failed_scenes.append(scene_id)
            print(f"Could not process {scene_id}: {error}")

    if not red_layers:
        raise RuntimeError(f"No scenes were processed for {year}.")

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        red_composite = np.nanmedian(np.stack(red_layers), axis=0)
        nir_composite = np.nanmedian(np.stack(nir_layers), axis=0)

    return red_composite, nir_composite, failed_scenes, len(red_layers)


def main():
    """Create and save masked median summer composites for both years."""
    INTERIM_FOLDER.mkdir(parents=True, exist_ok=True)

    print("Reading the study area...")
    study_area = gpd.read_file(STUDY_AREA_PATH).to_crs(TARGET_CRS)
    transform, width, height = make_target_grid(study_area)
    study_area_mask = geometry_mask(
        [study_area.geometry.iloc[0].__geo_interface__],
        out_shape=(height, width),
        transform=transform,
        invert=True,
    )

    for year in YEARS:
        print(f"Creating the {year} summer composite...")
        red, nir, failed_scenes, processed_count = create_composite(
            year, transform, width, height, study_area_mask
        )

        red_path = INTERIM_FOLDER / f"summer_composite_{year}_b04.tif"
        nir_path = INTERIM_FOLDER / f"summer_composite_{year}_b08.tif"
        write_composite(red, red_path, transform, width, height)
        write_composite(nir, nir_path, transform, width, height)

        valid_pixel_count = int((np.isfinite(red) & np.isfinite(nir)).sum())
        print(f"Processed scenes for {year}: {processed_count}")
        print(f"Failed scenes for {year}: {len(failed_scenes)}")
        print(f"Valid pixels for {year}: {valid_pixel_count}")
        print(f"Saved: {red_path}")
        print(f"Saved: {nir_path}")


if __name__ == "__main__":
    main()
