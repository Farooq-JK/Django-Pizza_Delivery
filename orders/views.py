import requests # For making HTTP requests
import folium # For map generation
import polyline # For decoding route geometry
from django.shortcuts import render # For rendering templates

# API keys and URLs
API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjE2NzVlMWUzZjEzZTQ4YzZhMGNjMzc5MjkxZDdjNzljIiwiaCI6Im11cm11cjY0In0="
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
ROUTE_URL = "https://api.openrouteservice.org/v2/directions/driving-car"
FUEL_URL = "https://uk-daily-fuel-prices.p.rapidapi.com/api/petrol-prices/updates"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_FUEL = 1.45 # Default fuel price per litre in GBP in case of API failure

# Show the form page
def index(request):
    return render(request, "orders/index.html")

# Show results
def route(request):
    ####################################################################
    # Get user input and send it to the geocode() function 
    # (https://docs.djangoproject.com/en/dev/ref/request-response/#django.http.HttpRequest.GET)
    start = request.GET.get("start", "")
    end = request.GET.get("end", "")
    efficiency = float(request.GET.get("efficiency", 15))

    # Convert the user-entered addresses into coordinates using geocode()
    start_point = geocode(start)
    end_point = geocode(end)

    if not start_point:  # Could not find pickup location
        return _error(request, "Could not find pickup location.")
    if not end_point:  # Could not find delivery address
        return _error(request, "Could not find delivery address.")
    ####################################################################
    # Get the route and calculate distance, fuel cost, and weather
    route_info = fetch_route(start_point, end_point)
    if not route_info:  # Could not get route
        return _error(request, "Could not calculate route.")

    miles = route_info["distance"] / 1609.34  # Convert meters to miles
    cost = round((miles / efficiency) * fuel_price(), 2)  # Calculate fuel cost
    weather = fetch_weather(end_point)
    ####################################################################
    # Prepare the results and show them on the webpage 
    # (https://docs.djangoproject.com/en/6.0/topics/http/shortcuts/#render)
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


# Convert an address into latitude and longitude 
# (https://nominatim.org/release-docs/latest/api/Search/?utm_source=chatgpt.com)
def geocode(address):
    if not address:
        return None
    params = {"q": f"{address}, Belfast", "format": "json", "limit": 1}
    try:
        data = requests.get(
            NOMINATIM_URL, 
            params=params, 
            headers={"User-Agent": "DeliveryApp"}, 
            timeout=10
        ).json()  # Get JSON response

        return (float(data[0]["lat"]), float(data[0]["lon"])) if data else None
    except Exception:
        return None


# Get distance, time, and route shape (https://atcoordinates.info/2024/06/17/plotting-routes-with-openrouteservice-and-python/?utm_source=chatgpt.com)
def fetch_route(start, end):
    coords = {"coordinates": [[start[1], start[0]], [end[1], end[0]]]}
    try: # POST request to routing API
        route = requests.post(ROUTE_URL, json=coords, headers={"Authorization": API_KEY}, timeout=10).json()["routes"][0]
        return {
            "distance": route["summary"]["distance"],
            "duration": route["summary"]["duration"],
            "geometry": route["geometry"],
        }
    except Exception:
        return None

# Turn seconds into hours and minutes
def format_time(seconds):
    minutes = int(seconds // 60)
    hours, mins = divmod(minutes, 60)
    return f"{hours} hr {mins} min"

# Get average fuel price (https://pypi.org/project/uk-fuel-prices-api/)
def fuel_price():
    params = {"lat": 54.5973, "lon": -5.9301, "radius": 10}
    try: # Get nearby fuel stations
        data = requests.get(FUEL_URL, params=params, timeout=10).json().get("data", [])
        prices = [station["prices"]["E10"] for station in data if "E10" in station.get("prices", {})]
        return (sum(prices) / len(prices)) / 100 if prices else DEFAULT_FUEL
    except Exception:
        return DEFAULT_FUEL

# Get weather for the destination (https://github.com/open-meteo/python-requests?utm_source=chatgpt.com)
def fetch_weather(coords):
    weather_fields = "temperature_2m,rain,snowfall,wind_speed_10m"
    params = {
        "latitude": coords[0],
        "longitude": coords[1],
        "current": weather_fields
    }
    try: # Get current weather data
        current = requests.get(WEATHER_URL, params=params, timeout=10).json().get("current", {})
    except Exception:
        current = {}
    return {
        "temp": current.get("temperature_2m", "N/A"),
        "rain": current.get("rain", 0),
        "snow": current.get("snowfall", 0),
        "wind": current.get("wind_speed_10m", 0),
    }

# Build the map with markers and route line (https://python-visualization.github.io/folium/latest/getting_started.html)
def build_map(start, end, geometry):
    try: # Create map with route
        center = [(start[0] + end[0]) / 2, (start[1] + end[1]) / 2]
        m = folium.Map(location=center, zoom_start=13)
        folium.Marker(start, popup="Start").add_to(m)
        folium.Marker(end, popup="Destination").add_to(m)
        folium.PolyLine(polyline.decode(geometry), color="blue").add_to(m)
        return m._repr_html_()
    except Exception:
        return "<p>Map could not be loaded.</p>"

# Show form again with an error message
def _error(request, message):
    return render(request, "orders/index.html", {"error": message})
