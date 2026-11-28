import unittest
from unittest.mock import Mock, patch

from services import weather_service


class WeatherServiceTests(unittest.TestCase):
    def setUp(self):
        weather_service._cache._store.clear()
        weather_service._air_quality_cache._store.clear()

    @patch("services.weather_service.geocode_city")
    @patch("services.weather_service.requests.get")
    def test_get_weather_includes_current_and_forecast_data(self, get, geocode_city):
        geocode_city.return_value = {
            "latitude": 51.5,
            "longitude": -0.1,
            "name": "London",
            "country": "United Kingdom",
        }
        response = Mock()
        response.json.return_value = {
            "timezone": "Europe/London",
            "current": {
                "time": "2026-11-27T10:15",
                "temperature_2m": 12.0,
                "apparent_temperature": 10.0,
                "relative_humidity_2m": 70,
                "precipitation": 0.1,
                "cloud_cover": 45,
                "pressure_msl": 1015.0,
                "is_day": 1,
                "weather_code": 2,
                "wind_speed_10m": 8.0,
                "wind_direction_10m": 225,
                "wind_gusts_10m": 15.0,
            },
            "current_units": {"temperature_2m": "°C", "wind_speed_10m": "km/h"},
            "hourly": {
                "time": ["2026-11-27T10:00", "2026-11-27T11:00"],
                "temperature_2m": [12.0, 13.0],
                "precipitation_probability": [10, 20],
                "weather_code": [2, 3],
            },
            "daily": {
                "time": ["2026-11-27"],
                "temperature_2m_max": [14.0],
                "temperature_2m_min": [8.0],
                "precipitation_probability_max": [30],
                "uv_index_max": [2.4],
                "sunrise": ["2026-11-27T07:30"],
                "sunset": ["2026-11-27T16:00"],
                "weather_code": [3],
            },
            "daily_units": {"temperature_2m_max": "°C"},
        }
        response.raise_for_status.return_value = None
        get.return_value = response

        result = weather_service.get_weather("London")

        self.assertEqual(result["city"], "London")
        self.assertEqual(result["country"], "United Kingdom")
        self.assertEqual(result["apparent_temperature"], 10.0)
        self.assertEqual(result["wind_direction"], 225)
        self.assertEqual(result["hourly_forecast"][0]["time"], "2026-11-27T11:00")
        self.assertEqual(result["today"]["temperature_max"], 14.0)
        params = get.call_args.kwargs["params"]
        self.assertIn("wind_gusts_10m", params["current"])
        self.assertIn("precipitation_probability", params["hourly"])
        self.assertIn("uv_index_max", params["daily"])

    @patch("services.weather_service.geocode_city")
    @patch("services.weather_service.requests.get")
    def test_get_weather_omits_hourly_entries_before_current_time(self, get, geocode_city):
        geocode_city.return_value = {
            "latitude": 51.5,
            "longitude": -0.1,
            "name": "London",
            "country": "United Kingdom",
        }
        response = Mock()
        response.json.return_value = {
            "current": {"time": "2026-11-27T12:15"},
            "hourly": {
                "time": ["2026-11-27T10:00", "2026-11-27T11:00", "2026-11-27T12:00"],
                "temperature_2m": [12.0, 13.0, 14.0],
                "precipitation_probability": [10, 20, 30],
                "weather_code": [2, 3, 3],
            },
        }
        response.raise_for_status.return_value = None
        get.return_value = response

        result = weather_service.get_weather("London")

        self.assertEqual(result["hourly_forecast"], [])

    @patch("services.weather_service.requests.get")
    def test_get_air_quality_returns_aqi_and_particle_values(self, get):
        response = Mock()
        response.json.return_value = {
            "current": {
                "time": "2026-11-27T10:00",
                "us_aqi": 24,
                "european_aqi": 18,
                "pm10": 6.2,
                "pm2_5": 3.1,
            },
            "current_units": {"pm10": "μg/m³", "pm2_5": "μg/m³"},
        }
        response.raise_for_status.return_value = None
        get.return_value = response

        result = weather_service.get_air_quality(51.5, -0.1)

        self.assertEqual(result["us_aqi"], 24)
        self.assertEqual(result["pm2_5"], 3.1)
        self.assertEqual(result["units"]["pm10"], "μg/m³")


if __name__ == "__main__":
    unittest.main()
