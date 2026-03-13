import json
import urllib.request
import urllib.parse
from typing import Optional

# City coordinates for geocoding (subset for demo)
CITY_COORDS = {
    "london": {"lat": 51.5074, "lon": -0.1278, "timezone": "Europe/London"},
    "tokyo": {"lat": 35.6762, "lon": 139.6503, "timezone": "Asia/Tokyo"},
    "paris": {"lat": 48.8566, "lon": 2.3522, "timezone": "Europe/Paris"},
    "dubai": {"lat": 25.2048, "lon": 55.2708, "timezone": "Asia/Dubai"},
    "new york": {"lat": 40.7128, "lon": -74.0060, "timezone": "America/New_York"},
    "los angeles": {"lat": 34.0522, "lon": -118.2437, "timezone": "America/Los_Angeles"},
    "chicago": {"lat": 41.8781, "lon": -87.6298, "timezone": "America/Chicago"},
    "sydney": {"lat": -33.8688, "lon": 151.2093, "timezone": "Australia/Sydney"},
    "singapore": {"lat": 1.3521, "lon": 103.8198, "timezone": "Asia/Singapore"},
    "bangkok": {"lat": 13.7563, "lon": 100.5018, "timezone": "Asia/Bangkok"},
    "rome": {"lat": 41.9028, "lon": 12.4964, "timezone": "Europe/Rome"},
    "amsterdam": {"lat": 52.3676, "lon": 4.9041, "timezone": "Europe/Amsterdam"},
    "barcelona": {"lat": 41.3851, "lon": 2.1734, "timezone": "Europe/Madrid"},
    "istanbul": {"lat": 41.0082, "lon": 28.9784, "timezone": "Europe/Istanbul"},
    "cairo": {"lat": 30.0444, "lon": 31.2357, "timezone": "Africa/Cairo"},
}

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Icy fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    99: "Thunderstorm with hail",
}


def get_weather(city: str, date: Optional[str] = None) -> dict:
    """
    Get current or forecasted weather for a city.

    Args:
        city: City name (e.g. 'London', 'Tokyo', 'Paris')
        date: Optional date in YYYY-MM-DD format for forecast (up to 7 days ahead).
              Returns current weather if not specified.

    Returns:
        Weather conditions, temperature, humidity, wind speed, and packing suggestions.
    """
    city_key = city.lower().strip()

    # Try partial match
    matched_key = next(
        (k for k in CITY_COORDS if city_key in k or k in city_key), None
    )

    if not matched_key:
        available = ", ".join(k.title() for k in CITY_COORDS.keys())
        return {
            "city": city,
            "error": f"City '{city}' not found. Available cities: {available}",
        }

    coords = CITY_COORDS[matched_key]
    lat, lon = coords["lat"], coords["lon"]
    timezone = coords["timezone"]

    try:
        if date:
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
                f"weathercode,windspeed_10m_max"
                f"&timezone={urllib.parse.quote(timezone)}"
                f"&start_date={date}&end_date={date}"
            )
        else:
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                f"&current_weather=true"
                f"&hourly=relativehumidity_2m,apparent_temperature"
                f"&timezone={urllib.parse.quote(timezone)}"
            )

        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read())

        if date:
            daily = data.get("daily", {})
            if not daily.get("time") or date not in daily["time"]:
                return {
                    "city": city.title(),
                    "date": date,
                    "error": "Forecast data not available for this date. Max forecast range is 7 days.",
                }
            idx = daily["time"].index(date)
            temp_max = daily["temperature_2m_max"][idx]
            temp_min = daily["temperature_2m_min"][idx]
            precip = daily["precipitation_sum"][idx]
            wmo = daily["weathercode"][idx]
            wind = daily["windspeed_10m_max"][idx]

            condition = WMO_CODES.get(wmo, "Unknown")
            packing = _packing_suggestions(temp_max, precip, wind)

            return {
                "city": city.title(),
                "date": date,
                "condition": condition,
                "temperature_c": {"high": temp_max, "low": temp_min},
                "temperature_f": {
                    "high": round(temp_max * 9 / 5 + 32, 1),
                    "low": round(temp_min * 9 / 5 + 32, 1),
                },
                "precipitation_mm": precip,
                "wind_speed_kmh": wind,
                "packing_suggestions": packing,
                "source": "Open-Meteo (open-source weather API)",
            }
        else:
            cw = data.get("current_weather", {})
            temp = cw.get("temperature")
            wind = cw.get("windspeed")
            wmo = cw.get("weathercode", 0)
            condition = WMO_CODES.get(wmo, "Unknown")

            # Get humidity from first hourly slot
            humidity = None
            hourly = data.get("hourly", {})
            if hourly.get("relativehumidity_2m"):
                humidity = hourly["relativehumidity_2m"][0]

            packing = _packing_suggestions(temp, 0, wind)

            return {
                "city": city.title(),
                "date": "today (current)",
                "condition": condition,
                "temperature_c": temp,
                "temperature_f": round(temp * 9 / 5 + 32, 1) if temp else None,
                "wind_speed_kmh": wind,
                "humidity_percent": humidity,
                "packing_suggestions": packing,
                "source": "Open-Meteo (open-source weather API)",
            }

    except Exception as e:
        return {
            "city": city.title(),
            "error": f"Weather service unavailable: {str(e)}",
            "fallback": "Check weather.com or timeanddate.com for current conditions.",
        }


def _packing_suggestions(temp_c: float, precip_mm: float, wind_kmh: float) -> list[str]:
    suggestions = []
    if temp_c is None:
        return suggestions
    if temp_c < 5:
        suggestions.append("Heavy coat, thermal layers, gloves, and scarf essential")
    elif temp_c < 15:
        suggestions.append("Warm jacket or mid-layer recommended")
    elif temp_c < 25:
        suggestions.append("Light jacket or cardigan for evenings")
    else:
        suggestions.append("Light, breathable clothing — summer attire")

    if precip_mm and precip_mm > 2:
        suggestions.append("Pack an umbrella or waterproof jacket")

    if wind_kmh and wind_kmh > 40:
        suggestions.append("Windproof outer layer recommended")

    if temp_c > 28:
        suggestions.append("Sunscreen and sunglasses advised")

    return suggestions
