"""Write the sample flood map the command center reads.

A checkpoint uses the U-Net. Without one, water is the dark VH return:
probability rises as VH falls below the configured threshold.
"""

import argparse
import json
from pathlib import Path

import numpy as np

from agroguard.satellite.flood.sample_chip import CHIP_PATH, load_chip

PACKAGE = Path(__file__).resolve().parent
CONFIG_PATH = PACKAGE / "config.yaml"
DEFAULT_JSON = PACKAGE.parents[2] / "web" / "flood_sample.json"
LIVE_JSON = PACKAGE.parents[2] / "web" / "flood_live.json"

DEFAULTS = {
    "size": 256,
    "grid": 64,
    "vh_threshold": 0.35,
    "temperature": 0.08,
    "cutoff": 0.5,
    "alert_fraction": 0.10,
    "encoder": "resnet34",
    "encoder_weights": None,
}


def load_config(path=None):
    cfg = dict(DEFAULTS)
    path = Path(path or CONFIG_PATH)
    if not path.exists():
        return cfg
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        cfg[key.strip()] = _coerce(value.strip())
    return cfg


def _coerce(value):
    if value in ("null", "none", "None", ""):
        return None
    try:
        number = float(value)
    except ValueError:
        return value
    if number.is_integer() and "." not in value:
        return int(number)
    return number


def vh_dark_probability(vh, threshold, temperature):
    """High when VH is below the water line. At the threshold, p = 0.5."""
    scaled = (threshold - vh) / temperature
    return (1 / (1 + np.exp(-scaled))).astype(np.float32)


def block_mean(array, out_size):
    factor = array.shape[0] // out_size
    trimmed = array[: out_size * factor, : out_size * factor]
    return trimmed.reshape(out_size, factor, out_size, factor).mean(axis=(1, 3))


def unet_probability(vv, vh, checkpoint, cfg):
    import torch

    from agroguard.satellite.flood.model import build_unet

    model = build_unet(encoder=cfg["encoder"], encoder_weights=None, in_channels=2, classes=1)
    state = torch.load(checkpoint, map_location="cpu")
    model.load_state_dict(state["state_dict"])
    model.eval()
    image = np.stack([vv, vh], axis=0)[None, ...].astype(np.float32)
    with torch.no_grad():
        logits = model(torch.from_numpy(image))
        probs = torch.sigmoid(logits)[0, 0].numpy()
    return probs.astype(np.float32)


def build_previews(vv, vh, mask, out_size):
    """Downsampled VV, VH, RGB composite, and mask for the /0.7 strip (ETCI-style)."""
    out_size = int(out_size)
    vv_g = block_mean(vv.astype(np.float32), out_size)
    vh_g = block_mean(vh.astype(np.float32), out_size)
    mask_g = block_mean(mask.astype(np.float32), out_size)
    scale = 0.98
    red = np.clip(vv_g / scale, 0, 1)
    green = np.clip(vh_g / scale, 0, 1)
    blue = np.clip((vv_g + vh_g) * 0.5 / scale, 0, 1)
    return {
        "width": out_size,
        "height": out_size,
        "vv": np.round(vv_g, 3).tolist(),
        "vh": np.round(vh_g, 3).tolist(),
        "combined": {
            "r": np.round(red, 3).tolist(),
            "g": np.round(green, 3).tolist(),
            "b": np.round(blue, 3).tolist(),
        },
        "mask": np.round(mask_g, 3).tolist(),
    }


def build_map(vv, vh, cfg, checkpoint=None, mask=None):
    method = "vh-threshold"
    if checkpoint and Path(checkpoint).exists():
        probability = unet_probability(vv, vh, checkpoint, cfg)
        method = "unet"
    else:
        probability = vh_dark_probability(vh, cfg["vh_threshold"], cfg["temperature"])
    flooded = probability >= cfg["cutoff"]
    grid_size = int(cfg["grid"])
    grid = block_mean(probability, grid_size)
    # Live chips have no labeled mask — show the predicted water map in the MASQUE panel.
    preview_mask = mask
    if preview_mask is None or float(np.asarray(preview_mask).mean()) < 1e-6:
        preview_mask = flooded.astype(np.float32)
    payload = {
        "label": "sample",
        "live_scene": False,
        "method": method,
        "width": int(grid.shape[1]),
        "height": int(grid.shape[0]),
        "cutoff": float(cfg["cutoff"]),
        "alert_fraction": float(cfg["alert_fraction"]),
        "vh_threshold": float(cfg["vh_threshold"]),
        "flooded_fraction": float(flooded.mean()),
        "peak_probability": float(probability.max()),
        "grid": np.round(grid, 3).tolist(),
        "previews": build_previews(vv, vh, preview_mask, grid_size),
    }
    return payload


