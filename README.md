# Pizza Delivery Route Planner

Simple Django app for planning Belfast pizza routes. Enter pickup and drop-off info plus vehicle efficiency and the app gathers:

- Address coordinates from OpenStreetMap Nominatim
- Driving directions from OpenRouteService
- Fuel prices from the UK Pump Prices API
- Live weather from Open-Meteo
- A folium map preview

## Prerequisites

- Python 3.11+ (for local runs)
- Docker Desktop (for containers)

## Local Development

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Visit http://127.0.0.1:8000/.

## Run with Docker

```bash
docker build -t pizza_delivery .
docker run --rm -p 8000:8000 --name pizza_delivery_app pizza_delivery
```

Go to http://localhost:8000/.

## Project Structure

- `pizza_delivery/` – project settings and URLs
- `orders/` – main app views and templates
- `templates/` – base layout plus form/result pages
- `static/` – CSS and background image
- `media/` – saved folium map HTML files

## How the App Works

1. User enters pickup, destination, and mpg (miles per litre).
2. App looks up both addresses with Nominatim to get coordinates.
3. Coordinates go to OpenRouteService to get route, distance, and ETA.
4. Distance, efficiency, and local fuel price create a cost estimate.
5. Open-Meteo supplies temperature, rain, snow, and wind at the destination.
6. Folium plots the route, start, and end on a Leaflet map.
7. Django renders the summary and map with a button to search again.

