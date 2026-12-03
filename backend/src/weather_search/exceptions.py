class LocationNotFoundError(Exception):
    """Kota yang dicari tidak ada di hasil geocoding."""


class WeatherAPIError(Exception):
    """Open-Meteo tidak dapat dihubungi atau membalas dengan error."""


class WatchlistItemNotFoundError(Exception):
    """Id daftar pantau tidak ada di database."""


class WatchlistConflictError(Exception):
    """Permintaan bentrok dengan isi daftar: kota ganda atau batas jumlah terlampaui."""
