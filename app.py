from flask import Flask, render_template, request, jsonify, Response
import json
from config import CATEGORIES, CAMPUS_CENTER_LAT, CAMPUS_CENTER_LNG, DEFAULT_ZOOM
from database import init_db
from models import LocationModel, WalkingPathModel
from map_builder import create_campus_map, render_map_html
from router import CampusRouter
from seed_data import seed_database
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

# Ensure DB is initialized and seeded on app startup
init_db()
seed_database(force_reset=False)

@app.route("/")
def index():
    """Student-facing campus map interface."""
    category = request.args.get('category', 'all')
    highlight_id = request.args.get('id', None)
    categories = CATEGORIES
    return render_template(
        "index.html",
        categories=categories,
        selected_category=category,
        highlight_id=highlight_id,
        campus_center=[CAMPUS_CENTER_LAT, CAMPUS_CENTER_LNG],
        default_zoom=DEFAULT_ZOOM
    )

@app.route("/map-embed")
def map_embed():
    """Returns rendered Folium map HTML directly."""
    category = request.args.get('category', None)
    highlight_id = request.args.get('id', None)
    html_content = render_map_html(selected_category=category, highlight_id=highlight_id)
    return html_content

@app.route("/editor")
@app.route("/admin")
def editor():
    """Visual Campus Map Editor for admins to add/draw polygons, POIs & paths."""
    categories = CATEGORIES
    return render_template(
        "editor.html",
        categories=categories,
        campus_center=[CAMPUS_CENTER_LAT, CAMPUS_CENTER_LNG],
        default_zoom=DEFAULT_ZOOM
    )

# ================= REST API ENDPOINTS =================

@app.route("/api/locations", methods=["GET"])
def api_get_locations():
    """Get all locations with optional category and search filters."""
    category = request.args.get("category")
    search = request.args.get("search")
    locations = LocationModel.get_all(category=category, search=search)
    return jsonify({"status": "success", "count": len(locations), "locations": locations})

@app.route("/api/locations/<int:loc_id>", methods=["GET"])
def api_get_location(loc_id):
    """Get specific location by ID."""
    loc = LocationModel.get_by_id(loc_id)
    if not loc:
        return jsonify({"status": "error", "message": "Location not found"}), 404
    return jsonify({"status": "success", "location": loc})

@app.route("/api/locations", methods=["POST"])
def api_create_location():
    """Create a new location (Point or Polygon)."""
    data = request.get_json()
    if not data or not data.get("name") or not data.get("category") or not data.get("coordinates"):
        return jsonify({"status": "error", "message": "Name, category, and coordinates are required"}), 400

    geom_type = data.get("geom_type", "Point")
    new_loc = LocationModel.create(
        name=data["name"].strip(),
        category=data["category"].strip(),
        coordinates=data["coordinates"],
        geom_type=geom_type,
        tags=data.get("tags", "").strip(),
        description=data.get("description", "").strip(),
        floor_info=data.get("floor_info", "").strip(),
        metadata=data.get("metadata", {})
    )
    return jsonify({"status": "success", "message": "Location created successfully", "location": new_loc}), 201

@app.route("/api/locations/<int:loc_id>", methods=["PUT"])
def api_update_location(loc_id):
    """Update an existing location."""
    data = request.get_json()
    if not data or not data.get("name") or not data.get("category") or not data.get("coordinates"):
        return jsonify({"status": "error", "message": "Name, category, and coordinates are required"}), 400

    updated_loc = LocationModel.update(
        loc_id=loc_id,
        name=data["name"].strip(),
        category=data["category"].strip(),
        coordinates=data["coordinates"],
        geom_type=data.get("geom_type", "Point"),
        tags=data.get("tags", "").strip(),
        description=data.get("description", "").strip(),
        floor_info=data.get("floor_info", "").strip(),
        metadata=data.get("metadata", {})
    )
    if not updated_loc:
        return jsonify({"status": "error", "message": "Location not found"}), 404
    return jsonify({"status": "success", "message": "Location updated successfully", "location": updated_loc})

@app.route("/api/locations/<int:loc_id>", methods=["DELETE"])
def api_delete_location(loc_id):
    """Delete a location by ID."""
    deleted = LocationModel.delete(loc_id)
    if not deleted:
        return jsonify({"status": "error", "message": "Location not found"}), 404
    return jsonify({"status": "success", "message": f"Location #{loc_id} deleted successfully"})

@app.route("/api/paths", methods=["GET"])
def api_get_paths():
    """Get all walking paths."""
    paths = WalkingPathModel.get_all()
    return jsonify({"status": "success", "count": len(paths), "paths": paths})

@app.route("/api/paths", methods=["POST"])
def api_create_path():
    """Create a new walking path polyline."""
    data = request.get_json()
    if not data or not data.get("name") or not data.get("coordinates"):
        return jsonify({"status": "error", "message": "Path name and coordinates are required"}), 400

    new_path = WalkingPathModel.create(
        name=data["name"].strip(),
        coordinates=data["coordinates"],
        path_type=data.get("path_type", "Walkway")
    )
    return jsonify({"status": "success", "message": "Walking path created successfully", "path": new_path}), 201

@app.route("/api/paths/<int:path_id>", methods=["DELETE"])
def api_delete_path(path_id):
    """Delete a walking path."""
    deleted = WalkingPathModel.delete(path_id)
    if not deleted:
        return jsonify({"status": "error", "message": "Walking path not found"}), 404
    return jsonify({"status": "success", "message": f"Walking path #{path_id} deleted successfully"})

@app.route("/api/route", methods=["GET"])
def api_calculate_route():
    """Calculate walking route between start and destination."""
    try:
        start_lat = float(request.args.get("start_lat"))
        start_lng = float(request.args.get("start_lng"))
        end_lat = float(request.args.get("end_lat"))
        end_lng = float(request.args.get("end_lng"))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Valid start_lat, start_lng, end_lat, and end_lng are required"}), 400

    route_data = CampusRouter.get_route(start_lat, start_lng, end_lat, end_lng)
    return jsonify({"status": "success", "route": route_data})

@app.route("/api/reset-data", methods=["POST"])
def api_reset_data():
    """Reset database with clean SRMIST Kattankulathur seed data."""
    seed_database(force_reset=True)
    return jsonify({"status": "success", "message": "Campus database reset to initial SRMIST data"})

@app.route("/api/export", methods=["GET"])
def api_export_data():
    """Export all campus locations and paths as JSON."""
    locations = LocationModel.get_all()
    paths = WalkingPathModel.get_all()
    export_payload = {
        "campus": "SRMIST Kattankulathur",
        "locations": locations,
        "walking_paths": paths
    }
    return Response(
        json.dumps(export_payload, indent=2),
        mimetype="application/json",
        headers={"Content-Disposition": "attachment;filename=campus_compass_data.json"}
    )

if __name__ == "__main__":
    print("Starting Campus Compass prototype on http://127.0.0.1:5000 ...")
    app.run(host="0.0.0.0", port=5000, debug=True)
