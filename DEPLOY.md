# 🚀 WeatherIQ — Deployment Guide

## ✅ Option 1: Render.com (RECOMMENDED — Free & Easy)

1. Go to https://render.com → Sign up (free)
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repo (or upload files)
4. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
   - **Runtime:** Python 3
5. Click **Deploy** → Your app will be live in 2 minutes!
6. URL: `https://weatheriq.onrender.com` (free subdomain)

---

## ✅ Option 2: Railway.app (Also Free)

1. Go to https://railway.app → Sign up
2. Click **"New Project"** → **"Deploy from GitHub"**
3. Upload your project folder
4. Railway auto-detects Python and runs it
5. Live in < 1 minute!

---

## ✅ Option 3: Heroku

```bash
# Install Heroku CLI first
heroku login
heroku create weatheriq-app
git init
git add .
git commit -m "WeatherIQ deploy"
heroku git:remote -a weatheriq-app
git push heroku main
heroku open
```

---

## ✅ Option 4: Run Locally (Development)

```bash
pip install -r requirements.txt
python app.py
# Open: http://localhost:5000
```

---

## 📁 Files for Deployment

| File | Purpose |
|---|---|
| `Procfile` | Tells Heroku/Render how to start the app |
| `runtime.txt` | Python version specification |
| `render.yaml` | Render.com auto-configuration |
| `requirements.txt` | Python dependencies |

---

## ⚠️ Important Note

WeatherIQ uses **Open-Meteo API** — completely FREE, no API key needed.
The app works out of the box with zero configuration.

---

## 🌐 After Deployment

Your app will be accessible at a public URL like:
- `https://weatheriq.onrender.com`
- `https://weatheriq.up.railway.app`

Share this URL with anyone — works on mobile & desktop!
