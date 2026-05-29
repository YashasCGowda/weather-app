"""
models/predictor.py
===================
AI-based weather recommendation engine.
Uses rule-based + simple ML decision tree for activity and clothing suggestions.
Also predicts temperature trend from forecast data.
"""

import json
from datetime import datetime


# ── Rule-based AI Recommender ─────────────────────────────────────────────────

class WeatherRecommender:
    """
    Generates smart AI recommendations based on weather conditions.
    Covers: clothing, activities, travel, health, agriculture, fitness.
    """

    def recommend(self, weather: dict, forecast_daily: list = None) -> dict:
        temp        = weather.get("main", {}).get("temp", 25)
        feels_like  = weather.get("main", {}).get("feels_like", temp)
        humidity    = weather.get("main", {}).get("humidity", 50)
        wind_speed  = weather.get("wind", {}).get("speed", 0) * 3.6  # m/s → km/h
        condition   = weather.get("weather", [{}])[0].get("main", "").lower()
        description = weather.get("weather", [{}])[0].get("description", "").lower()
        visibility  = weather.get("visibility", 10000)
        uvi         = weather.get("uvi", 0)

        return {
            "clothing":    self._clothing(temp, feels_like, condition, wind_speed),
            "activity":    self._activity(temp, condition, wind_speed, humidity),
            "health":      self._health(temp, humidity, condition, uvi),
            "travel":      self._travel(condition, wind_speed, visibility),
            "agriculture": self._agriculture(temp, humidity, condition),
            "fitness":     self._fitness(temp, condition, humidity, wind_speed),
            "overall":     self._overall(temp, condition, humidity),
            "alerts":      self._alerts(temp, wind_speed, condition, humidity, visibility),
        }

    def _clothing(self, temp, feels_like, condition, wind):
        tips = []
        if temp < 5:
            tips += ["🧥 Heavy winter coat essential", "🧤 Gloves & thermal wear", "🧣 Scarf & warm hat"]
        elif temp < 12:
            tips += ["🧥 Warm jacket recommended", "🧢 Consider a hat", "👖 Jeans/thick trousers"]
        elif temp < 18:
            tips += ["🧥 Light jacket or hoodie", "👕 Full sleeves preferred"]
        elif temp < 25:
            tips += ["👕 Comfortable light clothing", "😎 T-shirt weather!"]
        else:
            tips += ["👗 Light, breathable fabrics", "🕶️ Sunglasses recommended", "☀️ Light colors preferred"]

        if "rain" in condition or "drizzle" in condition:
            tips.append("☔ Carry an umbrella!")
        if wind > 40:
            tips.append("💨 Windproof jacket advisable")
        if feels_like < temp - 3:
            tips.append(f"🌡️ Feels like {round(feels_like)}°C — dress warmer than it looks!")
        return tips

    def _activity(self, temp, condition, wind, humidity):
        tips = []
        if "clear" in condition and 15 <= temp <= 30 and wind < 30:
            tips += ["🌞 Perfect for outdoor activities!", "🏃 Great day for jogging/cycling", "🧺 Ideal for picnic or park visits"]
        elif "rain" in condition or "drizzle" in condition:
            tips += ["🏠 Indoor activities recommended", "🎬 Good day for movies/museums", "📚 Perfect reading/study weather"]
        elif "snow" in condition:
            tips += ["⛷️ Snow sports if available!", "🏠 Stay warm indoors", "🚗 Drive carefully on roads"]
        elif "thunderstorm" in condition:
            tips += ["⚠️ Stay indoors — thunderstorm!", "🚫 Avoid open areas & tall trees", "📱 Keep emergency contacts ready"]
        elif temp > 35:
            tips += ["🌡️ Extreme heat — stay hydrated", "🌊 Swimming/water activities ideal", "🏠 Limit outdoor exposure 12–4 PM"]
        elif temp < 5:
            tips += ["❄️ Cold weather — limit exposure", "🏠 Indoor exercise preferred", "☕ Good day for hot beverages"]
        else:
            tips += ["🌤️ Decent day for light activities", "🚶 Good for a walk", "🏋️ Gym or indoor sports work well"]

        if humidity > 80:
            tips.append("💧 High humidity — stay hydrated")
        return tips

    def _health(self, temp, humidity, condition, uvi):
        tips = []
        if temp > 35:
            tips += ["🥵 Heat stroke risk — drink water every hour", "🌡️ Seek shade and air conditioning", "🚰 Minimum 3L water today"]
        elif temp < 0:
            tips += ["🥶 Risk of frostbite — limit exposure", "🏥 Keep emergency numbers handy"]
        if humidity > 80:
            tips.append("💦 High humidity can cause dehydration — drink fluids")
        if humidity < 30:
            tips.append("🌵 Low humidity — moisturize skin, use lip balm")
        if uvi > 7:
            tips.append(f"🔆 UV Index {uvi:.0f} — apply SPF 50+ sunscreen!")
        if "fog" in condition:
            tips.append("😷 Poor visibility — use headlights while driving")
        if not tips:
            tips.append("✅ Weather is comfortable — enjoy your day!")
        return tips

    def _travel(self, condition, wind, visibility):
        tips = []
        vis_km = visibility / 1000
        if "thunderstorm" in condition:
            tips += ["⚠️ Avoid travel if possible", "✈️ Check flight status — delays likely", "🚗 Hazardous driving conditions"]
        elif "snow" in condition:
            tips += ["🚗 Use snow chains or winter tyres", "✈️ Expect flight delays", "⏰ Allow extra travel time"]
        elif "rain" in condition:
            tips += ["🚗 Slow down — wet roads", "🚌 Public transport preferred", "☔ Keep umbrella accessible"]
        elif wind > 60:
            tips += ["⚠️ High winds — avoid highways", "✈️ Possible turbulence on flights"]
        elif vis_km < 2:
            tips += ["🌫️ Poor visibility — drive very slowly", "💡 Use fog lights"]
        else:
            tips += ["🚗 Good travel conditions", "✈️ Normal flight conditions expected", "🟢 Roads should be clear"]
        return tips

    def _agriculture(self, temp, humidity, condition):
        tips = []
        if "rain" in condition:
            tips += ["🌧️ Good natural irrigation day", "⏸️ Pause scheduled irrigation", "🌱 Check for waterlogging in fields"]
        elif humidity < 40 and temp > 30:
            tips += ["💧 Irrigate crops today", "🌾 Risk of crop stress — monitor closely", "🚜 Good harvesting conditions"]
        elif 20 <= temp <= 28 and 50 <= humidity <= 70:
            tips += ["🌾 Ideal conditions for most crops", "🌻 Good day for planting", "🌱 Fertilization effective today"]
        elif temp < 5:
            tips += ["❄️ Frost risk — protect sensitive crops", "🏚️ Move potted plants indoors"]
        elif "thunderstorm" in condition:
            tips += ["⚠️ Storm risk — secure crops", "🚜 Move farm equipment to shelter"]
        else:
            tips.append("✅ Monitor standard crop care routines")
        return tips

    def _fitness(self, temp, condition, humidity, wind):
        tips = []
        if 15 <= temp <= 25 and "clear" in condition and humidity < 65:
            tips += ["🏃 Excellent for outdoor running!", "🚴 Perfect cycling weather", "⚽ Great for team sports outdoors"]
        elif temp > 30:
            tips += ["🏊 Swimming is ideal in this heat", "🏋️ Early morning/evening workouts only", "💧 Hydrate every 15 minutes"]
        elif temp < 10:
            tips += ["🏋️ Indoor gym sessions recommended", "🧘 Yoga or home workouts", "🏃 Warm up longer before outdoor run"]
        elif "rain" in condition:
            tips += ["🏋️ Hit the gym today!", "🧘 Indoor yoga/pilates", "🏊 Indoor swimming pool"]
        else:
            tips += ["🚶 Walking or light jogging suitable", "🏸 Indoor sports like badminton/squash"]
        return tips

    def _overall(self, temp, condition, humidity) -> str:
        if "thunderstorm" in condition:
            return "⛈️ Severe weather — stay safe indoors"
        if temp > 38:
            return "🌡️ Extreme heat warning — stay cool and hydrated"
        if temp < 0:
            return "❄️ Freezing conditions — minimize outdoor activity"
        if "clear" in condition and 20 <= temp <= 28:
            return "🌞 Beautiful day — perfect for almost anything!"
        if "rain" in condition:
            return "🌧️ Rainy day — cozy up indoors or carry an umbrella"
        if 15 <= temp <= 30:
            return "✅ Pleasant weather — enjoy your day!"
        return "🌤️ Moderate conditions — dress appropriately"

    def _alerts(self, temp, wind, condition, humidity, visibility) -> list:
        alerts = []
        if temp > 40:   alerts.append("🔴 EXTREME HEAT ALERT: Temperature above 40°C")
        if temp < -5:   alerts.append("🔵 EXTREME COLD ALERT: Sub-zero temperatures")
        if wind > 70:   alerts.append("🌀 HIGH WIND ALERT: Dangerous wind speeds")
        if "thunderstorm" in condition: alerts.append("⛈️ THUNDERSTORM ALERT: Seek shelter immediately")
        if visibility < 500: alerts.append("🌫️ DENSE FOG ALERT: Near-zero visibility")
        if humidity > 90: alerts.append("💧 HIGH HUMIDITY ALERT: Heat index dangerously high")
        return alerts


