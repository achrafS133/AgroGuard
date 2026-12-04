"""Offline tests for Sentinel-1 Process API request builder."""

from agroguard.satellite.fetch_s1 import DEFAULT_BBOX, build_request


def test_build_request_bbox_and_bands():
    body = build_request(DEFAULT_BBOX, size=128, time_from="2026-01-01T00:00:00Z", time_to="2026-01-31T23:59:59Z")
    assert body["input"]["data"][0]["type"] == "sentinel-1-grd"
    assert body["output"]["width"] == 128
    assert "VV" in body["evalscript"] and "VH" in body["evalscript"]
    assert body["input"]["bounds"]["bbox"][0] == DEFAULT_BBOX[0]
