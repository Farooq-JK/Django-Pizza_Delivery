# Pizza Delivery Route Planner

A Django web application that helps a pizza shop plan delivery routes using live data from multiple public APIs. 
The app calculates the route, travel time, fuel cost, and weather, and shows the results on an interactive map.

## Features
- Convert addresses into coordinates  
- Get route, distance, and time  
- Estimate fuel cost  
- Show live weather conditions  
- Display a map with the full route  

## APIs Used
- **Nominatim (OpenStreetMap):** address → coordinates  
- **OpenRouteService:** route, distance, duration  
- **UK Pump Prices API:** live fuel prices  
- **Open-Meteo:** weather at destination  
- **OpenStreetMap Tiles:** map display  

## System Requirements
To run the application locally or inside Docker, the following components are required:
### Local Environment
- Python 3
- Django
- Pip
- Internet connection for API calls
### Docker Environment
- Docker desktop

## Install & Run Locally
```
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Visit: **http://127.0.0.1:8000/**

## Run With Docker
```
docker build -t pizza_delivery .
docker run -p 8000:8000 pizza_delivery
```
Go to: **http://localhost:8000/**

## Project Structure
- `pizza_delivery/` – Django project settings  
- `orders/` – views, API logic, templates  
- `templates/` – HTML pages  
- `static/` – CSS and images  

