"""Create NDVI change maps, zone summaries, and comparison figures."""

import os
from pathlib import Path

os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / "data" / "interim" / "matplotlib")
)

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap, TwoSlopeNorm
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_FOLDER = PROJECT_ROOT / "data" / "processed"
METADATA_FOLDER = PROJECT_ROOT / "metadata"
MAPS_FOLDER = PROJECT_ROOT / "outputs" / "maps"
FIGURES_FOLDER = PROJECT_ROOT / "outputs" / "figures"
TABLES_FOLDER = PROJECT_ROOT / "outputs" / "tables"
NDVI_2019_PATH = PROCESSED_FOLDER / "summer_ndvi_2019.tif"
NDVI_2025_PATH = PROCESSED_FOLDER / "summer_ndvi_2025.tif"
PARK_PATH = METADATA_FOLDER / "park_boundary.geojson"
BUFFER_RING_PATH = METADATA_FOLDER / "buffer_ring.geojson"
DIFFERENCE_PATH = PROCESSED_FOLDER / "ndvi_difference_2019_2025.tif"
SUMMARY_PATH = TABLES_FOLDER / "ndvi_zone_summary.csv"
CLASS_NAMES = [
    "Strong decline",
    "Moderate decline",
    "Little/no change",
    "Moderate increase",
    "Strong increase",
]
CLASS_COLUMNS = [
    "strong_decline_ha",
    "moderate_decline_ha",
    "little_no_change_ha",
    "moderate_increase_ha",
    "strong_increase_ha",
]
CLASS_COLOURS = ["#b2182b", "#ef8a62", "#f7f7f7", "#67a9cf", "#2166ac"]


def read_ndvi(path):
    """Read one NDVI raster and its file profile."""
    with rasterio.open(path) as source:
        return source.read(1).astype("float32"), source.profile.copy()


def grids_match(first_profile, second_profile):
    """Check that two rasters use the same grid."""
    return (
        first_profile["crs"] == second_profile["crs"]
        and first_profile["width"] == second_profile["width"]
        and first_profile["height"] == second_profile["height"]
        and first_profile["transform"] == second_profile["transform"]
    )


def calculate_difference(ndvi_2019, ndvi_2025):
    """Calculate NDVI change where both years have valid pixels."""
    difference = np.full(ndvi_2019.shape, np.nan, dtype="float32")
    valid_pixels = np.isfinite(ndvi_2019) & np.isfinite(ndvi_2025)
    difference[valid_pixels] = ndvi_2025[valid_pixels] - ndvi_2019[valid_pixels]
    return difference, valid_pixels


def classify_difference(difference):
    """Assign each valid difference pixel to one of five change classes."""
    classes = np.zeros(difference.shape, dtype="uint8")
    classes[difference <= -0.15] = 1
    classes[(difference > -0.15) & (difference <= -0.05)] = 2
    classes[(difference > -0.05) & (difference < 0.05)] = 3
    classes[(difference >= 0.05) & (difference < 0.15)] = 4
    classes[difference >= 0.15] = 5
    return classes


def make_zone_mask(zone, shape, transform):
    """Create a raster mask for one vector zone."""
    geometries = [geometry.__geo_interface__ for geometry in zone.geometry]
    return geometry_mask(geometries, out_shape=shape, transform=transform, invert=True)


def calculate_zone_statistics(name, zone_mask, ndvi_2019, ndvi_2025, difference, classes):
    """Calculate NDVI and change-class statistics for one zone."""
    valid_pixels = zone_mask & np.isfinite(difference)
    change_values = difference[valid_pixels]
    row = {
        "zone": name,
        "mean_ndvi_2019": float(ndvi_2019[valid_pixels].mean()),
        "mean_ndvi_2025": float(ndvi_2025[valid_pixels].mean()),
        "mean_ndvi_difference": float(change_values.mean()),
        "median_ndvi_difference": float(np.median(change_values)),
        "valid_pixel_count": int(valid_pixels.sum()),
    }

    for class_value, column in enumerate(CLASS_COLUMNS, start=1):
        row[column] = float(((classes == class_value) & valid_pixels).sum() * 0.01)

    return row


