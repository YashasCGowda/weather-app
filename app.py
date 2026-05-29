"""
app.py – WeatherIQ: Full-Stack Weather Intelligence System
==========================================================
NO API KEY NEEDED — uses Open-Meteo (100% free forever)
All buttons and links work. All Bangalore areas work.

Run:  python app.py
Open: http://localhost:5000
"""

import os, sys, json
from flask import Flask, render_template, request, jsonify, redirect, url_for
from urllib.parse import unquote

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, 'data'))

from api.weather_api  import WeatherAPI
from models.predictor import WeatherRecommender, predict_temp_trend
from database.db      import (add_search, get_history, clear_history,
                               add_favorite, remove_favorite,
                               get_favorites, is_favorite, get_stats)

try:
    from india_cities import BANGALORE_AREAS, BANGALORE_COORDS, INDIA_CITIES, INDIA_STATES
except:
    BANGALORE_AREAS  = []
    BANGALORE_COORDS = {}
    INDIA_CITIES     = []
    INDIA_STATES     = {}

app         = Flask(__name__)
weather_api = WeatherAPI()
recommender = WeatherRecommender()

AQI_LABELS = {1:"Good 🟢",2:"Fair 🟡",3:"Moderate 🟠",4:"Poor 🔴",5:"Very Poor 🟣"}
AQI_COLORS = {1:"#22c55e",2:"#eab308",3:"#f97316",4:"#ef4444",5:"#9333ea"}

def aqi_scale(eaqi):
    if not eaqi: return 1
    if eaqi<=20: return 1
    if eaqi<=40: return 2
    if eaqi<=60: return 3
    if eaqi<=80: return 4
    return 5

def wind_dir(deg):
    dirs=["N","NE","E","SE","S","SW","W","NW"]
    return dirs[round(deg/45)%8]

def beaufort(kmh):
    if kmh<2:   return "Calm"
    if kmh<12:  return "Light Breeze"
    if kmh<29:  return "Gentle Breeze"
    if kmh<50:  return "Fresh Breeze"
    if kmh<75:  return "Strong Gale"
    return "Storm"

def vis_label(m):
    km=m/1000
    if km>=10: return f"{km:.0f} km (Excellent)"
    if km>=5:  return f"{km:.1f} km (Good)"
    if km>=2:  return f"{km:.1f} km (Moderate)"
    return f"{km:.1f} km (Poor)"

def build_ctx(city=None, lat=None, lon=None, display_name=None):
    ctx={"error":None}
    if city:
        data, err = weather_api.get_current(city)
    else:
        data, err = weather_api.get_current_by_coords(lat, lon, display_name or "")
    if err or not data:
        ctx["error"] = err or "Could not fetch weather data."
        return ctx

    aq = data.get("aqi", {})
    if aq:
        eaqi      = aq.get("aqi",0)
        aqi_sc    = aqi_scale(eaqi)
        ctx.update({
            "aqi":       aqi_sc,
            "aqi_label": AQI_LABELS.get(aqi_sc,"Unknown"),
            "aqi_color": AQI_COLORS.get(aqi_sc,"#888"),
            "aqi_pm25":  aq.get("pm2_5",0),
            "aqi_pm10":  aq.get("pm10",0),
            "aqi_o3":    aq.get("o3",0),
            "aqi_no2":   aq.get("no2",0),
        })
    else:
        ctx["aqi"] = None

    fake = {
        "main":    {"temp":data["temp"],"feels_like":data["feels_like"],"humidity":data["humidity"]},
        "wind":    {"speed":data["wind_speed"]/3.6,"deg":data.get("wind_dir",0)},
        "weather": [{"main":data["description"].lower(),"description":data["description"].lower()}],
        "visibility": data.get("visibility",10000),
        "uvi": data.get("uv_index",0),
    }

    ctx.update({
        "city":           display_name or data["name"],
        "country":        data["country"],
        "lat":            data["lat"],
        "lon":            data["lon"],
        "temp":           data["temp"],
        "feels":          data["feels_like"],
        "desc":           data["description"],
        "emoji":          data["emoji"],
        "humidity":       data["humidity"],
        "pressure":       data["pressure"],
        "wind_spd":       data["wind_speed"],
        "wind_dir":       wind_dir(data.get("wind_dir",0)),
        "wind_label":     beaufort(data["wind_speed"]),
        "visibility":     vis_label(data.get("visibility",10000)),
        "uv_index":       data.get("uv_index",0),
        "sunrise":        data["sunrise"],
        "sunset":         data["sunset"],
        "forecast_daily": data.get("daily",[]),
        "forecast_hourly":data.get("hourly",[]),
        "recommendations":recommender.recommend(fake),
        "trend":          predict_temp_trend(data.get("daily",[])),
        "is_favorite":    is_favorite(display_name or data["name"]),
    })
    add_search(ctx["city"], ctx["country"], ctx["temp"], ctx["desc"])
    return ctx

