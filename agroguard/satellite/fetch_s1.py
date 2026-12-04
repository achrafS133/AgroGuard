"""Fetch a Sentinel-1 GRD VV/VH chip via CDSE Process API.

Default AOI: Sebou / Gharb plain (Morocco) — flood-relevant farmland.
Saves an npz chip compatible with agroguard.satellite.flood.infer.
Uses PNG + Pillow (no extra satellite wheels required).
"""

from __future__ import annotations

import argparse
import io
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Sequence, Tuple

import numpy as np
import requests
from PIL import Image

import json

from agroguard.satellite.sentinel_hub import REPO_ROOT, fetch_access_token

# CDSE Process API (docs use /api/v1/process)
PROCESS_URL = "https://sh.dataspace.copernicus.eu/process/v1"

# Sebou corridor near Kénitra / Gharb (EPSG:4326)
DEFAULT_BBOX = (-6.50, 34.40, -6.35, 34.52)
CITIES_PATH = REPO_ROOT / "databricks" / "config" / "s1_cities.json"


def load_cities(path: Optional[Path] = None) -> Dict[str, Any]:
    cfg_path = Path(path or CITIES_PATH)
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def city_bbox(city_id: str, path: Optional[Path] = None) -> Tuple[str, Sequence[float]]:
    cities = load_cities(path)["cities"]
    if city_id not in cities:
        known = ", ".join(sorted(cities))
        raise KeyError(f"Unknown city '{city_id}'. Choose one of: {known}")
    entry = cities[city_id]
    return entry["label"], list(entry["bbox"])

# Encode linear gamma0 into 8-bit RGB (R=VV, G=VH).
# Scales chosen so typical IW land sits mid/high and open water stays dark.
VV_SCALE = 0.25
VH_SCALE = 0.08

EVALSCRIPT = f"""
//VERSION=3
function setup() {{
  return {{
    input: ["VV", "VH", "dataMask"],
    output: {{ id: "default", bands: 3, sampleType: "AUTO" }}
  }};
}}
function evaluatePixel(s) {{
  if (s.dataMask === 0) {{
    return [0, 0, 0];
  }}
  var vv = Math.min(1, s.VV / {VV_SCALE});
  var vh = Math.min(1, s.VH / {VH_SCALE});
  return [vv, vh, 1];
}}
"""

CACHE_DIR = Path(__file__).resolve().parent / "flood" / "cache"
DEFAULT_NPZ = CACHE_DIR / "morocco_sebou.npz"


def build_request(
    bbox: Sequence[float],
    size: int,
    time_from: str,
    time_to: str,
) -> Dict[str, Any]:
    west, south, east, north = bbox
    return {
        "input": {
            "bounds": {
                "bbox": [west, south, east, north],
                "properties": {"crs": "http://www.opengis.net/def/crs/EPSG/0/4326"},
            },
            "data": [
                {
                    "type": "sentinel-1-grd",
                    "dataFilter": {
                        "timeRange": {"from": time_from, "to": time_to},
                        "acquisitionMode": "IW",
                        "polarization": "DV",
                    },
                    "processing": {
                        "orthorectify": True,
                        "backCoeff": "GAMMA0_TERRAIN",
                        "demInstance": "COPERNICUS",
                    },
                }
            ],
        },
        "output": {
            "width": size,
            "height": size,
            "responses": [
                {
                    "identifier": "default",
                    "format": {"type": "image/png"},
                }
            ],
        },
        "evalscript": EVALSCRIPT,
    }


