from iso3166 import Country, countries

VPN_MANAGER_INTERFACE = "nordlynx"

FIVE_EYES: frozenset[Country] = frozenset(
    countries.get(code) for code in ["AU", "CA", "NZ", "GB", "US"]
)

NINE_EYES: frozenset[Country] = frozenset(
    countries.get(code)
    for code in ["AU", "CA", "NZ", "GB", "US", "DK", "FR", "NL", "NO"]
)

BRICS: frozenset[Country] = frozenset(
    countries.get(code)
    for code in ["BR", "RU", "IN", "CN", "ZA", "EG", "ET", "IR", "SA", "AE"]
)
