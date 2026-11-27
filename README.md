# Weather Dashboard

A Flask weather dashboard by Azhar. Search for a city to view current conditions, a daily outlook, the next 24 hours, and air-quality readings. Weather and geocoding data are provided by [Open-Meteo](https://open-meteo.com/).

## Features

- Search weather by city
- Current temperature, feels-like temperature, humidity, precipitation, cloud cover, wind direction and gusts, and pressure
- Today’s high and low, precipitation chance, UV index, sunrise, and sunset
- Scrollable 24-hour temperature and precipitation-probability forecast
- US and European Air Quality Index, with PM2.5 and PM10 readings
- Weather-responsive themes and layouts for mobile screens
- Five-minute in-memory caching for weather and air-quality responses

## Requirements

- Python 3.9 or later
- `pip`

## Setup and run

1. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Start the Flask app:

   ```bash
   python app.py
   ```

3. Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/) in your browser.

## API

### `GET /api/weather`

Looks up a city and returns current conditions, today’s outlook, and up to 24 hourly forecast entries.

| Parameter | Required | Description |
| --- | --- | --- |
| `city` | Yes | City name to search for |
| `unit` | No | `celsius` (default) or `fahrenheit`; `f` is also accepted |

Example:

```bash
curl "http://127.0.0.1:5000/api/weather?city=London&unit=celsius"
```

The response includes the resolved city and country, local timezone, current weather values and units, a `today` outlook object, and an `hourly_forecast` array.

### `GET /api/air-quality`

Returns current air-quality readings for coordinates supplied by the weather response.

| Parameter | Required | Description |
| --- | --- | --- |
| `latitude` | Yes | Latitude from `/api/weather` |
| `longitude` | Yes | Longitude from `/api/weather` |

Example:

```bash
curl "http://127.0.0.1:5000/api/air-quality?latitude=51.5072&longitude=-0.1276"
```

The response includes US and European AQI, PM2.5, PM10, and the available measurement units. The dashboard can still display weather if the air-quality service is unavailable.

Both endpoints return JSON errors for invalid or unavailable requests.

## Tests

Run the weather-service tests with:

```bash
python -m unittest discover -s tests -v
```

## Project structure

- `app.py` — Flask application entry point
- `routes/weather_routes.py` — Weather and air-quality API routes
- `services/` — Open-Meteo clients, weather-code mapping, and caching
- `templates/index.html` — Dashboard page
- `static/` — Frontend JavaScript and CSS
- `tests/` — Weather-service tests