def fetch_vv_vh(
    bbox: Sequence[float] = DEFAULT_BBOX,
    size: int = 256,
    days: int = 45,
    timeout: float = 120.0,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Download VV/VH arrays in [0,1] and metadata."""
    token = fetch_access_token()["access_token"]
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    time_from = start.strftime("%Y-%m-%dT00:00:00Z")
    time_to = end.strftime("%Y-%m-%dT23:59:59Z")
    body = build_request(bbox, size, time_from, time_to)
    response = requests.post(
        PROCESS_URL,
        json=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "image/png",
            "Content-Type": "application/json",
        },
        timeout=timeout,
    )
    if response.status_code >= 400:
        raise RuntimeError(
            f"Process API {response.status_code}: {response.text[:500]}"
        )
    image = Image.open(io.BytesIO(response.content)).convert("RGB")
    arr = np.asarray(image, dtype=np.float32) / 255.0
    vv = arr[..., 0]
    vh = arr[..., 1]
    coverage = float(arr[..., 2].mean())
    meta = {
        "bbox": list(map(float, bbox)),
        "size": int(size),
        "time_from": time_from,
        "time_to": time_to,
        "crs": "EPSG:4326",
        "source": "sentinel-1-grd",
        "process_url": PROCESS_URL,
        "coverage": coverage,
        "vv_mean": float(vv.mean()),
        "vh_mean": float(vh.mean()),
    }
    return vv.astype(np.float32), vh.astype(np.float32), meta


def save_chip(
    path: Path,
    vv: np.ndarray,
    vh: np.ndarray,
    meta: Optional[Dict[str, Any]] = None,
) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    mask = np.zeros(vv.shape, dtype=np.uint8)
    kwargs: Dict[str, Any] = {"vv": vv, "vh": vh, "mask": mask}
    if meta:
        # JSON-serializable sidecar next to npz for humans / Bronze ingest later.
        sidecar = path.with_suffix(".json")
        import json

        sidecar.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    np.savez_compressed(path, **kwargs)
    return path


def fetch_city(
    city_id: str,
    size: int = 256,
    days: int = 45,
    output_dir: Optional[Path] = None,
) -> Tuple[Path, Dict[str, Any]]:
    label, bbox = city_bbox(city_id)
    vv, vh, meta = fetch_vv_vh(bbox=bbox, size=size, days=days)
    meta["city_id"] = city_id
    meta["city_label"] = label
    out_dir = Path(output_dir or CACHE_DIR)
    out = save_chip(out_dir / f"{city_id}.npz", vv, vh, meta)
    return out, meta


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Fetch Morocco S1 VV/VH chip via CDSE")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--days", type=int, default=45)
    parser.add_argument("--city", type=str, default=None, help="City id from s1_cities.json")
    parser.add_argument("--all-cities", action="store_true", help="Fetch every city AOI")
    parser.add_argument(
        "--bbox",
        type=float,
        nargs=4,
        metavar=("WEST", "SOUTH", "EAST", "NORTH"),
        default=None,
        help="EPSG:4326 bbox (overrides --city)",
    )
    args = parser.parse_args(argv)

    if args.all_cities:
        cities = load_cities()["cities"]
        for city_id in cities:
            out, meta = fetch_city(city_id, size=args.size, days=args.days)
            print(
                f"OK [{city_id}] coverage={meta['coverage']:.2f} "
                f"flood_proxy_vh_mean={meta['vh_mean']:.3f} -> {out}"
            )
        print(f"Done — {len(cities)} cities. Watch CDSE Processing Units.")
        return

    if args.city:
        label, bbox = city_bbox(args.city)
        vv, vh, meta = fetch_vv_vh(bbox=bbox, size=args.size, days=args.days)
        meta["city_id"] = args.city
        meta["city_label"] = label
        out = save_chip(args.output or (CACHE_DIR / f"{args.city}.npz"), vv, vh, meta)
        print(
            f"OK — {label}  coverage={meta['coverage']:.2f}  "
            f"vv_mean={meta['vv_mean']:.3f} vh_mean={meta['vh_mean']:.3f}  -> {out}"
        )
        print(f"     window {meta['time_from']} .. {meta['time_to']}  bbox={meta['bbox']}")
        return

    bbox = args.bbox or list(DEFAULT_BBOX)
    output = args.output or DEFAULT_NPZ
    vv, vh, meta = fetch_vv_vh(bbox=bbox, size=args.size, days=args.days)
    out = save_chip(output, vv, vh, meta)
    print(
        f"OK — chip {vv.shape[0]}x{vv.shape[1]}  "
        f"vv_mean={vv.mean():.3f} vh_mean={vh.mean():.3f}  "
        f"coverage={meta['coverage']:.2f}  -> {out}"
    )
    print(f"     window {meta['time_from']} .. {meta['time_to']}  bbox={meta['bbox']}")


if __name__ == "__main__":
    main()
