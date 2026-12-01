from datetime import datetime

from app.utils import build_listing_title, format_price, mileage_band, slugify, vehicle_age


def test_format_price():
    assert format_price(12995) == "£12,995"
    assert format_price(None) == "POA"


def test_slugify():
    assert slugify("Smith & Sons Motors Ltd.") == "smith-sons-motors-ltd"
    assert slugify("  Bristol   Car Centre ") == "bristol-car-centre"


def test_mileage_band():
    assert mileage_band(9500) == "Under 10,000"
    assert mileage_band(45000) == "30,000 - 60,000"
    assert mileage_band(150000) == "Over 100,000"


def test_vehicle_age():
    assert vehicle_age(2018) == datetime.now().year - 2018


def test_build_listing_title():
    assert build_listing_title(2019, "Ford", "Fiesta", "Zetec") == "2019 Ford Fiesta Zetec"
    assert build_listing_title(2019, "Ford", "Fiesta") == "2019 Ford Fiesta"
