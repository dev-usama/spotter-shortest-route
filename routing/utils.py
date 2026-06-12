import requests
from geopy.geocoders import Nominatim

def geocode_address(address_str):
    geolocator = Nominatim(user_agent="routing")
    try:
        location = geolocator.geocode(address_str)
        if location:
            return location.latitude, location.longitude
    except Exception:
        pass
    return None