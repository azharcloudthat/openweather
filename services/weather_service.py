"""Fetches and normalizes current weather from Open-Meteo's forecast API."""

import requests

from services.geocode_service import geocode_city, CityNotFoundError
from services.weather_codes import describe
from services.cache import TTLCache

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

_cache = TTLCache(ttl_seconds=300)
_air_quality_cache = TTLCache(ttl_seconds=300)


class WeatherServiceError(Exception):
    pass


def get_weather(city, unit="celsius"):
    cache_key = (city.strip().lower(), unit)
    cached = _cache.get(cache_key)
    if cached is not None:
        return cached

    location = geocode_city(city)

    try:
        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,apparent_temperature,relative_humidity_2m,"
                    "precipitation,cloud_cover,pressure_msl,is_day,weather_code,"
                    "wind_speed_10m,wind_direction_10m,wind_gusts_10m"
                ),
                "hourly": "temperature_2m,precipitation_probability,weather_code",
                "daily": (
                    "temperature_2m_max,temperature_2m_min,"
                    "precipitation_probability_max,uv_index_max,sunrise,sunset,weather_code"
                ),
                "forecast_days": 2,
                "temperature_unit": unit,
                "wind_speed_unit": "kmh",
                "timezone": "auto",
            },
            timeout=5,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherServiceError("Unable to reach weather service") from exc

    data = response.json()
    current = data.get("current", {})
    current_units = data.get("current_units", {})
    weather_info = describe(current.get("weather_code"))
    hourly = data.get("hourly", {})
    hourly_times = hourly.get("time", [])
    current_time = str(current.get("time", ""))
    hourly_start = next(
        (
            index
            for index, timestamp in enumerate(hourly_times)
            if current_time and timestamp >= current_time
        ),
        len(hourly_times),
    )
    hourly_forecast = []
    for index in range(hourly_start, min(hourly_start + 24, len(hourly_times))):
        hourly_code = hourly.get("weather_code", [])[index]
        hourly_info = describe(hourly_code)
        hourly_forecast.append({
            "time": hourly_times[index],
            "temperature": hourly.get("temperature_2m", [])[index],
            "precipitation_probability": hourly.get("precipitation_probability", [])[index],
            "description": hourly_info["description"],
            "icon": hourly_info["icon"],
        })

    daily = data.get("daily", {})
    daily_units = data.get("daily_units", {})
    today = None
    if daily.get("time"):
        daily_info = describe(daily.get("weather_code", [None])[0])
        today = {
            "date": daily["time"][0],
            "temperature_max": daily.get("temperature_2m_max", [None])[0],
            "temperature_min": daily.get("temperature_2m_min", [None])[0],
            "precipitation_probability": daily.get("precipitation_probability_max", [None])[0],
            "uv_index_max": daily.get("uv_index_max", [None])[0],
            "sunrise": daily.get("sunrise", [None])[0],
            "sunset": daily.get("sunset", [None])[0],
            "description": daily_info["description"],
            "icon": daily_info["icon"],
            "temperature_unit": daily_units.get("temperature_2m_max", "°C"),
        }

    result = {
        "city": location["name"],
        "country": location["country"],
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "timezone": data.get("timezone"),
        "observation_time": current.get("time"),
        "temperature": current.get("temperature_2m"),
        "apparent_temperature": current.get("apparent_temperature"),
        "humidity": current.get("relative_humidity_2m"),
        "precipitation": current.get("precipitation"),
        "cloud_cover": current.get("cloud_cover"),
        "pressure": current.get("pressure_msl"),
        "is_day": current.get("is_day"),
        "wind_speed": current.get("wind_speed_10m"),
        "wind_direction": current.get("wind_direction_10m"),
        "wind_gusts": current.get("wind_gusts_10m"),
        "description": weather_info["description"],
        "icon": weather_info["icon"],
        "units": {
            "temperature": current_units.get("temperature_2m", "°C"),
            "precipitation": current_units.get("precipitation", "mm"),
            "wind_speed": current_units.get("wind_speed_10m", "km/h"),
            "pressure": current_units.get("pressure_msl", "hPa"),
        },
        "hourly_forecast": hourly_forecast,
        "today": today,
    }

    _cache.set(cache_key, result)
    return result


def get_air_quality(latitude, longitude):
    cache_key = (round(latitude, 3), round(longitude, 3))
    cached = _air_quality_cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        response = requests.get(
            AIR_QUALITY_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "us_aqi,european_aqi,pm10,pm2_5",
                "timezone": "auto",
            },
            timeout=5,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherServiceError("Unable to reach air quality service") from exc

    data = response.json()
    current = data.get("current", {})
    units = data.get("current_units", {})
    result = {
        "time": current.get("time"),
        "us_aqi": current.get("us_aqi"),
        "european_aqi": current.get("european_aqi"),
        "pm10": current.get("pm10"),
        "pm2_5": current.get("pm2_5"),
        "units": {
            "pm10": units.get("pm10", "μg/m³"),
            "pm2_5": units.get("pm2_5", "μg/m³"),
        },
    }

    _air_quality_cache.set(cache_key, result)
    return result
