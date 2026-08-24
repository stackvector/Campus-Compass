import json
import math
from database import get_db_connection

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in meters between two lat/lon points."""
    R = 6371000  # Radius of earth in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def calculate_polyline_distance(coords):
    """Calculate total distance of a coordinate list in meters."""
    if not coords or len(coords) < 2:
        return 0
    total = 0
    for i in range(len(coords) - 1):
        total += calculate_haversine_distance(
            coords[i][0], coords[i][1],
            coords[i+1][0], coords[i+1][1]
        )
    return round(total, 1)

def get_polygon_centroid(coords):
    """Compute approximate centroid of a polygon [lat, lng] array."""
    if not coords:
        return [0, 0]
    lat_sum = sum(p[0] for p in coords)
    lng_sum = sum(p[1] for p in coords)
    return [round(lat_sum / len(coords), 6), round(lng_sum / len(coords), 6)]

class LocationModel:
    @staticmethod
    def get_all(category=None, search=None):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM locations"
        params = []
        conditions = []
        
        if category and category.lower() != 'all':
            conditions.append("category = ?")
            params.append(category)
            
        if search:
            conditions.append("(name LIKE ? OR description LIKE ? OR tags LIKE ?)")
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])
            
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
        query += " ORDER BY name ASC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for r in rows:
            loc = dict(r)
            loc['coordinates'] = json.loads(loc['coordinates'])
            loc['metadata'] = json.loads(loc['metadata']) if loc['metadata'] else {}
            # Compute centroid for polygon
            if loc['geom_type'] == 'Polygon':
                loc['centroid'] = get_polygon_centroid(loc['coordinates'])
            else:
                loc['centroid'] = loc['coordinates']
            results.append(loc)
        return results

    @staticmethod
    def get_by_id(loc_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM locations WHERE id = ?", (loc_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return None
        loc = dict(row)
        loc['coordinates'] = json.loads(loc['coordinates'])
        loc['metadata'] = json.loads(loc['metadata']) if loc['metadata'] else {}
        if loc['geom_type'] == 'Polygon':
            loc['centroid'] = get_polygon_centroid(loc['coordinates'])
        else:
            loc['centroid'] = loc['coordinates']
        return loc

    @staticmethod
    def create(name, category, coordinates, geom_type='Point', tags='', description='', floor_info='', metadata=None):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        coords_json = json.dumps(coordinates) if not isinstance(coordinates, str) else coordinates
        meta_json = json.dumps(metadata) if metadata and not isinstance(metadata, str) else (metadata or '{}')
        
        cursor.execute("""
            INSERT INTO locations (name, category, tags, description, geom_type, coordinates, floor_info, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, category, tags, description, geom_type, coords_json, floor_info, meta_json))
        
        new_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return LocationModel.get_by_id(new_id)

    @staticmethod
    def update(loc_id, name, category, coordinates, geom_type='Point', tags='', description='', floor_info='', metadata=None):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        coords_json = json.dumps(coordinates) if not isinstance(coordinates, str) else coordinates
        meta_json = json.dumps(metadata) if metadata and not isinstance(metadata, str) else (metadata or '{}')
        
        cursor.execute("""
            UPDATE locations
            SET name = ?, category = ?, tags = ?, description = ?, geom_type = ?, 
                coordinates = ?, floor_info = ?, metadata = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (name, category, tags, description, geom_type, coords_json, floor_info, meta_json, loc_id))
        
        conn.commit()
        conn.close()
        return LocationModel.get_by_id(loc_id)

    @staticmethod
    def delete(loc_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM locations WHERE id = ?", (loc_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0


class WalkingPathModel:
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM walking_paths ORDER BY id ASC")
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for r in rows:
            path = dict(r)
            path['coordinates'] = json.loads(path['coordinates'])
            results.append(path)
        return results

    @staticmethod
    def get_by_id(path_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM walking_paths WHERE id = ?", (path_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return None
        path = dict(row)
        path['coordinates'] = json.loads(path['coordinates'])
        return path

    @staticmethod
    def create(name, coordinates, path_type='Walkway'):
        coords = coordinates if isinstance(coordinates, list) else json.loads(coordinates)
        distance = calculate_polyline_distance(coords)
        coords_json = json.dumps(coords)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO walking_paths (name, path_type, coordinates, distance_meters)
            VALUES (?, ?, ?, ?)
        """, (name, path_type, coords_json, distance))
        
        new_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return WalkingPathModel.get_by_id(new_id)

    @staticmethod
    def delete(path_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM walking_paths WHERE id = ?", (path_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0
