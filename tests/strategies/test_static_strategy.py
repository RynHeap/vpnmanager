from iso3166 import countries as iso3166_countries

from src.providers.strategy import StaticLocationStrategy


def test_static_strategy():
    strategy = StaticLocationStrategy(country=iso3166_countries.get("US"))

    assert iso3166_countries.get("US") == strategy.country
