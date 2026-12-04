"""Sample Sentinel-1 flood segmentation.

The included chip is synthetic. It is not a Moroccan scene and not a Sen1Floods11 tile.
"""

from agroguard.satellite.flood.sample_chip import CHIP_PATH, write_sample_chip
from agroguard.satellite.flood.infer import write_flood_json

__all__ = ["CHIP_PATH", "write_sample_chip", "write_flood_json"]