def calculate_overall_statistics(difference, classes):
    """Calculate study-area NDVI difference statistics and class areas."""
    valid_values = difference[np.isfinite(difference)]
    statistics = {
        "minimum": float(valid_values.min()),
        "maximum": float(valid_values.max()),
        "mean": float(valid_values.mean()),
        "median": float(np.median(valid_values)),
        "standard_deviation": float(valid_values.std()),
        "valid_pixels": int(valid_values.size),
    }
    areas = {
        class_name: float((classes == class_value).sum() * 0.01)
        for class_value, class_name in enumerate(CLASS_NAMES, start=1)
    }
    return statistics, areas


def save_difference(difference, profile):
    """Save the NDVI difference as a float32 GeoTIFF."""
    profile.update(dtype="float32", count=1, nodata=np.nan, compress="lzw")
    with rasterio.open(DIFFERENCE_PATH, "w", **profile) as output:
        output.write(difference, 1)


def raster_extent(profile):
    """Return map extent from a raster profile."""
    bounds = rasterio.transform.array_bounds(
        profile["height"], profile["width"], profile["transform"]
    )
    return [bounds[0], bounds[2], bounds[1], bounds[3]]


def add_park_outline(axis, park):
    """Draw the national park boundary on a map."""
    park.boundary.plot(ax=axis, color="black", linewidth=1.0)


