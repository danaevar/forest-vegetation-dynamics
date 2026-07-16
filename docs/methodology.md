# Methodology

## Research question

How did summer vegetation greenness change in Söderåsen National Park and its 5 km surrounding buffer between 2019 and 2025?

## Study area and map projection

The study area has two parts: Söderåsen National Park and a 5 km ring around the park. The ring does not include the park itself, so each pixel belongs to only one area.

The park boundary comes from Naturvårdsverket's official National Parks dataset. Distance and area work uses SWEREF 99 TM (EPSG:3006), with metres as its units.

## Satellite images

The project uses Sentinel-2 Level-2A surface-reflectance images from the Copernicus Data Space Ecosystem and the `sentinel-2-l2a` STAC collection.

For each year, the search covers 1 June to 31 August. Scenes with more than 60% cloud cover are excluded. The project saves the image-search details and scene IDs.

## Removing clouds and shadows

Each Sentinel-2 Level-2A image includes a Scene Classification Layer, called SCL. It labels pixels as vegetation, cloud, water, shadow, and other types. The workflow uses this layer to remove pixels that could give misleading NDVI values.

The red band (B04) and near-infrared band (B08) are 10 m pixels. SCL is 20 m, so it is moved onto the 10 m grid using nearest-neighbour resampling. This keeps the SCL labels unchanged.

Only SCL class 4 (vegetation) and class 5 (not vegetated) are kept. No-data, defective, cast-shadow, cloud-shadow, water, unclassified, cloud, cirrus, and snow/ice pixels are removed (classes 0-3 and 6-11).

An additional cloud-edge buffer is not applied. A few cloud-edge problems may remain, and some shaded forest pixels in valleys may be removed. These points are checked on the maps and noted in the report.

## Summer images, NDVI, and change

For each year, all valid summer observations are combined into one median image. The median reduces the effect of unusual pixels and small amounts of leftover cloud.

NDVI uses:

`NDVI = (B08 - B04) / (B08 + B04)`

B08 is near-infrared light and B04 is red light. Higher NDVI usually means greener or denser vegetation.

The change map uses:

`NDVI difference = NDVI_2025 - NDVI_2019`

Only pixels with valid NDVI values in both years are included in the difference map. Average NDVI is calculated separately for the park and the surrounding ring. The results table also shows the number of valid pixels.

This is a comparison between the park and its wider surroundings. It does not use a forest-only mask, so the surrounding ring can include fields, roads, and other land covers.

## Change classes

| Class | NDVI difference |
|---|---:|
| Strong decline | <= -0.15 |
| Moderate decline | -0.15 to -0.05 |
| Little/no change | -0.05 to 0.05 |
| Moderate increase | 0.05 to 0.15 |
| Strong increase | >= 0.15 |

These classes highlight places worth looking at. They do not prove that a disturbance happened. Maps use colours centred on zero, and areas are reported in hectares.
