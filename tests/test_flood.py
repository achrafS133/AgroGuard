"""Sample flood map. The U-Net loss is skipped unless torch is installed."""

import json
from pathlib import Path

import numpy as np
import pytest

from agroguard.satellite.flood.infer import build_map, build_previews, load_config, vh_dark_probability
from agroguard.satellite.flood.sample_chip import make_chip

ROOT = Path(__file__).resolve().parents[1]


def test_probability_is_half_on_the_threshold():
    probability = vh_dark_probability(np.array([[0.35]], dtype=np.float32), 0.35, 0.08)
    assert abs(float(probability.ravel()[0]) - 0.5) < 1e-5


def test_dark_vh_reads_as_water():
    probability = vh_dark_probability(np.array([[0.10], [0.80]], dtype=np.float32), 0.35, 0.08)
    assert float(probability[0, 0]) > 0.9
    assert float(probability[1, 0]) < 0.1


def test_threshold_recovers_the_sample_mask():
    _vv, vh, mask = make_chip()
    probability = vh_dark_probability(vh, 0.35, 0.08)
    water = mask.astype(bool)
    recall = (probability >= 0.5)[water].mean()
    assert recall > 0.9


def test_sample_map_is_a_grid():
    vv, vh, mask = make_chip()
    cfg = load_config()
    cfg["grid"] = 32
    payload = build_map(vv, vh, cfg, checkpoint=None, mask=mask)
    assert payload["method"] == "vh-threshold"
    assert payload["live_scene"] is False
    assert payload["height"] == 32
    assert len(payload["grid"][0]) == 32
    assert 0 < payload["flooded_fraction"] < 0.5
    previews = payload["previews"]
    assert previews["width"] == 32
    assert len(previews["combined"]["r"]) == 32


def test_build_previews_shapes():
    vv, vh, mask = make_chip(size=64)
    previews = build_previews(vv, vh, mask, 16)
    assert len(previews["vv"]) == 16
    assert len(previews["combined"]["b"][0]) == 16


def test_committed_command_center_map():
    path = ROOT / "web" / "flood_sample.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["width"] == 64 and data["height"] == 64
    assert data["method"] == "vh-threshold"
    assert data["live_scene"] is False
    assert len(data["grid"]) == 64
    assert data["flooded_fraction"] >= data["alert_fraction"]
    assert "previews" in data
    assert data["previews"]["width"] == 64


def test_bce_dice_is_near_zero_on_a_perfect_map():
    torch = pytest.importorskip("torch")
    from agroguard.satellite.flood.model import BCEDiceLoss

    logits = torch.full((1, 1, 8, 8), 20.0)
    target = torch.ones(1, 1, 8, 8)
    loss = float(BCEDiceLoss()(logits, target))
    assert loss < 0.05
