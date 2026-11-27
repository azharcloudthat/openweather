const cityInput = document.getElementById('city-input');
const getWeatherBtn = document.getElementById('get-weather-btn');
const resultsEl = document.getElementById('results');
document.getElementById('copyright-year').textContent = new Date().getFullYear();

const THEME_CLASSES = ['theme-clear', 'theme-cloudy', 'theme-rain', 'theme-storm', 'theme-snow', 'theme-night'];
const TEMP_CLASSES = ['temp-cold', 'temp-mild', 'temp-warm', 'temp-hot'];
let activeRequestId = 0;

// maps a condition description to one of the CSS sky-theme classes
function themeFromDescription(description) {
    const text = description.toLowerCase();
    if (text.includes('thunderstorm')) return 'theme-storm';
    if (text.includes('snow')) return 'theme-snow';
    if (text.includes('rain') || text.includes('drizzle')) return 'theme-rain';
    if (text.includes('overcast') || text.includes('cloud') || text.includes('fog')) return 'theme-cloudy';
    return 'theme-clear';
}

// maps temperature (°C) to a warmth class driving accent color intensity
function tempClassFromCelsius(temp) {
    if (temp <= 5) return 'temp-cold';
    if (temp <= 18) return 'temp-mild';
    if (temp <= 28) return 'temp-warm';
    return 'temp-hot';
}

function applyTheme(description, temperature, isDay) {
    document.body.classList.remove(...THEME_CLASSES, ...TEMP_CLASSES);
    const weatherTheme = Number(isDay) === 0 ? 'theme-night' : themeFromDescription(description);
    document.body.classList.add(weatherTheme, tempClassFromCelsius(temperature));
}

function escapeHtml(value) {
    return String(value ?? '').replace(/[&<>"']/g, (character) => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;',
    })[character]);
}

function formatValue(value, unit = '', decimals = 0) {
    if (value === null || value === undefined || !Number.isFinite(Number(value))) return '—';
    const formatted = Number(value).toFixed(decimals);
    return unit ? `${formatted} ${unit}` : formatted;
}

function formatLocalTime(value) {
    return value ? escapeHtml(String(value).slice(11, 16)) : '—';
}

function compassDirection(degrees) {
    if (degrees === null || degrees === undefined || !Number.isFinite(Number(degrees))) return '—';
    return ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][Math.round(Number(degrees) / 45) % 8];
}

function aqiLevel(value) {
    if (value === null || value === undefined || !Number.isFinite(Number(value))) {
        return { label: 'Unavailable', className: 'aqi-unavailable' };
    }
    const aqi = Number(value);
    if (aqi <= 50) return { label: 'Good', className: 'aqi-good' };
    if (aqi <= 100) return { label: 'Moderate', className: 'aqi-moderate' };
    if (aqi <= 150) return { label: 'Sensitive groups', className: 'aqi-sensitive' };
    if (aqi <= 200) return { label: 'Unhealthy', className: 'aqi-unhealthy' };
    if (aqi <= 300) return { label: 'Very unhealthy', className: 'aqi-very-unhealthy' };
    return { label: 'Hazardous', className: 'aqi-hazardous' };
}

