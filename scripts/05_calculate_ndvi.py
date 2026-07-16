"""Calculate and inspect NDVI rasters for 2019 and 2025."""

import os
from pathlib import Path

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / "data" / "interim" / "matplotlib")
)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INTERIM_FOLDER = PROJECT_ROOT / "data" / "interim"
PROCESSED_FOLDER = PROJECT_ROOT / "data" / "processed"
YEARS = [2019, 2025]


def read_composites(year):
    """Read the red and near-infrared composite bands for one year."""
    red_path = INTERIM_FOLDER / f"summer_composite_{year}_b04.tif"
    nir_path = INTERIM_FOLDER / f"summer_composite_{year}_b08.tif"

    with rasterio.open(red_path) as red_source, rasterio.open(nir_path) as nir_source:
        grids_match = (
            red_source.crs == nir_source.crs
            and red_source.width == nir_source.width
            and red_source.height == nir_source.height
            and red_source.transform == nir_source.transform
        )
        if not grids_match:
            raise ValueError(f"The B04 and B08 grids do not match for {year}.")

        red = red_source.read(1).astype("float32")
        nir = nir_source.read(1).astype("float32")
        profile = red_source.profile.copy()

    return red, nir, profile


def calculate_ndvi(red, nir):
    """Calculate NDVI while keeping NoData and zero denominators invalid."""
    ndvi = np.full(red.shape, np.nan, dtype="float32")
    denominator = nir + red
    valid_pixels = np.isfinite(red) & np.isfinite(nir) & (denominator != 0)
    ndvi[valid_pixels] = (nir[valid_pixels] - red[valid_pixels]) / denominator[valid_pixels]
    return ndvi


def calculate_statistics(ndvi):
    """Return basic statistics for valid NDVI pixels."""
    values = ndvi[np.isfinite(ndvi)]
    return {
        "minimum": float(values.min()),
        "maximum": float(values.max()),
        "mean": float(values.mean()),
        "median": float(np.median(values)),
        "standard_deviation": float(values.std()),
        "valid_pixels": int(values.size),
    }


def save_ndvi(ndvi, profile, output_path):
    """Save an NDVI array as a float32 GeoTIFF."""
    profile.update(dtype="float32", count=1, nodata=np.nan, compress="lzw")
    with rasterio.open(output_path, "w", **profile) as output:
        output.write(ndvi, 1)


def save_preview(ndvi, output_path, year):
    """Save a simple PNG preview map for one NDVI raster."""
    figure, axis = plt.subplots(figsize=(8, 7))
    image = axis.imshow(ndvi, cmap="YlGn", vmin=0, vmax=1)
    axis.set_title(f"Summer NDVI: {year}")
    axis.set_axis_off()
    figure.colorbar(image, ax=axis, label="NDVI", shrink=0.75)
    figure.savefig(output_path, dpi=200, bbox_inches="tight")
    plt.close(figure)


def main():
    """Create NDVI rasters, statistics, and preview maps for both years."""
    PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)

    for year in YEARS:
        print(f"Calculating NDVI for {year}...")
        red, nir, profile = read_composites(year)
        ndvi = calculate_ndvi(red, nir)
        statistics = calculate_statistics(ndvi)

        ndvi_path = PROCESSED_FOLDER / f"summer_ndvi_{year}.tif"
        preview_path = PROCESSED_FOLDER / f"summer_ndvi_{year}_preview.png"
        save_ndvi(ndvi, profile, ndvi_path)
        save_preview(ndvi, preview_path, year)

        print(f"Saved: {ndvi_path}")
        print(f"Saved: {preview_path}")
        for name, value in statistics.items():
            print(f"{name}: {value}")


if __name__ == "__main__":
    main()
