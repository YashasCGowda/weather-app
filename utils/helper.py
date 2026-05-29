"""
utils/helper.py
===============
Utility functions: formatting, unit conversion, icon mapping, time helpers.
"""

from datetime import datetime, timezone
import math


# ── Weather icon → emoji mapping ──────────────────────────────────────────────
ICON_MAP = {
    "01d": "☀️",  "01n": "🌙",
    "02d": "⛅",  "02n": "🌙",
    "03d": "☁️",  "03n": "☁️",
    "04d": "☁️",  "04n": "☁️",
    "09d": "🌧️", "09n": "🌧️",
    "10d": "🌦️", "10n": "🌧️",
    "11d": "⛈️", "11n": "⛈️",
    "13d": "❄️",  "13n": "❄️",
    "50d": "🌫️", "50n": "🌫️",
}

AQI_LABELS = {1: "Good 🟢", 2: "Fair 🟡", 3: "Moderate 🟠", 4: "Poor 🔴", 5: "Very Poor 🟣"}
AQI_COLORS = {1: "#22c55e", 2: "#eab308", 3: "#f97316", 4: "#ef4444", 5: "#9333ea"}


def get_emoji(icon_code: str) -> str:
    return ICON_MAP.get(icon_code, "🌤️")


def format_temp(temp: float, unit="C") -> str:
    if unit == "F":
        return f"{round(temp * 9/5 + 32)}°F"
    return f"{round(temp)}°C"


def format_time(unix_ts: int, tz_offset: int = 0) -> str:
    dt = datetime.utcfromtimestamp(unix_ts + tz_offset)
    return dt.strftime("%I:%M %p")


def format_date(unix_ts: int) -> str:
    return datetime.utcfromtimestamp(unix_ts).strftime("%a, %d %b")


def format_datetime(unix_ts: int) -> str:
    return datetime.utcfromtimestamp(unix_ts).strftime("%d %b %Y %I:%M %p")


def wind_direction(degrees: float) -> str:
    dirs = ["N","NE","E","SE","S","SW","W","NW"]
    ix = round(degrees / 45) % 8
    return dirs[ix]


def beaufort_scale(speed_ms: float) -> str:
    if speed_ms < 0.5:  return "Calm"
    if speed_ms < 1.5:  return "Light Air"
    if speed_ms < 3.3:  return "Light Breeze"
    if speed_ms < 5.5:  return "Gentle Breeze"
    if speed_ms < 7.9:  return "Moderate Breeze"
    if speed_ms < 10.7: return "Fresh Breeze"
    if speed_ms < 13.8: return "Strong Breeze"
    if speed_ms < 17.1: return "Near Gale"
    if speed_ms < 20.7: return "Gale"
    if speed_ms < 24.4: return "Strong Gale"
    if speed_ms < 28.4: return "Storm"
    return "Violent Storm"


def visibility_label(vis_m: int) -> str:
    km = vis_m / 1000
    if km >= 10:  return f"{km:.0f} km (Excellent)"
    if km >= 5:   return f"{km:.1f} km (Good)"
    if km >= 2:   return f"{km:.1f} km (Moderate)"
    return f"{km:.1f} km (Poor)"


def uv_label(uvi: float) -> str:
    if uvi < 3:  return f"{uvi:.1f} (Low)"
    if uvi < 6:  return f"{uvi:.1f} (Moderate)"
    if uvi < 8:  return f"{uvi:.1f} (High)"
    if uvi < 11: return f"{uvi:.1f} (Very High)"
    return f"{uvi:.1f} (Extreme) 🔥"


def parse_forecast_daily(forecast_list: list) -> list:
    """
    Aggregate 3-hourly forecast into daily summaries.
    Returns list of dicts: date, temp_max, temp_min, description, icon, rain_prob.
    """
    days = {}
    for item in forecast_list:
        date = datetime.utcfromtimestamp(item["dt"]).strftime("%Y-%m-%d")
        if date not in days:
            days[date] = {
                "date":        item["dt"],
                "temps":       [],
                "descriptions":[],
                "icons":       [],
                "rain_probs":  [],
            }
        days[date]["temps"].append(item["main"]["temp"])
        days[date]["descriptions"].append(item["weather"][0]["description"])
        days[date]["icons"].append(item["weather"][0]["icon"])
        days[date]["rain_probs"].append(item.get("pop", 0) * 100)

    result = []
    for date_str, d in list(days.items())[:7]:
        from collections import Counter
        most_common_desc = Counter(d["descriptions"]).most_common(1)[0][0]
        most_common_icon = Counter(d["icons"]).most_common(1)[0][0]
        result.append({
            "date":        format_date(d["date"]),
            "temp_max":    round(max(d["temps"])),
            "temp_min":    round(min(d["temps"])),
            "description": most_common_desc.title(),
            "icon":        most_common_icon,
            "emoji":       get_emoji(most_common_icon),
            "rain_prob":   round(max(d["rain_probs"])),
        })
    return result


def parse_hourly(forecast_list: list, hours=24) -> list:
    """Return next N hours from forecast."""
    result = []
    for item in forecast_list[:hours//3]:
        result.append({
            "time":        format_time(item["dt"]),
            "temp":        round(item["main"]["temp"]),
            "feels_like":  round(item["main"]["feels_like"]),
            "description": item["weather"][0]["description"].title(),
            "icon":        item["weather"][0]["icon"],
            "emoji":       get_emoji(item["weather"][0]["icon"]),
            "humidity":    item["main"]["humidity"],
            "wind_speed":  round(item["wind"]["speed"] * 3.6, 1),
            "rain_prob":   round(item.get("pop", 0) * 100),
        })
    return result
