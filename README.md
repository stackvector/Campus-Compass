# 🧭 Campus Compass — SRMIST Kattankulathur Interactive Campus Map

> An interactive campus navigation and map-editing prototype for **SRMIST Kattankulathur**, built with **Python, Flask, Folium, JavaScript, and SQLite**.

## 🌐 Live Demo

### 🚀 [Open Campus Compass](https://campus-compass-1-0tbt.onrender.com)

Explore the deployed interactive campus map directly in your browser.

---

## ✨ Features

### 🗺️ Interactive Campus Map

* Real geographic base layer centered on **SRMIST Kattankulathur**
* Coordinates: `12.8231, 80.0425`
* Zoomable and pannable map interface
* Switchable map layers:

  * CartoDB Voyager
  * OpenStreetMap
  * Satellite imagery

### 🎨 Categorized Campus Locations

Buildings and points of interest are organized using category-based colors:

| Category             | Color  |
| -------------------- | ------ |
| 🏫 Academic          | Blue   |
| 🛏️ Hostels          | Green  |
| 🍔 Food & Dining     | Orange |
| 🏥 Medical           | Red    |
| 🏟️ Sports           | Purple |
| 🚌 Transport / Gates | Cyan   |
| 🛠️ Services         | Pink   |

### 🔍 Search & Discovery

* Search buildings, departments, and location tags
* Instant search suggestions
* Automatically moves the map to the selected location
* Highlights the selected geometry
* Category-based filtering

### 📍 Location Details

Selecting a location opens a slide-over information drawer containing:

* Building / location name
* Floor information
* Description
* Tags
* Additional metadata
* Directions / routing options

### 🚶 Walking Route Planner

The application includes graph-based walking navigation:

* Select a starting point and destination
* Calculates a shortest walking path
* Displays total distance in meters
* Estimates walking time in minutes

### ✏️ Visual Map Editor

The `/editor` interface provides tools for building and modifying the campus map without manually editing the underlying data.

Features include:

* Draw custom building polygons
* Add Point-of-Interest markers
* Trace walking pathways
* Inspect existing features
* Edit and delete map objects
* Pan and navigation tools
* JSON data backup
* Reset / restore map data

---

## 🛠️ Tech Stack

**Backend**

* Python
* Flask
* SQLite

**Mapping & Geospatial**

* Folium
* Leaflet
* OpenStreetMap
* CartoDB
* Satellite imagery

**Frontend**

* HTML
* CSS
* JavaScript

**Deployment**

* Render
* Gunicorn

---

## 📁 Project Structure

```text
Campus-Compass/
│
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── render.yaml            # Render deployment configuration
├── test_app.py            # Automated tests
│
├── templates/             # HTML templates
├── static/                # CSS, JavaScript, and frontend assets
│
└── data/                  # Campus map / location data
```

> Project structure may evolve as the application is developed.

---

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/stackvector/Campus-Compass.git
cd Campus-Compass
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the Flask application

```bash
python app.py
```

### 4. Open the application

**Student Map**

```text
http://127.0.0.1:5000/
```

**Visual Map Editor**

```text
http://127.0.0.1:5000/editor
```

---

## 🧪 Testing

The project includes an automated test suite covering core application functionality.

Run:

```bash
python test_app.py
```

Currently includes **9 automated test cases**.

---

## ☁️ Deployment

The application is configured for deployment on **Render** using Gunicorn.

### Render configuration

**Build Command**

```bash
pip install -r requirements.txt
```

**Start Command**

```bash
gunicorn app:app
```

### Live application

🚀 **https://campus-compass-1-0tbt.onrender.com**

---

## 🎯 Project Goal

Campus Compass is a prototype exploring how a **custom campus navigation system** could make it easier for students to find buildings, departments, services, food outlets, hostels, and other important locations around SRMIST Kattankulathur.

The project focuses on combining:

* 🗺️ Interactive geospatial mapping
* 🔎 Location discovery
* 🚶 Graph-based navigation
* 🏷️ Structured campus data
* ✏️ Visual map editing

into a single campus-focused application.

---

## 🔮 Future Improvements

Potential future development includes:

* 📱 Mobile-friendly / native campus navigation
* 📍 Live user location tracking
* 🏫 More detailed building and floor information
* 🧑‍🤝‍🧑 Student community features
* 🎉 Club and campus event discovery
* 🍔 Food outlet information and availability
* 🚦 Crowd-density visualization
* 🧭 More advanced pedestrian routing
* ☁️ Persistent cloud-based map editing
* 🔐 Role-based admin / organizer access

---

## 👨‍💻 Author

**Lakshya Kumar**

B.Tech CSE — SRMIST

Built as an exploration of **Python backend development, geospatial applications, campus navigation, and interactive web mapping**.