# ── Temperature Trend Predictor (ML - Decision Tree) ─────────────────────────

def predict_temp_trend(daily_forecast: list) -> dict:
    """
    Simple ML-style trend analysis on forecast temperatures.
    Returns trend direction, magnitude, and narrative.
    """
    if not daily_forecast or len(daily_forecast) < 2:
        return {"trend": "stable", "narrative": "Insufficient data"}

    temps = [d["temp_max"] for d in daily_forecast]
    diffs = [temps[i+1] - temps[i] for i in range(len(temps)-1)]
    avg_change = sum(diffs) / len(diffs)

    if avg_change > 2:
        trend = "rising"
        icon  = "📈"
        narrative = f"Temperatures warming up — rising ~{abs(avg_change):.1f}°C per day"
    elif avg_change < -2:
        trend = "falling"
        icon  = "📉"
        narrative = f"Temperatures cooling down — dropping ~{abs(avg_change):.1f}°C per day"
    else:
        trend = "stable"
        icon  = "➡️"
        narrative = "Temperatures relatively stable over the next 7 days"

    # Anomaly detection: any day deviating > 8°C from mean
    mean_temp = sum(temps) / len(temps)
    anomalies = []
    for i, t in enumerate(temps):
        if abs(t - mean_temp) > 8:
            anomalies.append({
                "day":  daily_forecast[i]["date"],
                "temp": t,
                "type": "unusually warm" if t > mean_temp else "unusually cold"
            })

    return {
        "trend":      trend,
        "icon":       icon,
        "avg_change": round(avg_change, 1),
        "narrative":  narrative,
        "anomalies":  anomalies,
        "min_temp":   min(temps),
        "max_temp":   max(temps),
        "mean_temp":  round(mean_temp, 1),
    }
