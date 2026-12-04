"""Phase 2: GeoTIFF Sentinel-1 → VV/VH arrays (ETCI / Sen1Floods11 prep).

Full pipeline (see README): read GeoTIFF, split polarimetric bands, optional
swath-gap masking, chip to tiles, persist as npz or zarr. This module stubs the
API for portfolio documentation; rasterio is not a default dependency.
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np


def read_sentinel1_vv_vh(geotiff_path: Path) -> Tuple[np.ndarray, np.ndarray]:
    """Load VV and VH from a dual-pol GeoTIFF or two single-band files.

    Raises ImportError if rasterio is not installed. Real ETCI preprocessing
    also removes swath gaps and normalises backscatter.
    """
    try:
        import rasterio  # noqa: F401
    except ImportError as exc:
        raise ImportError(
            "Install rasterio (and GDAL) for GeoTIFF preprocessing; use sample_chip offline."
        ) from exc
    raise NotImplementedError(
        "Wire rasterio read + band select for your Sen1Floods11 or ETCI tile layout."
    )


def chip_to_tiles(
    vv: np.ndarray,
    vh: np.ndarray,
    tile_size: int = 256,
    stride: int | None = None,
) -> list[dict]:
    """Slice a scene into training tiles with VV/VH stacks."""
    stride = stride or tile_size
    tiles = []
    h, w = vv.shape
    for y in range(0, h - tile_size + 1, stride):
        for x in range(0, w - tile_size + 1, stride):
            tiles.append(
                {
                    "vv": vv[y : y + tile_size, x : x + tile_size].copy(),
                    "vh": vh[y : y + tile_size, x : x + tile_size].copy(),
                    "origin": (y, x),
                }
            )
    return tiles