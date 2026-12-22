from iso3166 import countries as iso3166_countries

from src.providers.strategy import DynamicLocationStrategy


def test_dynamic_strategy():
    countries = [iso3166_countries.get("US"), iso3166_countries.get("CA")]
    strategy = DynamicLocationStrategy(
        exclude_countries=countries,
    )

    assert countries not in strategy.countries


def test_dynamic_strategy_with_exclude_five_eyes():
    strategy = DynamicLocationStrategy(exclude_five_eyes=True)

    assert iso3166_countries.get("US") not in strategy.countries


def test_dynamic_strategy_with_exclude_nine_eyes():
    strategy = DynamicLocationStrategy(exclude_nine_eyes=True)

    assert iso3166_countries.get("US") not in strategy.countries


def test_dynamic_strategy_with_exclude_brics():
    strategy = DynamicLocationStrategy(exclude_brics=True)

    assert iso3166_countries.get("RU") not in strategy.countries
