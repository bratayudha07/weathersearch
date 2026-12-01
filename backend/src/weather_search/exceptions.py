class LocationNotFoundError(Exception):
    """Kota yang dicari tidak ada di hasil geocoding."""


class WeatherAPIError(Exception):
    """Open-Meteo tidak dapat dihubungi atau membalas dengan error."""
