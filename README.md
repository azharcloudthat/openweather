# Weather Dashboard

A Flask weather dashboard by Azhar. Search for a city to view current conditions, a daily outlook, the next 24 hours, and air-quality readings. Weather and geocoding data are provided by [Open-Meteo](https://open-meteo.com/).
Demo CI workflow
Failre workflow added
wORKFLOW COORECTED
merged333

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

## Deploy to Azure App Service

These steps deploy the Flask app to **Azure App Service on Linux** using the Azure CLI. You need an Azure subscription and the [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) installed. App Service resources may incur charges.

1. Sign in and create a resource group, Linux App Service plan, and web app. Replace `<app-name>` with a globally unique name, and change the region if needed:

   ```bash
   az login
   az group create --name openweather-rg --location eastus
   az appservice plan create --name openweather-plan --resource-group openweather-rg --sku B1 --is-linux
   az webapp create --name <app-name> --resource-group openweather-rg --plan openweather-plan --runtime "PYTHON:3.14"
   ```

   Check currently supported Python runtimes with `az webapp list-runtimes --os-type linux --runtime python --output table` and select one that suits your app.

2. Enable build automation so App Service installs dependencies from `requirements.txt`:

   ```bash
   az webapp config appsettings set --name <app-name> --resource-group openweather-rg --settings SCM_DO_BUILD_DURING_DEPLOYMENT=true
   ```

3. From the project root, create a ZIP containing the application files. In PowerShell:

   ```powershell
   Compress-Archive -Path app.py, requirements.txt, routes, services, static, templates -DestinationPath deploy.zip -Force
   ```

   The ZIP must contain these files and folders at its root, not inside an extra parent directory.

4. Deploy the ZIP:

   ```bash
   az webapp deploy --name <app-name> --resource-group openweather-rg --src-path deploy.zip --type zip
   ```

5. Open `https://<app-name>.azurewebsites.net` and check that the dashboard loads. The `app.py` file and `app` WSGI object are in the expected locations, so no custom startup command is needed. If the app does not start, stream its container logs:

   ```bash
   az webapp log config --name <app-name> --resource-group openweather-rg --docker-container-logging filesystem
   az webapp log tail --name <app-name> --resource-group openweather-rg
   ```

When you no longer need the deployment, delete its Azure resources in the portal or run `az group delete --name openweather-rg --yes` **only if the resource group contains no other resources you want to keep**. See the [Azure App Service Python quickstart](https://learn.microsoft.com/azure/app-service/quickstart-python) for other deployment options.

## API

### `GET /health`

Returns `{"status":"ok"}` when the application is running. This liveness check does not verify upstream services.

### `GET /version`

Returns `{"version":"1.0.0"}`.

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
