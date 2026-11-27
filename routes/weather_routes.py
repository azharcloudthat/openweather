"""Weather API routes."""

import math

from flask import Blueprint, jsonify, request

from services.geocode_service import CityNotFoundError
from services.weather_service import get_air_quality, get_weather, WeatherServiceError

weather_bp = Blueprint("weather", __name__)


@weather_bp.route("/api/weather")
def weather():
    city = request.args.get("city", "").strip()
    unit = request.args.get("unit", "celsius")
    if unit == "f":
        unit = "fahrenheit"

    if not city:
        return jsonify({"error": "City parameter is required"}), 400

    try:
        data = get_weather(city, unit=unit)
    except CityNotFoundError:
        return jsonify({"error": f"City '{city}' not found"}), 404
    except WeatherServiceError:
        return jsonify({"error": "Weather service is currently unavailable"}), 502

    return jsonify(data), 200


@weather_bp.route("/api/air-quality")
def air_quality():
    try:
        latitude = float(request.args.get("latitude", ""))
        longitude = float(request.args.get("longitude", ""))
    except ValueError:
        return jsonify({"error": "Valid latitude and longitude are required"}), 400

    if (
        not math.isfinite(latitude)
        or not math.isfinite(longitude)
        or not -90 <= latitude <= 90
        or not -180 <= longitude <= 180
    ):
        return jsonify({"error": "Latitude or longitude is out of range"}), 400

    try:
        data = get_air_quality(latitude, longitude)
    except WeatherServiceError:
        return jsonify({"error": "Air quality service is currently unavailable"}), 502

    return jsonify(data), 200
