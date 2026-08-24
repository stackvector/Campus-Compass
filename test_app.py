import unittest
import json
from app import app
from database import init_db
from seed_data import seed_database
from models import LocationModel, WalkingPathModel

class TestCampusCompass(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_01_index_page(self):
        """Test student facing campus map page."""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        self.assertIn("Campus Compass", content)
        self.assertIn("SRMIST Kattankulathur", content)
        self.assertIn("mapSearchInput", content)
        self.assertIn("campusMap", content)
        self.assertIn("Academic", content)
        self.assertIn("Hostel", content)
        self.assertIn("Food", content)
        print("[PASS] Student map view loaded successfully")

    def test_02_map_embed(self):
        """Test Folium rendered map HTML."""
        response = self.app.get('/map-embed')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        self.assertIn("leaflet", content.lower())
        self.assertIn("Tech Park", content)
        self.assertIn("University Building", content)
        print("[PASS] Folium interactive map HTML renders building polygons and POIs")

    def test_03_editor_page(self):
        """Test admin / map editor page."""
        response = self.app.get('/editor')
        self.assertEqual(response.status_code, 200)
        content = response.data.decode('utf-8')
        self.assertIn("Map Editor", content)
        self.assertIn("drawPointBtn", content)
        self.assertIn("drawPolygonBtn", content)
        self.assertIn("drawPathBtn", content)
        self.assertIn("inspectorList", content)
        print("[PASS] Admin Map Editor page loaded successfully")

    def test_04_api_get_locations(self):
        """Test GET /api/locations endpoint."""
        response = self.app.get('/api/locations')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        self.assertGreater(data['count'], 20)
        
        # Verify polygon building exists
        tp = next((loc for loc in data['locations'] if loc['name'] == 'Tech Park (TP)'), None)
        self.assertIsNotNone(tp)
        self.assertEqual(tp['geom_type'], 'Polygon')
        self.assertEqual(tp['category'], 'Academic')
        self.assertEqual(len(tp['coordinates']), 4)
        print(f"[PASS] Retrieved {data['count']} locations. Tech Park polygon verified.")

    def test_05_api_category_filter(self):
        """Test category filtering."""
        response = self.app.get('/api/locations?category=Food')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        for loc in data['locations']:
            self.assertEqual(loc['category'], 'Food')
        print(f"[PASS] Category filter works: {data['count']} food outlets found.")

    def test_06_api_search_filter(self):
        """Test search filter."""
        response = self.app.get('/api/locations?search=Java')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertGreaterEqual(data['count'], 1)
        self.assertIn("Java Canteen", data['locations'][0]['name'])
        print(f"[PASS] Search filter verified for 'Java': {data['locations'][0]['name']}")

    def test_07_api_create_and_delete_location(self):
        """Test creating a new building polygon, updating it, and deleting it."""
        # 1. Create Polygon
        new_loc_payload = {
            "name": "New Research & Innovation Center",
            "category": "Academic",
            "geom_type": "Polygon",
            "coordinates": [
                [12.8250, 80.0470],
                [12.8250, 80.0480],
                [12.8240, 80.0480],
                [12.8240, 80.0470]
            ],
            "floor_info": "5 Floors with AI supercomputing cluster",
            "tags": "AI, Robotics, Innovation",
            "description": "State of the art incubation center"
        }
        res_create = self.app.post(
            '/api/locations',
            data=json.dumps(new_loc_payload),
            content_type='application/json'
        )
        self.assertEqual(res_create.status_code, 201)
        created_loc = json.loads(res_create.data)['location']
        loc_id = created_loc['id']
        self.assertEqual(created_loc['name'], "New Research & Innovation Center")
        print(f"[PASS] Created new building polygon ID #{loc_id}")

        # 2. Update Location
        update_payload = {
            "name": "New Research & Innovation Center (Updated)",
            "category": "Academic",
            "geom_type": "Polygon",
            "coordinates": created_loc['coordinates'],
            "floor_info": "6 Floors with Cleanrooms",
            "tags": "AI, Robotics, Cleanrooms",
            "description": "Updated description"
        }
        res_update = self.app.put(
            f'/api/locations/{loc_id}',
            data=json.dumps(update_payload),
            content_type='application/json'
        )
        self.assertEqual(res_update.status_code, 200)
        updated_loc = json.loads(res_update.data)['location']
        self.assertEqual(updated_loc['floor_info'], "6 Floors with Cleanrooms")
        print(f"[PASS] Updated building polygon ID #{loc_id}")

        # 3. Delete Location
        res_delete = self.app.delete(f'/api/locations/{loc_id}')
        self.assertEqual(res_delete.status_code, 200)
        print(f"[PASS] Deleted building polygon ID #{loc_id}")

    def test_08_api_walking_route(self):
        """Test walking route computation."""
        # Main Gate to Tech Park
        start_lat, start_lng = 12.8210, 80.0422
        end_lat, end_lng = 12.8248, 80.0452
        response = self.app.get(f'/api/route?start_lat={start_lat}&start_lng={start_lng}&end_lat={end_lat}&end_lng={end_lng}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'success')
        route = data['route']
        self.assertGreater(route['distance_meters'], 0)
        self.assertGreater(route['time_minutes'], 0)
        self.assertGreater(len(route['coordinates']), 1)
        self.assertGreater(len(route['steps']), 0)
        print(f"[PASS] Walking route calculated: {route['distance_meters']} meters, ~{route['time_minutes']} mins, {len(route['steps'])} steps")

    def test_09_api_export(self):
        """Test exporting campus data as JSON."""
        response = self.app.get('/api/export')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content_type, 'application/json')
        data = json.loads(response.data)
        self.assertIn("locations", data)
        self.assertIn("walking_paths", data)
        print(f"[PASS] Exported dataset containing {len(data['locations'])} locations and {len(data['walking_paths'])} paths")

if __name__ == '__main__':
    unittest.main()
