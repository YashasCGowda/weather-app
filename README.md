# 🌤️ WeatherIQ – Full-Stack Weather Intelligence System

> **"I developed a full-stack weather intelligence system using Python and APIs, integrated with real-time forecasting, data visualization, AI-based recommendations, and a production-grade architecture."**

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add your API key in api/weather_api.py
#    Get FREE key: https://openweathermap.org/api (takes 2 minutes)
#    Replace: API_KEY = "YOUR_OPENWEATHERMAP_API_KEY"

# 3. Run the app
python app.py

# 4. Open browser
#    http://localhost:5000
```

---

## 🏗️ Project Architecture (MNC-Level)

```
weather_app/
├── app.py                    ← Flask entry point, all routes
├── requirements.txt
│
├── api/
│   └── weather_api.py        ← All OpenWeatherMap API calls
│                               (current, forecast, AQI, geocoding, IP detection)
│
├── utils/
│   └── helper.py             ← Formatting, parsing, icon mapping, units
│
├── models/
│   └── predictor.py          ← AI recommendation engine + ML trend predictor
│
├── database/
│   └── db.py                 ← SQLite: search history, favorites, cache
│
├── templates/
│   ├── base.html             ← Shared nav, layout, toast notifications
│   ├── index.html            ← Home page with search + favorites + history
│   ├── weather.html          ← Full weather detail page
│   ├── compare.html          ← Multi-city comparison
│   └── history.html          ← Search history with stats table
│
└── static/                   ← (for custom CSS/JS if needed)
```

---

## ✅ All Features Implemented

### 🌡️ Core Weather Data
- Real-time temperature, feels-like, humidity, pressure
- Wind speed, direction, Beaufort scale label
- Visibility, sunrise/sunset times
- Weather condition with emoji icons

### 📅 Forecasting
- **7-Day Forecast** — daily max/min temp, description, rain probability
- **Hourly Forecast** — next 24 hours with temp, wind, rain probability
- Horizontal scrollable hourly cards

### 🌫️ Air Quality Index (AQI)
- AQI score (1–5) with color-coded label (Good → Very Poor)
- PM2.5, PM10, Ozone (O₃), NO₂ levels in μg/m³

### 🤖 AI-Based Smart Recommendations
All 6 categories fully implemented:
| Category | Examples |
|---|---|
| 👔 Clothing | Heavy coat / T-shirt / Umbrella recommendation |
| 🏃 Activity | Outdoor sports / Indoor activities / Swimming |
| 💊 Health | Heat stroke warning / UV index / Hydration alerts |
| 🚗 Travel | Road conditions / Flight delay risk / Fog warnings |
| 🌾 Agriculture | Irrigation advice / Frost risk / Crop care |
| 🏋️ Fitness | Outdoor run / Gym / Swimming based on conditions |

### 🤖 ML Predictions
- **Temperature Trend Predictor** — rising / falling / stable forecast
- **Anomaly Detection** — flags unusually warm/cold days
- Average change per day, min/max range

### 📊 Data Visualization (Chart.js)
- Temperature trend chart (max + min line chart, 7 days)
- Rain probability bar chart (7 days)
- City comparison bar chart (temp + humidity + wind)

### 🌍 City Comparison
- Compare up to 4 cities side by side
- Visual comparison chart
- Direct link to full report for each city

### 📍 Auto Location Detection
- IP-based location detection (no GPS required)
- Automatically fetches weather for your city

### 🗄️ Search History (SQLite Database)
- Every search saved to local SQLite database
- View all past searches with timestamp
- Statistics: total searches, most searched city
- Clear history option

### ⭐ Favorites
- Add/remove cities as favorites
- Quick access from home page
- Persisted in SQLite database

### ⚠️ Smart Alerts
- Extreme heat alert (>40°C)
- Extreme cold alert (<-5°C)
- High wind alert (>70 km/h)
- Thunderstorm alert
- Dense fog alert
- High humidity alert

### 🌐 REST API Endpoints
```
GET  /api/weather?city=Mumbai      → JSON current weather
GET  /api/forecast?city=Mumbai     → JSON 7-day forecast
POST /api/favorite                 → Toggle favorite city
GET  /api/autocomplete?q=Mum       → City autocomplete
```

---

## 🔑 Getting Your Free API Key

1. Go to https://openweathermap.org/api
2. Click "Sign Up" (free)
3. Go to "My API Keys" in your account
4. Copy the key
5. Open `api/weather_api.py` and replace:
   ```python
   API_KEY = "YOUR_OPENWEATHERMAP_API_KEY"
   ```
6. **Note:** Free tier includes current weather, 5-day forecast, AQI ✅

---

## 🎯 How to Present to MNC Recruiters

**Don't say:** *"I made a weather app"*

**Say:** *"I developed WeatherIQ — a full-stack weather intelligence system using Python, Flask, and REST APIs. It features real-time data visualization using Chart.js, an AI-based recommendation engine covering clothing, health, travel, and agriculture use cases, ML-based temperature trend prediction with anomaly detection, persistent storage using SQLite, and a production-grade MVC architecture."*

---

## 🏆 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.x + Flask |
| API | OpenWeatherMap REST API |
| Database | SQLite (via Python sqlite3) |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Charts | Chart.js 4.x |
| AI/ML | Rule-based engine + statistical trend analysis |
| Architecture | MVC (Models, Views, Controllers) |

---

## 📝 Resume Description

> *Developed a full-stack Weather Intelligence System in Python using Flask framework and OpenWeatherMap REST API. Implemented features including real-time weather monitoring, 7-day forecasting, air quality index, AI-based activity/health/agriculture recommendations, ML temperature trend prediction, Chart.js visualizations, multi-city comparison, and SQLite-backed search history. Followed MVC architecture with modular code structure.*

---

## 📄 License
MIT – Free to use, modify, and showcase.
