from agroguard.satellite.fetch_s1 import city_bbox, load_cities


def test_cities_config_has_core_markets():
    cities = load_cities()["cities"]
    for key in ("sebou", "casa", "rabat", "agadir"):
        assert key in cities
        assert len(cities[key]["bbox"]) == 4


def test_city_bbox_lookup():
    label, bbox = city_bbox("casa")
    assert "Casablanca" in label
    assert bbox[0] < bbox[2] and bbox[1] < bbox[3]
