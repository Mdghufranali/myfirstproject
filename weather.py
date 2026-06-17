import requests
from datetime import datetime


def get_current_time():
    """Returns the current time as a formatted string."""
    return datetime.now().strftime("%I:%M:%S %p")


def get_current_date():
    """Returns the current date as a formatted string."""
    return datetime.now().strftime("%A, %B %d, %Y")


def get_temperature(latitude=40.7128, longitude=-74.0060, city="New York"):
    """
    Fetches current temperature from Open-Meteo API (free, no API key required).
    Defaults to New York coordinates.
    Returns a dict with temperature info or raises an exception on failure.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current_weather": True,
        "temperature_unit": "fahrenheit",
    }
    response = requests.get(url, params=params, timeout=5)
    response.raise_for_status()
    data = response.json()
    temp_f = data["current_weather"]["temperature"]
    temp_c = round((temp_f - 32) * 5 / 9, 1)
    return {
        "city": city,
        "temperature_f": temp_f,
        "temperature_c": temp_c,
    }


def get_weather_safe(latitude=40.7128, longitude=-74.0060, city="New York"):
    """
    Wrapper that returns weather data or a fallback dict on any error.
    """
    try:
        return get_temperature(latitude, longitude, city)
    except Exception:
        return {
            "city": city,
            "temperature_f": None,
            "temperature_c": None,
            "error": "Unable to fetch temperature",
        }
