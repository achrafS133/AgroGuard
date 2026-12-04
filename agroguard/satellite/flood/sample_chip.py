"""Deterministic Sentinel-1-like chip: VV, VH, and a water mask.

Open water is dark in VH. The mask is an ellipse plus a narrow channel, so a
VH threshold can recover it. This is a sample, not a downloaded scene.
"""

from pathlib import Path

import numpy as np

CHIP_PATH = Path(__file__).resolve().parent / "sample" / "chip.npz"


def make_chip(size=256, seed=11):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size]
    vh = 0.56 + rng.normal(0, 0.035, (size, size))
    vv = 0.64 + rng.normal(0, 0.04, (size, size))
    flood = ((xx - 158) / 52) ** 2 + ((yy - 108) / 36) ** 2 <= 1
    river = np.abs(yy - (28 + 0.42 * xx)) < 5
    mask = flood | river
    vh = np.where(mask, 0.14 + rng.normal(0, 0.02, vh.shape), vh)
    vv = np.where(mask, 0.20 + rng.normal(0, 0.025, vv.shape), vv)
    vv = np.clip(vv, 0.02, 0.98).astype(np.float32)
    vh = np.clip(vh, 0.02, 0.98).astype(np.float32)
    return vv, vh, mask.astype(np.uint8)


def write_sample_chip(path=None, size=256):
    path = Path(path or CHIP_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    vv, vh, mask = make_chip(size=size)
    np.savez_compressed(path, vv=vv, vh=vh, mask=mask)
    return path


def load_chip(path=None):
    path = Path(path or CHIP_PATH)
    if not path.exists():
        write_sample_chip(path)
    data = np.load(path)
    return data["vv"], data["vh"], data["mask"]
