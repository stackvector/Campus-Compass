import math
import heapq
from models import WalkingPathModel, LocationModel, calculate_haversine_distance

class CampusRouter:
    @staticmethod
    def build_graph():
        """Construct adjacency graph from stored walking paths and location access points."""
        paths = WalkingPathModel.get_all()
        graph = {} # node_coord_tuple: [(neighbor_coord_tuple, distance_meters, path_name)]
        
        def add_node(coord):
            key = (round(coord[0], 5), round(coord[1], 5))
            if key not in graph:
                graph[key] = []
            return key

        for p in paths:
            coords = p['coordinates']
            name = p.get('name', 'Walkway')
            for i in range(len(coords) - 1):
                u = add_node(coords[i])
                v = add_node(coords[i+1])
                dist = calculate_haversine_distance(coords[i][0], coords[i][1], coords[i+1][0], coords[i+1][1])
                graph[u].append((v, dist, name))
                graph[v].append((u, dist, name))
                
        return graph

    @staticmethod
    def find_nearest_node(graph, target_lat, target_lng):
        """Find the closest node in graph to the given coordinates."""
        if not graph:
            return None, float('inf')
        best_node = None
        best_dist = float('inf')
        for node in graph.keys():
            d = calculate_haversine_distance(target_lat, target_lng, node[0], node[1])
            if d < best_dist:
                best_dist = d
                best_node = node
        return best_node, best_dist

    @staticmethod
    def get_route(start_lat, start_lng, end_lat, end_lng):
        """
        Calculate shortest walking path from start to end.
        Returns: {
            'coordinates': [[lat, lng], ...],
            'distance_meters': float,
            'time_minutes': int,
            'steps': [str]
        }
        """
        graph = CampusRouter.build_graph()
        if not graph:
            # Fallback direct line if no paths
            dist = calculate_haversine_distance(start_lat, start_lng, end_lat, end_lng)
            time_mins = max(1, round(dist / 75.0))
            return {
                'coordinates': [[start_lat, start_lng], [end_lat, end_lng]],
                'distance_meters': round(dist, 1),
                'time_minutes': time_mins,
                'steps': [f"Walk directly towards destination ({round(dist)} m)"]
            }

        start_node, start_dist = CampusRouter.find_nearest_node(graph, start_lat, start_lng)
        end_node, end_dist = CampusRouter.find_nearest_node(graph, end_lat, end_lng)

        # Dijkstra algorithm
        distances = {start_node: 0}
        previous = {}
        path_names = {}
        pq = [(0, start_node)]

        while pq:
            curr_dist, curr_node = heapq.heappop(pq)

            if curr_node == end_node:
                break

            if curr_dist > distances.get(curr_node, float('inf')):
                continue

            for neighbor, weight, pname in graph.get(curr_node, []):
                new_dist = curr_dist + weight
                if new_dist < distances.get(neighbor, float('inf')):
                    distances[neighbor] = new_dist
                    previous[neighbor] = curr_node
                    path_names[neighbor] = pname
                    heapq.heappush(pq, (new_dist, neighbor))

        # Reconstruct path
        if end_node not in distances:
            # Direct line fallback
            dist = calculate_haversine_distance(start_lat, start_lng, end_lat, end_lng)
            return {
                'coordinates': [[start_lat, start_lng], [end_lat, end_lng]],
                'distance_meters': round(dist, 1),
                'time_minutes': max(1, round(dist / 75.0)),
                'steps': [f"Walk towards destination ({round(dist)} m)"]
            }

        route_coords = []
        curr = end_node
        while curr:
            route_coords.append([curr[0], curr[1]])
            curr = previous.get(curr)
        route_coords.reverse()

        # Connect user start and end to the path
        final_coords = []
        if calculate_haversine_distance(start_lat, start_lng, route_coords[0][0], route_coords[0][1]) > 5:
            final_coords.append([start_lat, start_lng])
        final_coords.extend(route_coords)
        if calculate_haversine_distance(route_coords[-1][0], route_coords[-1][1], end_lat, end_lng) > 5:
            final_coords.append([end_lat, end_lng])

        total_distance = round(distances[end_node] + start_dist + end_dist, 1)
        time_minutes = max(1, math.ceil(total_distance / 75.0)) # ~75 meters/min (4.5 km/h)

        # Generate directional steps
        steps = [
            f"Start from departure point ({round(start_dist)} m to campus walkway)",
            f"Continue along campus network ({round(distances[end_node])} m)",
            f"Arrive at destination ({round(end_dist)} m)"
        ]

        return {
            'coordinates': final_coords,
            'distance_meters': total_distance,
            'time_minutes': time_minutes,
            'steps': steps
        }
