"""Re-infer flood_live_*.json from cached S1 chips (no CDSE re-fetch)."""

from __future__ import annotations

import json
from pathlib import Path

from agroguard.satellite.fetch_s1 import CACHE_DIR, load_cities
from agroguard.satellite.flood.infer import LIVE_JSON, write_flood_json

WEB = Path(__file__).resolve().parents[1] / "web"


def main() -> None:
    cities = load_cities()["cities"]
    index = []
    for city_id, entry in cities.items():
        chip = CACHE_DIR / f"{city_id}.npz"
        if not chip.exists() and city_id == "sebou":
            chip = CACHE_DIR / "morocco_sebou.npz"
        if not chip.exists():
            print(f"skip {city_id}: missing {chip.name}")
            continue
        out = WEB / f"flood_live_{city_id}.json"
        payload = write_flood_json(out, chip=chip, live=True)
        payload["city_id"] = city_id
        payload["city_label"] = entry["label"]
        payload["bbox"] = entry["bbox"]
        out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
        index.append(
            {
                "id": city_id,
                "label": entry["label"],
                "flooded_fraction": payload["flooded_fraction"],
                "file": out.name,
                "bbox": entry["bbox"],
                "live_scene": True,
                "vh_mean": payload.get("vh_mean"),
            }
        )
        print(f"[{city_id}] flooded={payload['flooded_fraction']:.3f} vh_mean={payload.get('vh_mean'):.3f} -> {out.name}")

    index_path = WEB / "flood_cities.json"
    index_path.write_text(json.dumps({"cities": index}, indent=2), encoding="utf-8")
    preferred = next((c for c in index if c["id"] == "sebou"), index[0])
    LIVE_JSON.write_text((WEB / preferred["file"]).read_text(encoding="utf-8"), encoding="utf-8")
    print(f"index -> {index_path.name}; active -> {LIVE_JSON.name} ({preferred['id']})")


if __name__ == "__main__":
    main()
