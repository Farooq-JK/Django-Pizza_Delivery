import requests # to make HTTP requests to the API
import folium # to create a map of the route
import polyline # to decode the polyline of the route
from django.shortcuts import render # to render the templates

# API keys and URLs
API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjE2NzVlMWUzZjEzZTQ4YzZhMGNjMzc5MjkxZDdjNzljIiwiaCI6Im11cm11cjY0In0="
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
ROUTE_URL = "https://api.openrouteservice.org/v2/directions/driving-car"
FUEL_URL = "https://uk-pump-prices-api.netlify.app/api/petrol-prices/nearby"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_FUEL = 1.45

# Show the main form page
def index(request):
    # Show the main form page
    return render(request, "orders/index.html")

# Process the route form and display results
def route(request):
    # Process the route form and display results
    start = request.GET.get("start", "").strip()
    end = request.GET.get("end", "").strip()
    efficiency = float(request.GET.get("efficiency", 15))
    start_point = geocode(start)
    end_point = geocode(end)
    # If the start point is not found, return an error
    if not start_point:
        return _error(request, "Could not find pickup location.")
        # If the end point is not found, return an error
    if not end_point:
        return _error(request, "Could not find delivery address.")

    route_info = fetch_route(start_point, end_point)
    # If the route is not found, return an error
    if not route_info:
        return _error(request, "Could not calculate route.")

    # Calculate the distance in miles
    miles = route_info["distance"] / 1609.34
    cost = round((miles / efficiency) * fuel_price(), 2)
    weather = fetch_weather(end_point)
    # Create a context dictionary to pass to the template
    context = {
        "start": start,
        "end": end,
        "distance": round(miles, 1),
        "time": format_time(route_info["duration"]),
        "cost": cost,
        "map_html": build_map(start_point, end_point, route_info["geometry"]),
        **weather,
    }
    return render(request, "orders/result.html", context)

# Turn an address into lat/lon numbers
def geocode(address):
    # Turn an address into lat/lon numbers
    if not address:
        return None
    params = {"q": f"{address}, Belfast", "format": "json", "limit": 1}
    # Try to get the data from the API
    try:
        data = requests.get(NOMINATIM_URL, params=params, headers={"User-Agent": "DeliveryApp"}, timeout=10).json()
        return (float(data[0]["lat"]), float(data[0]["lon"])) if data else None
    # If the data is not found, return None
    except Exception:
        return None

# Ask OpenRouteService for distance, duration, geometry
def fetch_route(start, end):
    # Ask OpenRouteService for distance, duration, geometry
    coords = {"coordinates": [[start[1], start[0]], [end[1], end[0]]]}
    # Try to get the data from the API
    try:
        route = requests.post(ROUTE_URL, json=coords, headers={"Authorization": API_KEY}, timeout=10).json()["routes"][0]
        return {
            "distance": route["summary"]["distance"],
            "duration": route["summary"]["duration"],
            "geometry": route["geometry"],
        }
    # If the data is not found, return None
    except Exception:
        return None

# Convert seconds into an hours/minutes string
def format_time(seconds):
    # Convert seconds into an hours/minutes string
    minutes = int(seconds // 60)
    hours, mins = divmod(minutes, 60)
    return f"{hours} hr {mins} min"

# Look up average local fuel price
def fuel_price():
    # Look up average local fuel price
    params = {"lat": 54.5973, "lon": -5.9301, "radius": 10}
    # Try to get the data from the API
    try:
        data = requests.get(FUEL_URL, params=params, timeout=10).json().get("data", [])
        prices = [station["prices"]["E10"] for station in data if "E10" in station.get("prices", {})]
        return (sum(prices) / len(prices)) / 100 if prices else DEFAULT_FUEL
    # If the data is not found, return the default fuel price
    except Exception:
        return DEFAULT_FUEL

# Get current weather at the destination
def fetch_weather(coords):
    # Get current weather at the destination
    params = {"latitude": coords[0], "longitude": coords[1], "current": "temperature_2m,precipitation,rain,snowfall,wind_speed_10m"}
    # Try to get the data from the API
    try:
        current = requests.get(WEATHER_URL, params=params, timeout=10).json().get("current", {})
    # If the data is not found, return an empty dictionary
    except Exception:
        current = {}
    return {
        "temp": current.get("temperature_2m", "N/A"),
        "rain": current.get("rain", 0),
        "snow": current.get("snowfall", 0),
        "wind": current.get("wind_speed_10m", 0),
    }

# Draw markers and route line on a folium map
def build_map(start, end, geometry):
    # Draw markers and route line on a folium map
    # Try to get the data from the API
    try:
        center = [(start[0] + end[0]) / 2, (start[1] + end[1]) / 2]
        m = folium.Map(location=center, zoom_start=13)
        folium.Marker(start, popup="Start").add_to(m)
        folium.Marker(end, popup="Destination").add_to(m)
        folium.PolyLine(polyline.decode(geometry), color="blue").add_to(m)
        return m._repr_html_()
    # If the data is not found, return an error message
    except Exception:
        return "<p>Map could not be loaded.</p>"

# Re-render the form with an error message
def _error(request, message):
    # Re-render the form with an error message
    return render(request, "orders/index.html", {"error": message})