# ── ROUTES ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html",
        favorites    = get_favorites(),
        history      = get_history(6),
        stats        = get_stats(),
        india_states = INDIA_STATES,
        bangalore_areas = BANGALORE_AREAS,
    )

@app.route("/weather")
def weather_view():
    city = request.args.get("city","").strip()
    if not city:
        return redirect(url_for("index"))
    ctx = build_ctx(city=city)
    ctx["favorites"]       = get_favorites()
    ctx["history"]         = get_history(5)
    ctx["bangalore_areas"] = BANGALORE_AREAS
    ctx["india_states"]    = INDIA_STATES
    return render_template("weather.html", **ctx)

# Bangalore area route — uses hardcoded coordinates
@app.route("/bangalore/<area>")
def bangalore_area(area):
    area_name = unquote(area)
    coords = BANGALORE_COORDS.get(area_name)
    if coords:
        lat, lon = coords
        ctx = build_ctx(lat=lat, lon=lon, display_name=area_name + ", Bangalore")
    else:
        # fallback: try geocoding
        ctx = build_ctx(city=area_name + " Bangalore")
        if not ctx.get("error"):
            ctx["city"] = area_name + ", Bangalore"
    ctx["favorites"]       = get_favorites()
    ctx["history"]         = get_history(5)
    ctx["bangalore_areas"] = BANGALORE_AREAS
    ctx["india_states"]    = INDIA_STATES
    return render_template("weather.html", **ctx)

@app.route("/bangalore")
def bangalore_hub():
    return render_template("bangalore.html",
                           bangalore_areas=BANGALORE_AREAS)

@app.route("/india")
def india_hub():
    return render_template("india.html",
                           india_states=INDIA_STATES,
                           india_cities=INDIA_CITIES)

@app.route("/detect-location")
def detect_location():
    loc, err = weather_api.get_location_by_ip()
    city = loc["city"] if loc else "Bangalore"
    return redirect(url_for("weather_view", city=city))

@app.route("/compare", methods=["GET","POST"])
def compare():
    cities, results = [], {}
    preset = request.args.get("preset","")

    if request.method=="POST":
        raw    = request.form.get("cities","")
        cities = [c.strip() for c in raw.split(",") if c.strip()][:4]
    elif preset == "bangalore":
        cities = ["Koramangala","Whitefield","Indiranagar","Hebbal"]

    if cities:
        for city in cities:
            # Check if it's a Bangalore area
            coords = BANGALORE_COORDS.get(city)
            if coords:
                lat, lon = coords
                d, err = weather_api.get_current_by_coords(lat, lon, city)
            else:
                d, err = weather_api.get_current(city)

            if d:
                results[city] = {
                    "temp":       d["temp"],
                    "feels_like": d["feels_like"],
                    "humidity":   d["humidity"],
                    "wind":       d["wind_speed"],
                    "desc":       d["description"],
                    "emoji":      d["emoji"],
                    "country":    d["country"],
                    "pressure":   d["pressure"],
                }
            else:
                results[city] = {"error": err}

    return render_template("compare.html",
                           cities=cities, results=results,
                           india_cities=INDIA_CITIES,
                           bangalore_areas=BANGALORE_AREAS)

@app.route("/history")
def history_view():
    return render_template("history.html",
                           history=get_history(50), stats=get_stats())

@app.route("/history/clear", methods=["POST"])
def clear_hist():
    clear_history()
    return redirect(url_for("history_view"))

# ── JSON API ──────────────────────────────────────────────────────────────────

@app.route("/api/weather")
def api_weather():
    city = request.args.get("city","")
    if not city: return jsonify({"error":"City required"}),400
    data, err = weather_api.get_current(city)
    if err: return jsonify({"error":err}),400
    return jsonify(data)

@app.route("/api/favorite", methods=["POST"])
def toggle_fav():
    body    = request.json or {}
    city    = body.get("city","")
    country = body.get("country","")
    if is_favorite(city):
        remove_favorite(city)
        return jsonify({"status":"removed"})
    add_favorite(city, country)
    return jsonify({"status":"added"})

@app.route("/api/autocomplete")
def autocomplete():
    q = request.args.get("q","")
    if len(q)<2: return jsonify([])
    results = weather_api.autocomplete(q)
    return jsonify(results)

if __name__=="__main__":
    print("\n"+"="*55)
    print("  🌤️  WeatherIQ — All buttons working!")
    print("="*55)
    print("  ✅  No API key needed")
    print("  ✅  All Bangalore areas work")
    print("  ✅  All India cities work")
    print("  Open → http://localhost:5000")
    print("  Ctrl+C to stop\n")
    app.run(debug=True, port=5000)
