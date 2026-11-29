# Status
blocked

# Plan
Goal: Add `GET /version` returning `{"version":"1.0.0"}`.
Scope: `app.py`, `tests/test_health.py`, `README.md`, `docs/handoff.md`.
Task changed from the health endpoint to the approved version endpoint plan.

# Decisions
- Place the route beside `/health` in the app factory, following the existing pattern.
- Use pytest for verification because the implementation rules restrict test commands.
- The weather-service failure is outside the approved scope and cannot be fixed under this plan.
- The earlier pytest run was after the route was added, not a pre-change baseline.

# Done
- Added the version route.
- Added the status and JSON response test.
- Documented the version endpoint in the API section.
- Ran the permitted pytest command; the new test passed.

# Remaining
- Run the planned unittest command and establish a pre-change baseline when permitted.

# Next step
Obtain authorization for an in-scope follow-up plan to investigate the failing weather test and verify the baseline.

# Changes
- `app.py`: added `GET /version` returning `{"version": "1.0.0"}` beside `/health` in the prior session. The current entry point has `app.run(debug=True)`; this session did not modify it. No pre-task diff was available to verify whether debug changed earlier.
- `tests/test_health.py`: added `test_version_returns_version`, checking status 200 and the JSON body; the existing health test was not changed.
- `README.md`: added the `/version` API entry and response.
- `docs/handoff.md`: updated progress, evidence, and blockers.
- This lists the recorded task changes, not a verified full worktree diff; other pre-existing changes cannot be ruled out under the command restrictions.

# Test result
```text
Test session starts (platform: win32, Python 3.12.1, pytest 9.1.1, pytest-sugar 1.1.1)
rootdir: C:\githubfolder\work\openweatherapp
plugins: anyio-4.11.0, ansible-25.8.0, asyncio-1.4.0, cov-4.1.0, flask-1.3.0, plus-0.8.1, sugar-1.1.1, xdist-3.8.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function

 tests/test_health.py ✓✓                                                   40% ████
 tests/test_weather_service.py ✓                                           60% ██████

――――――― WeatherServiceTests.test_get_weather_includes_current_and_forecast_data ――――――――

self = <test_weather_service.WeatherServiceTests testMethod=test_get_weather_includes_current_and_forecast_data>
get = <MagicMock name='get' id='1546000216912'>
geocode_city = <MagicMock name='geocode_city' id='1546000318976'>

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
>       self.assertEqual(result["wind_direction"], 224)
E       AssertionError: 225 != 224

tests\test_weather_service.py:65: AssertionError

 tests/test_weather_service.py ⨯✓                                         100% ██████████
=============================== short test summary info ================================
FAILED tests/test_weather_service.py::WeatherServiceTests::test_get_weather_includes_current_and_forecast_data - AssertionError: 225 != 224

Results (6.04s):
       4 passed
       1 failed
         - tests/test_weather_service.py:12 WeatherServiceTests.test_get_weather_includes_current_and_forecast_data
```

The previous saved pytest run had 3 passes and the same weather-test failure. The new run has one additional pass, corresponding to the new version test; the aggregate results and failure match for the existing collected tests. Neither run establishes their pre-route status.

# Not done
- The plan's unittest command was not run because implementation rules prohibit it.
- The pre-change baseline and a complete worktree diff were not verified; earlier debug-setting changes cannot be ruled out.
- The out-of-scope weather-test failure remains unresolved.