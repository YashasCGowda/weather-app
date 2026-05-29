"""
api/weather_api.py
==================
Uses Open-Meteo API — 100% FREE, NO API KEY NEEDED.
Bangalore areas use hardcoded coordinates so they ALWAYS work.
"""

import sys, os, requests
from datetime import datetime

# Load Bangalore coordinates
try:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'data'))
    from india_cities import BANGALORE_COORDS
except:
    BANGALORE_COORDS = {}

GEO_URL     = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AQI_URL     = "https://air-quality-api.open-meteo.com/v1/air-quality"
IP_URL      = "http://ip-api.com/json/"

WMO_CODES = {
    0:  ("Clear Sky",           "☀️",  "01d"),
    1:  ("Mainly Clear",        "🌤️", "02d"),
    2:  ("Partly Cloudy",       "⛅",  "03d"),
    3:  ("Overcast",            "☁️",  "04d"),
    45: ("Fog",                 "🌫️", "50d"),
    48: ("Icy Fog",             "🌫️", "50d"),
    51: ("Light Drizzle",       "🌦️", "09d"),
    53: ("Moderate Drizzle",    "🌧️", "09d"),
    55: ("Dense Drizzle",       "🌧️", "09d"),
    61: ("Light Rain",          "🌦️", "10d"),
    63: ("Moderate Rain",       "🌧️", "10d"),
    65: ("Heavy Rain",          "🌧️", "10d"),
    71: ("Light Snow",          "❄️",  "13d"),
    73: ("Moderate Snow",       "❄️",  "13d"),
    75: ("Heavy Snow",          "❄️",  "13d"),
    80: ("Light Showers",       "🌦️", "10d"),
    81: ("Moderate Showers",    "🌧️", "10d"),
    82: ("Heavy Showers",       "🌧️", "10d"),
    95: ("Thunderstorm",        "⛈️", "11d"),
    96: ("Thunderstorm + Hail", "⛈️", "11d"),
    99: ("Thunderstorm + Hail", "⛈️", "11d"),
}

def wmo_info(code):
    code = int(code) if code is not None else 0
    return WMO_CODES.get(code, ("Partly Cloudy", "⛅", "03d"))