function renderWeather(data) {
    const units = data.units || {};
    const location = [data.city, data.country].filter(Boolean).map(escapeHtml).join(', ');
    const hourly = Array.isArray(data.hourly_forecast) ? data.hourly_forecast : [];
    const today = data.today;
    const hourlyCards = hourly.map((hour) => `
        <div class="hour-card">
            <span class="hour-time">${formatLocalTime(hour.time)}</span>
            <span class="hour-icon" aria-hidden="true">${escapeHtml(hour.icon)}</span>
            <strong>${formatValue(hour.temperature, units.temperature)}</strong>
            <span class="hour-rain">💧 ${formatValue(hour.precipitation_probability, '%')}</span>
        </div>
    `).join('');
    const todayContent = today ? `
        <div class="today-condition">
            <span aria-hidden="true">${escapeHtml(today.icon)}</span>
            <span>${escapeHtml(today.description)}</span>
        </div>
        <div class="today-grid">
            <div class="today-item"><span>High / low</span><strong>${formatValue(today.temperature_max, today.temperature_unit)} / ${formatValue(today.temperature_min, today.temperature_unit)}</strong></div>
            <div class="today-item"><span>Rain chance</span><strong>${formatValue(today.precipitation_probability, '%')}</strong></div>
            <div class="today-item"><span>UV index max</span><strong>${formatValue(today.uv_index_max)}</strong></div>
            <div class="today-item"><span>Sunrise</span><strong>${formatLocalTime(today.sunrise)}</strong></div>
            <div class="today-item"><span>Sunset</span><strong>${formatLocalTime(today.sunset)}</strong></div>
        </div>
    ` : '<p class="data-unavailable">Today’s outlook is unavailable.</p>';

    resultsEl.innerHTML = `
        <div class="weather-location">
            <div>
                <h2>${location || 'Weather'}</h2>
                <p class="observation-time">Local time ${formatLocalTime(data.observation_time)}${data.timezone ? ` · ${escapeHtml(data.timezone)}` : ''}</p>
            </div>
            <span class="daylight-badge">${Number(data.is_day) === 1 ? '☀ Daytime' : '☾ Night'}</span>
        </div>
        <div class="current-weather">
            <div class="current-summary">
                <span class="icon" title="${escapeHtml(data.description)}" aria-hidden="true">${escapeHtml(data.icon)}</span>
                <div>
                    <div class="temperature">${formatValue(data.temperature, units.temperature)}</div>
                    <div class="condition">${escapeHtml(data.description)}</div>
                </div>
            </div>
            <div class="weather-stats">
                <div class="stat-card"><span>Feels like</span><strong>${formatValue(data.apparent_temperature, units.temperature)}</strong></div>
                <div class="stat-card"><span>Humidity</span><strong>${formatValue(data.humidity, '%')}</strong></div>
                <div class="stat-card"><span>Precipitation</span><strong>${formatValue(data.precipitation, units.precipitation)}</strong></div>
                <div class="stat-card"><span>Cloud cover</span><strong>${formatValue(data.cloud_cover, '%')}</strong></div>
                <div class="stat-card"><span>Wind</span><strong>${formatValue(data.wind_speed, units.wind_speed)} ${compassDirection(data.wind_direction)}</strong></div>
                <div class="stat-card"><span>Wind gusts</span><strong>${formatValue(data.wind_gusts, units.wind_speed)}</strong></div>
                <div class="stat-card"><span>Pressure</span><strong>${formatValue(data.pressure, units.pressure)}</strong></div>
            </div>
        </div>
        <section class="forecast-block" aria-labelledby="today-heading">
            <div class="section-heading"><h3 id="today-heading">Today’s outlook</h3><span>${today ? escapeHtml(today.date) : ''}</span></div>
            ${todayContent}
        </section>
        <section class="forecast-block" aria-labelledby="hourly-heading">
            <div class="section-heading"><h3 id="hourly-heading">Next 24 hours</h3><span>Local time</span></div>
            <div class="hourly-forecast">${hourlyCards || '<p class="data-unavailable">Hourly forecast is unavailable.</p>'}</div>
        </section>
        <section class="air-quality-card" aria-labelledby="air-quality-heading">
            <div class="section-heading"><h3 id="air-quality-heading">Air quality</h3><span>Open-Meteo</span></div>
            <div id="air-quality-content"><p class="data-unavailable">Loading air quality…</p></div>
        </section>
    `;
}

function renderAirQuality(data) {
    const level = aqiLevel(data.us_aqi);
    const content = document.getElementById('air-quality-content');
    content.innerHTML = `
        <div class="aqi-summary">
            <div><span class="aqi-label">US AQI</span><strong class="aqi-value">${formatValue(data.us_aqi)}</strong></div>
            <span class="aqi-badge ${level.className}">${level.label}</span>
        </div>
        <div class="pollutant-list">
            <span>PM2.5 <strong>${formatValue(data.pm2_5, data.units?.pm2_5 || 'μg/m³', 1)}</strong></span>
            <span>PM10 <strong>${formatValue(data.pm10, data.units?.pm10 || 'μg/m³', 1)}</strong></span>
            <span>European AQI <strong>${formatValue(data.european_aqi)}</strong></span>
        </div>
    `;
}

async function loadAirQuality(data, requestId) {
    const content = document.getElementById('air-quality-content');
    if (!content) return;

    try {
        const query = new URLSearchParams({
            latitude: data.latitude,
            longitude: data.longitude,
        });
        const response = await fetch(`/api/air-quality?${query}`);
        const airQuality = await response.json();

        if (requestId !== activeRequestId) return;
        if (!response.ok) {
            content.innerHTML = `<p class="data-unavailable">${escapeHtml(airQuality.error || 'Air quality is unavailable.')}</p>`;
            return;
        }

        renderAirQuality(airQuality);
    } catch (error) {
        if (requestId === activeRequestId) {
            content.innerHTML = '<p class="data-unavailable">Air quality is temporarily unavailable.</p>';
        }
    }
}

async function getWeather() {
    const requestId = ++activeRequestId;
    const city = cityInput.value.trim();
    if (!city) {
        resultsEl.innerHTML = '<p class="error">Please enter a city name.</p>';
        return;
    }

    resultsEl.innerHTML = '<p>Loading...</p>';

    try {
        const response = await fetch(`/api/weather?city=${encodeURIComponent(city)}`);
        const data = await response.json();

        if (requestId !== activeRequestId) return;
        if (!response.ok) {
            resultsEl.innerHTML = `<p class="error">${escapeHtml(data.error || 'Unable to fetch weather.')}</p>`;
            return;
        }

        applyTheme(data.description, data.temperature, data.is_day);
        renderWeather(data);
        loadAirQuality(data, requestId);
    } catch (err) {
        if (requestId === activeRequestId) {
            resultsEl.innerHTML = '<p class="error">Network error. Please try again.</p>';
        }
    }
}

getWeatherBtn.addEventListener('click', getWeather);
cityInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') getWeather();
});
