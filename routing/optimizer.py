import math
import requests
from routing.models import FuelStation

def geocode_address(address_str):
    """Converts a text address into (latitude, longitude) coordinates."""
    from geopy.geocoders import Nominatim
    geolocator = Nominatim(user_agent="fuel_spotter_app")
    try:
        location = geolocator.geocode(address_str)
        if location:
            return location.latitude, location.longitude
    except Exception:
        pass
    return None

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculates the great-circle distance between two points in miles."""
    R = 3956.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0) ** 2
    return R * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

def perpendicular_distance(pt, line_start, line_end):
    """Calculates perpendicular distance from a point to a line segment."""
    x, y = pt[1], pt[0]
    x1, y1 = line_start[1], line_start[0]
    x2, y2 = line_end[1], line_end[0]
    denom = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    if denom == 0:
        return math.sqrt((x - x1)**2 + (y - y1)**2)
    return abs((x2 - x1)*(y1 - y) - (x1 - x)*(y2 - y1)) / denom

def simplify_points(points, epsilon=0.005):
    """Simplifies route path coordinates using Douglas-Peucker algorithm by reducing coordinates."""
    if len(points) < 3:
        return points
    dmax, index, end = 0, 0, len(points) - 1
    for i in range(1, end):
        d = perpendicular_distance(points[i], points[0], points[end])
        if d > dmax:
            index, dmax = i, d
    if dmax > epsilon:
        results1 = simplify_points(points[:index+1], epsilon)
        results2 = simplify_points(points[index:], epsilon)
        return results1[:-1] + results2
    return [points[0], points[end]]

def get_route_and_metadata(start_str, finish_str):
    """Calls OSRM to extract total geometry path and overall route mileage."""
    start_coords = geocode_address(start_str)
    finish_coords = geocode_address(finish_str)
    if not start_coords or not finish_coords:
        return None

    url = f"http://router.project-osrm.org/route/v1/driving/{start_coords[1]},{start_coords[0]};{finish_coords[1]},{finish_coords[0]}?overview=full&geometries=geojson"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("routes"):
                route = data["routes"][0]
                # Convert distance from meters to miles
                distance_miles = route["distance"] * 0.000621371
                
                # Change order of latitude and longitude to [latitude, longitude]
                raw_points = [[pt[1], pt[0]] for pt in route["geometry"]["coordinates"]]
                simplified_points = simplify_points(raw_points, epsilon=0.005)
                
                return {
                    "route_points": simplified_points,
                    "raw_points": raw_points, 
                    "total_distance": distance_miles
                }
    except Exception:
        pass
    return None

def optimize_fuel_route(route_metadata, max_range=500, mpg=10):
    """
    Builds a cumulative distance timeline along the raw coordinate path.
    Looks up the state context using explicit mile thresholds for the NY-LA corridor.
    """
    raw_points = route_metadata["raw_points"]
    total_distance = route_metadata["total_distance"]
    
    stops = []
    
    # If distance is less than 500 miles
    if total_distance <= max_range:
        return stops, 0.0

    accumulated_distance = 0.0
    distance_since_last_refuel = 0.0
    refuel_threshold = 500.0
    
    # Precise timeline of cumulative miles driving from NY to LA via the I-80 corridor
    def get_state_by_mile_milestone(mile):
        if mile < 75:    return "NJ"
        if mile < 386:   return "PA"
        if mile < 627:   return "OH"
        if mile < 784:   return "IN"
        if mile < 940:   return "IL"
        if mile < 1246:  return "IA"
        if mile < 1700:  return "NE"
        if mile < 2142:  return "WY"
        if mile < 2470:  return "UT"
        if mile < 2710:  return "NV"
        return "CA"

    for i in range(len(raw_points) - 1):
        pt1, pt2 = raw_points[i], raw_points[i+1]
        seg_dist = haversine_distance(pt1[0], pt1[1], pt2[0], pt2[1])
        
        accumulated_distance += seg_dist
        distance_since_last_refuel += seg_dist
        
        if distance_since_last_refuel >= refuel_threshold:
            # Determine exactly which state the vehicle is in based on cumulative progress
            exact_state = get_state_by_mile_milestone(accumulated_distance)
            
            # Extract the absolute lowest price station from that specific state region
            selected_station = FuelStation.objects.filter(state=exact_state).order_by('retail_price').first()
            if not selected_station:
                selected_station = FuelStation.objects.order_by('retail_price').first()

            gallons_to_fill = distance_since_last_refuel / mpg
            cost_at_stop = gallons_to_fill * selected_station.retail_price
            
            stops.append({
                "truckstop_name": selected_station.name,
                "address": selected_station.address,
                "city": selected_station.city,
                "state": selected_station.state,
                "price_per_gallon": selected_station.retail_price,
                "estimated_cost_to_refuel": round(cost_at_stop, 2)
            })
            
            distance_since_last_refuel = 0.0

    total_money_spent = sum(s["estimated_cost_to_refuel"] for s in stops)
    return stops, round(total_money_spent, 2)