class WeatherAPI:
    def __init__(self, api_key=None):
        pass  # No API key needed!

    def _resolve_city(self, city_input):
        """
        Returns (lat, lon, display_name, country, error).
        Bangalore areas use hardcoded coords — always works.
        Other cities use Open-Meteo geocoding.
        """
        city_clean = city_input.strip()

        # 1. Exact match in Bangalore areas
        for name, (lat, lon) in BANGALORE_COORDS.items():
            if name.lower() == city_clean.lower():
                return lat, lon, name + ", Bangalore", "IN", None

        # 2. Partial match — e.g. "Koramangala, Bangalore" → "Koramangala"
        first_part = city_clean.split(",")[0].strip()
        for name, (lat, lon) in BANGALORE_COORDS.items():
            if name.lower() == first_part.lower():
                return lat, lon, name + ", Bangalore", "IN", None

        # 3. Contains match — e.g. "Koramangala Bangalore"
        for name, (lat, lon) in BANGALORE_COORDS.items():
            if name.lower() in city_clean.lower():
                return lat, lon, name + ", Bangalore", "IN", None

        # 4. Open-Meteo Geocoding for all other cities
        try:
            r = requests.get(GEO_URL, params={
                "name": city_clean, "count": 5,
                "language": "en", "format": "json"
            }, timeout=10)
            r.raise_for_status()
            results = r.json().get("results", [])

            # If not found, try first word only
            if not results and " " in city_clean:
                r2 = requests.get(GEO_URL, params={
                    "name": city_clean.split()[0],
                    "count": 5, "language": "en", "format": "json"
                }, timeout=10)
                r2.raise_for_status()
                results = r2.json().get("results", [])

            if not results:
                return None, None, None, None, (
                    f"'{city_input}' not found. Try just the city name like "
                    "'Bangalore', 'Mumbai', 'Delhi', 'Chennai'."
                )

            # Prefer India results
            india = [x for x in results if x.get("country_code") == "IN"]
            best  = india[0] if india else results[0]
            return (best["latitude"], best["longitude"],
                    best["name"], best.get("country_code", "IN"), None)

        except requests.exceptions.ConnectionError:
            return None, None, None, None, "No internet connection. Please check your network."
        except Exception as e:
            return None, None, None, None, f"Error: {str(e)}"

    def _fetch_weather(self, lat, lon, tz="Asia/Kolkata"):
        params = {
            "latitude": lat, "longitude": lon,
            "current": [
                "temperature_2m", "relative_humidity_2m", "apparent_temperature",
                "is_day", "precipitation", "weather_code", "surface_pressure",
                "wind_speed_10m", "wind_direction_10m", "wind_gusts_10m",
                "visibility", "uv_index",
            ],
            "hourly": [
                "temperature_2m", "apparent_temperature",
                "precipitation_probability", "weather_code",
                "wind_speed_10m", "relative_humidity_2m",
            ],
            "daily": [
                "weather_code", "temperature_2m_max", "temperature_2m_min",
                "apparent_temperature_max", "precipitation_probability_max",
                "wind_speed_10m_max", "sunrise", "sunset", "uv_index_max",
            ],
            "wind_speed_unit": "kmh",
            "timezone": tz,
            "forecast_days": 7,
        }
        try:
            r = requests.get(WEATHER_URL, params=params, timeout=12)
            r.raise_for_status()
            return r.json(), None
        except requests.exceptions.ConnectionError:
            return None, "No internet connection."
        except Exception as e:
            return None, str(e)

    def _fetch_aqi(self, lat, lon, tz="Asia/Kolkata"):
        try:
            r = requests.get(AQI_URL, params={
                "latitude": lat, "longitude": lon,
                "current": ["pm10", "pm2_5", "carbon_monoxide",
                            "nitrogen_dioxide", "ozone", "european_aqi"],
                "timezone": tz,
            }, timeout=10)
            r.raise_for_status()
            return r.json(), None
        except:
            return None, None

    def get_current(self, city):
        lat, lon, display_name, country, err = self._resolve_city(city)
        if err:
            return None, err
        return self._build_response(lat, lon, display_name, country)

    def get_current_by_coords(self, lat, lon, display_name="My Location", country="IN"):
        return self._build_response(lat, lon, display_name, country)

    def _build_response(self, lat, lon, name, country, tz="Asia/Kolkata"):
        wx, err = self._fetch_weather(lat, lon, tz)
        if err:
            return None, err

        # AQI
        aq, _ = self._fetch_aqi(lat, lon, tz)
        aqi_data = {}
        if aq and aq.get("current"):
            c = aq["current"]
            aqi_data = {
                "aqi":   c.get("european_aqi", 0),
                "pm2_5": round(c.get("pm2_5", 0), 1),
                "pm10":  round(c.get("pm10", 0), 1),
                "o3":    round(c.get("ozone", 0), 1),
                "no2":   round(c.get("nitrogen_dioxide", 0), 1),
            }

        cur  = wx["current"]
        code = cur.get("weather_code", 0)
        desc, emoji, icon = wmo_info(code)

        # Daily forecast
        dr    = wx.get("daily", {})
        daily = []
        for i in range(len(dr.get("time", []))):
            dc, de, di = wmo_info(dr["weather_code"][i])
            try:
                dt_label = datetime.strptime(dr["time"][i], "%Y-%m-%d").strftime("%a, %d %b")
            except:
                dt_label = dr["time"][i]
            daily.append({
                "date":        dt_label,
                "temp_max":    round(dr["temperature_2m_max"][i]),
                "temp_min":    round(dr["temperature_2m_min"][i]),
                "description": dc,
                "emoji":       de,
                "icon":        di,
                "rain_prob":   dr["precipitation_probability_max"][i] or 0,
                "wind_max":    round(dr["wind_speed_10m_max"][i]),
                "uv_max":      (dr.get("uv_index_max") or [0]*8)[i],
            })

        # Hourly forecast (next 24 hours from current hour)
        hr     = wx.get("hourly", {})
        times  = hr.get("time", [])
        now_h  = datetime.now().hour
        start  = 0
        for idx, t in enumerate(times):
            try:
                if datetime.strptime(t, "%Y-%m-%dT%H:%M").hour == now_h:
                    start = idx
                    break
            except:
                pass

        hourly = []
        for i in range(start, min(start + 24, len(times))):
            hc, he, hi = wmo_info(hr["weather_code"][i])
            try:
                time_label = datetime.strptime(times[i], "%Y-%m-%dT%H:%M").strftime("%I %p")
            except:
                time_label = times[i][-5:]
            hourly.append({
                "time":        time_label,
                "temp":        round(hr["temperature_2m"][i]),
                "feels_like":  round(hr["apparent_temperature"][i]),
                "rain_prob":   hr["precipitation_probability"][i] or 0,
                "wind_speed":  round(hr["wind_speed_10m"][i]),
                "humidity":    hr["relative_humidity_2m"][i],
                "description": hc,
                "emoji":       he,
                "icon":        hi,
            })

        # Sunrise / Sunset
        try:
            sunrise = datetime.strptime(dr.get("sunrise", [""])[0], "%Y-%m-%dT%H:%M").strftime("%I:%M %p")
            sunset  = datetime.strptime(dr.get("sunset",  [""])[0], "%Y-%m-%dT%H:%M").strftime("%I:%M %p")
        except:
            sunrise = "N/A"
            sunset  = "N/A"

        return {
            "name":        name,
            "country":     country,
            "lat":         lat,
            "lon":         lon,
            "temp":        round(cur["temperature_2m"]),
            "feels_like":  round(cur["apparent_temperature"]),
            "humidity":    cur["relative_humidity_2m"],
            "pressure":    round(cur["surface_pressure"]),
            "wind_speed":  round(cur["wind_speed_10m"]),
            "wind_dir":    cur.get("wind_direction_10m", 0),
            "wind_gusts":  round(cur.get("wind_gusts_10m", 0)),
            "visibility":  round(cur.get("visibility", 10000)),
            "uv_index":    cur.get("uv_index", 0),
            "description": desc,
            "emoji":       emoji,
            "icon":        icon,
            "is_day":      cur.get("is_day", 1),
            "daily":       daily,
            "hourly":      hourly,
            "sunrise":     sunrise,
            "sunset":      sunset,
            "aqi":         aqi_data,
        }, None

    def compare_cities(self, cities):
        results = {}
        for city in cities:
            coords = BANGALORE_COORDS.get(city)
            if coords:
                lat, lon = coords
                d, err = self.get_current_by_coords(lat, lon, city)
            else:
                d, err = self.get_current(city)
            results[city] = {"data": d, "error": err}
        return results

    def autocomplete(self, query):
        try:
            r = requests.get(GEO_URL, params={
                "name": query, "count": 6,
                "language": "en", "format": "json"
            }, timeout=8)
            r.raise_for_status()
            results = r.json().get("results", [])
            return [{"name": g["name"], "country": g.get("country_code", ""),
                     "state": g.get("admin1", "")} for g in results]
        except:
            return []

    def get_location_by_ip(self):
        try:
            r = requests.get(IP_URL, timeout=5)
            d = r.json()
            if d.get("status") == "success":
                return {"city": d["city"], "country": d["country"],
                        "lat": d["lat"], "lon": d["lon"]}, None
            return None, "Could not detect location."
        except:
            return None, "Location detection failed."