def save_study_area_map(park, buffer_ring):
    """Create a map of the park and its five-kilometre buffer ring."""
    figure, axis = plt.subplots(figsize=(8, 8))
    buffer_ring.plot(ax=axis, color="#c6dbef", edgecolor="#6baed6", linewidth=0.5)
    park.plot(ax=axis, color="#238b45", edgecolor="black", linewidth=0.8)
    axis.set_title("Söderåsen National Park and 5 km buffer ring")
    axis.set_xlabel("Easting (m, EPSG:3006)")
    axis.set_ylabel("Northing (m, EPSG:3006)")
    figure.savefig(MAPS_FOLDER / "study_area_map.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def save_ndvi_map(ndvi, profile, park, year):
    """Create one NDVI map with the park boundary."""
    figure, axis = plt.subplots(figsize=(8, 7))
    image = axis.imshow(ndvi, extent=raster_extent(profile), cmap="YlGn", vmin=0, vmax=1)
    add_park_outline(axis, park)
    axis.set_title(f"Summer NDVI: {year}")
    axis.set_axis_off()
    figure.colorbar(image, ax=axis, label="NDVI", shrink=0.75)
    figure.savefig(MAPS_FOLDER / f"summer_ndvi_{year}_map.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def save_difference_map(difference, profile, park):
    """Create a zero-centred NDVI difference map."""
    figure, axis = plt.subplots(figsize=(8, 7))
    image = axis.imshow(
        difference,
        extent=raster_extent(profile),
        cmap="RdYlGn",
        norm=TwoSlopeNorm(vmin=-0.3, vcenter=0, vmax=0.3),
    )
    add_park_outline(axis, park)
    axis.set_title("Summer NDVI difference: 2025 minus 2019")
    axis.set_axis_off()
    figure.colorbar(image, ax=axis, label="NDVI difference", shrink=0.75)
    figure.savefig(MAPS_FOLDER / "ndvi_difference_2019_2025_map.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def save_change_class_map(classes, profile, park):
    """Create a map of the five NDVI change classes."""
    figure, axis = plt.subplots(figsize=(8, 7))
    colour_map = ListedColormap(CLASS_COLOURS)
    colour_map.set_bad("white")
    display_classes = np.ma.masked_equal(classes, 0)
    image = axis.imshow(
        display_classes,
        extent=raster_extent(profile),
        cmap=colour_map,
        norm=BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5, 5.5], colour_map.N),
    )
    add_park_outline(axis, park)
    axis.set_title("NDVI change classes: 2019 to 2025")
    axis.set_axis_off()
    colour_bar = figure.colorbar(image, ax=axis, ticks=[1, 2, 3, 4, 5], shrink=0.75)
    colour_bar.ax.set_yticklabels(CLASS_NAMES)
    figure.savefig(MAPS_FOLDER / "ndvi_change_classes_2019_2025_map.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def save_comparison_figure(summary):
    """Create a simple comparison of park and buffer NDVI values."""
    labels = ["National Park", "5 km buffer ring"]
    positions = np.arange(2)
    width = 0.35

    figure, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    axes[0].bar(positions - width / 2, summary["mean_ndvi_2019"], width, label="2019", color="#74a9cf")
    axes[0].bar(positions + width / 2, summary["mean_ndvi_2025"], width, label="2025", color="#238b45")
    axes[0].set_xticks(positions, labels)
    axes[0].set_ylim(0, 1)
    axes[0].set_ylabel("Mean NDVI")
    axes[0].set_title("Mean summer NDVI")
    axes[0].legend()

    axes[1].bar(positions, summary["mean_ndvi_difference"], color=["#238b45", "#74a9cf"])
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].set_xticks(positions, labels)
    axes[1].set_ylabel("Mean NDVI difference")
    axes[1].set_title("Mean change: 2025 minus 2019")

    figure.tight_layout()
    figure.savefig(FIGURES_FOLDER / "park_buffer_ndvi_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def main():
    """Create the NDVI difference raster, table, maps, and figure."""
    MAPS_FOLDER.mkdir(parents=True, exist_ok=True)
    FIGURES_FOLDER.mkdir(parents=True, exist_ok=True)
    TABLES_FOLDER.mkdir(parents=True, exist_ok=True)

    print("Reading NDVI rasters and zone boundaries...")
    ndvi_2019, profile_2019 = read_ndvi(NDVI_2019_PATH)
    ndvi_2025, profile_2025 = read_ndvi(NDVI_2025_PATH)
    if not grids_match(profile_2019, profile_2025):
        raise ValueError("The 2019 and 2025 NDVI grids do not match.")

    target_crs = profile_2019["crs"]
    park = gpd.read_file(PARK_PATH).to_crs(target_crs)
    buffer_ring = gpd.read_file(BUFFER_RING_PATH).to_crs(target_crs)

    difference, valid_pixels = calculate_difference(ndvi_2019, ndvi_2025)
    classes = classify_difference(difference)
    save_difference(difference, profile_2019)

    shape = difference.shape
    transform = profile_2019["transform"]
    park_mask = make_zone_mask(park, shape, transform)
    buffer_mask = make_zone_mask(buffer_ring, shape, transform)
    summary = pd.DataFrame(
        [
            calculate_zone_statistics("Söderåsen National Park", park_mask, ndvi_2019, ndvi_2025, difference, classes),
            calculate_zone_statistics("5 km surrounding buffer ring", buffer_mask, ndvi_2019, ndvi_2025, difference, classes),
        ]
    )
    summary.to_csv(SUMMARY_PATH, index=False, float_format="%.6f")

    save_study_area_map(park, buffer_ring)
    save_ndvi_map(ndvi_2019, profile_2019, park, 2019)
    save_ndvi_map(ndvi_2025, profile_2019, park, 2025)
    save_difference_map(difference, profile_2019, park)
    save_change_class_map(classes, profile_2019, park)
    save_comparison_figure(summary)

    overall_statistics, overall_areas = calculate_overall_statistics(difference, classes)
    print(f"Saved: {DIFFERENCE_PATH}")
    print(f"Saved: {SUMMARY_PATH}")
    print(f"Valid pixels in both years: {int(valid_pixels.sum())}")
    print("Overall difference statistics:")
    for name, value in overall_statistics.items():
        print(f"{name}: {value}")
    print("Overall change-class areas (hectares):")
    for name, area in overall_areas.items():
        print(f"{name}: {area}")


if __name__ == "__main__":
    main()
