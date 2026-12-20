from astral import LocationInfo
from astral.geocoder import database, lookup

def _lookup_astral(city_name):
    try:
        loc = lookup(city_name, database())
        return loc.name, loc.region, loc.latitude, loc.longitude, loc.timezone
    except KeyError:
        return None

def _lookup_nominatim(city_name):
    try:
        from geopy.geocoders import Nominatim
        from timezonefinder import TimezoneFinder
    except ImportError:
        return None

    geolocator = Nominatim(user_agent="hebrew_calendar_generator")
    geo = geolocator.geocode(city_name, timeout=10)
    if not geo:
        return None

    tz_name = TimezoneFinder().timezone_at(lat=geo.latitude, lng=geo.longitude)
    if not tz_name:
        return None
    return city_name, "", geo.latitude, geo.longitude, tz_name

def resolve_location(city_name=None, lat=None, lon=None, tz=None):
    """
    Resolves a LocationInfo object from --city or explicit --lat/--lon coordinates.
    """
    if city_name:
        found = _lookup_astral(city_name) or _lookup_nominatim(city_name)
        if not found:
            raise ValueError(
                f"Could not resolve city '{city_name}'. "
                "Install geopy + timezonefinder for smaller towns, or pass --lat and --lon."
            )
        name, region, found_lat, found_lon, found_tz = found
        return LocationInfo(
            name=name,
            region=region,
            timezone=tz or found_tz,
            latitude=lat if lat is not None else found_lat,
            longitude=lon if lon is not None else found_lon,
        )

    if lat is None or lon is None:
        raise ValueError("You must specify either --city or both --lat and --lon.")

    if tz is None:
        try:
            from timezonefinder import TimezoneFinder
            tz = TimezoneFinder().timezone_at(lat=lat, lng=lon)
        except ImportError:
            pass

    if not tz:
        raise ValueError(
            "Could not determine timezone automatically. "
            "Install timezonefinder or pass --tz explicitly (e.g., --tz America/New_York)."
        )

    return LocationInfo(
        name="Custom",
        region="",
        timezone=tz,
        latitude=lat,
        longitude=lon,
    )
