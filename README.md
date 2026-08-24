# 🧭 Campus Compass — SRMIST Kattankulathur Interactive Campus Map

An interactive, custom campus map and visual editor prototype for **SRMIST Kattankulathur** built with **Python, Flask, Folium, and SQLite**.

---

## ✨ Features

- 🗺️ **Real Geographic Base Layer**: Centered on SRMIST Kattankulathur (`12.8231, 80.0425`, zoom 17) with switchable CartoDB Voyager, OpenStreetMap, and Satellite imagery.
- 🎨 **Category-Coded Building Polygons**: Academic (Blue), Hostels (Green), Food & Dining (Orange), Medical (Red), Sports (Purple), Transport/Gates (Cyan), Services (Pink).
- 🔍 **Instant Search & Auto-Suggest**: Search buildings, departments, or tags with smooth camera fly-to and geometry highlighting.
- 🏷️ **Category Filter Bar**: Filter features by Academic, Hostels, Food, Medical, Sports, etc.
- 📱 **Slide-Over Location Drawer**: Shows floor information, detailed descriptions, tags, metadata, and directions.
- 🚶 **Walking Path Route Planner**: Graph-based shortest-path routing with total distance (meters) and estimated walking time (minutes).
- ✏️ **Visual Map Editor (`/editor`)**:
  - Click-and-draw custom building polygons
  - Drop Point POIs anywhere on campus
  - Trace walking pathways
  - Feature Inspector with edit, delete, and pan tools
  - 1-Click JSON data backup & reset tools

---

## 🚀 Quick Local Setup

1. **Clone or Navigate to the project directory**:
   ```bash
   cd "path/to/new cc"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the application**:
   ```bash
   python app.py
   ```

4. **Open in your browser**:
   - **Student Map View**: `http://127.0.0.1:5000/`
   - **Visual Map Editor**: `http://127.0.0.1:5000/editor`

---

## 🧪 Running Automated Tests

Run the full automated test suite (9 test cases):
```bash
python test_app.py
```

---

## ☁️ Live Cloud Deployment (Render.com)

1. Push this project to GitHub.
2. Go to [Render.com](https://render.com) and click **New +** -> **Web Service**.
3. Connect your GitHub repository.
4. Render will automatically detect `render.yaml` or you can manually set:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Click **Deploy Web Service** — your app is live on HTTPS in ~2 minutes!