def write_flood_json(output=None, checkpoint=None, config=None, chip=None, live=False):
    cfg = load_config(config)
    chip_path = Path(chip) if chip else CHIP_PATH
    vv, vh, mask = load_chip(chip_path)
    # Live chips: fixed normalized VH water line (adaptive percentiles made every city ~25%).
    if chip or live:
        cfg = dict(cfg)
        cfg["vh_threshold"] = float(cfg.get("live_vh_threshold", 0.22))
    payload = build_map(vv, vh, cfg, checkpoint=checkpoint, mask=mask)
    if live or chip:
        city_stem = chip_path.stem if chip_path else "live"
        payload["label"] = city_stem
        payload["live_scene"] = True
        payload["chip"] = str(chip_path)
        payload["vh_threshold"] = float(cfg["vh_threshold"])
        payload["vh_mean"] = float(np.mean(vh))
        payload["vv_mean"] = float(np.mean(vv))
    output = Path(output or DEFAULT_JSON)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return payload


def _infer_one(city_id, checkpoint, config, web_dir):
    from agroguard.satellite.fetch_s1 import fetch_city

    chip, meta = fetch_city(city_id)
    out = web_dir / f"flood_live_{city_id}.json"
    payload = write_flood_json(out, checkpoint, config, chip=chip, live=True)
    payload["city_id"] = city_id
    payload["city_label"] = meta.get("city_label", city_id)
    payload["bbox"] = meta.get("bbox")
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(
        f"[{city_id}] {payload['method']} flooded={payload['flooded_fraction']:.3f} -> {out}"
    )
    return {
        "id": city_id,
        "label": payload["city_label"],
        "flooded_fraction": payload["flooded_fraction"],
        "file": out.name,
        "bbox": payload["bbox"],
        "live_scene": True,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the sample flood map JSON.")
    parser.add_argument("--output", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--checkpoint", type=Path, default=None)
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    parser.add_argument("--chip", type=Path, default=None, help="npz chip (vv/vh/mask)")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Fetch S1 chip via CDSE then write web/flood_live.json",
    )
    parser.add_argument("--city", type=str, default="sebou", help="City id from s1_cities.json")
    parser.add_argument(
        "--all-cities",
        action="store_true",
        help="Fetch+infer every city in s1_cities.json (uses Processing Units)",
    )
    args = parser.parse_args(argv)
    chip = args.chip
    output = args.output
    web_dir = DEFAULT_JSON.parent

    if args.all_cities:
        from agroguard.satellite.fetch_s1 import load_cities

        index = []
        for city_id in load_cities()["cities"]:
            index.append(_infer_one(city_id, args.checkpoint, args.config, web_dir))
        index_path = web_dir / "flood_cities.json"
        index_path.write_text(json.dumps({"cities": index}, indent=2), encoding="utf-8")
        # Default map = first city (or sebou if present)
        preferred = next((c for c in index if c["id"] == "sebou"), index[0])
        LIVE_JSON.write_text(
            (web_dir / preferred["file"]).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        print(f"Index -> {index_path} ({len(index)} cities). Active map -> {LIVE_JSON.name}")
        return

    if args.live:
        from agroguard.satellite.fetch_s1 import fetch_city

        chip, meta = fetch_city(args.city)
        print(f"fetched [{args.city}] coverage={meta['coverage']:.2f} -> {chip}")
        if output == DEFAULT_JSON:
            output = LIVE_JSON if args.city == "sebou" else web_dir / f"flood_live_{args.city}.json"
    payload = write_flood_json(
        output, args.checkpoint, args.config, chip=chip, live=bool(args.live or chip)
    )
    if args.live or chip:
        payload["city_id"] = args.city
        Path(output).write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"{payload['method']}  flooded={payload['flooded_fraction']:.3f}  -> {output}")


if __name__ == "__main__":
    main()
