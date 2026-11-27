# Copilot Instructions

## Project Overview
- This is a Flask weather dashboard. `app.py` creates the app, serves `templates/index.html`, and registers the API blueprint.
- Keep HTTP input validation and response handling in `routes/weather_routes.py`; keep Open-Meteo requests, normalization, and caching in `services/`.
- `services/weather_codes.py` is the shared WMO weather-code-to-description/icon mapping. Reuse it instead of duplicating condition mappings.
- `/api/weather` returns resolved location data, current conditions, today's outlook, and up to 24 hourly forecast entries. `/api/air-quality` takes latitude and longitude and returns AQI and particulate readings.
- Weather and air-quality data use separate five-minute in-memory caches. Keep air-quality failures independent so weather results remain available.
- The frontend is plain JavaScript and CSS in `static/`. Keep its API field names and units aligned with the service response.

## Implementation Guidelines
- Preserve existing JSON response shapes and include units when displaying measured values. Handle missing upstream values explicitly.
- Use request timeouts and translate upstream request failures into the existing API error responses; don't return success-shaped fallback data.
- Escape API- or user-derived strings before inserting them into HTML. Keep loading, error, and empty states accessible.
- Keep the dashboard usable on narrow screens and respect the existing reduced-motion preference.
- Add focused tests for new service or route behavior. Run them with `python -m unittest discover -s tests -v`; for frontend changes, also check JavaScript syntax and verify the affected UI when practical.
- Update the README when API behavior, setup, or user-facing features change. Avoid adding dependencies for changes that can use the existing Flask, requests, Python, or browser APIs.

## Efficiency Guidelines (reduce agent-mode credit usage)
- Do not re-read files that were just read or edited in this session unless the content may have changed externally.
- Batch independent read-only operations (searches, file reads) in parallel instead of one at a time.
- Avoid redundant verification: only run tests/builds after meaningful code changes, not after every small edit.
- Prefer targeted greps/semantic searches over broad directory listings or reading entire large files.
- Don't scaffold or explain unrequested features, alternatives, or extensive documentation unless asked.
- Keep responses concise; avoid restating code back in prose when a diff/file reference suffices.
- Avoid launching long-running dev servers or repeated terminal polling unless explicitly required to verify a change.
- When a plan or architecture is already agreed upon, proceed to implementation without re-confirming each step.