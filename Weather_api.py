import os
import requests
from mcp.server import MCPServer
from loger import logger
from middlewar import logging_middleware

mcp = MCPServer("my-mcp-server")
EXPECTED_API_KEY = os.getenv("WEATHER_API_KEY", "my-secret-key-")

WEATHER_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "depositing rime fog",
    51: "light drizzle", 53: "moderate drizzle", 55: "dense drizzle",
    61: "slight rain", 63: "moderate rain", 65: "heavy rain",
    71: "slight snow", 73: "moderate snow", 75: "heavy snow",
    80: "rain showers", 95: "thunderstorm"
}


def is_authorized(api_key: str | None) -> bool:
    env_key = os.getenv("WEATHER_API_KEY")
    if env_key and env_key == EXPECTED_API_KEY:
        return True
    if api_key and api_key == EXPECTED_API_KEY:
        return True
    return False


def get_coordinates(location: str):
    """Convert city name to latitude/longitude using Open-Meteo's geocoding API"""
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": location, "count": 1}
    resp = requests.get(url, params=params, timeout=10)
    data = resp.json()

    if "results" not in data or len(data["results"]) == 0:
        return None

    result = data["results"][0]
    return {
        "lat": result["latitude"],
        "lon": result["longitude"],
        "name": result["name"],
        "country": result.get("country", "")
    }


def get_weather_data(lat: float, lon: float):
    """Fetch current weather for given coordinates"""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,weather_code",  # Air temperature measured at 2 meters above the ground.(2m)
        "timezone": "auto"
    }
    resp = requests.get(url, params=params, timeout=10)
    return resp.json()


@mcp.tool()
@logging_middleware
def get_weather(location: str, api_key: str | None = None) -> str:
    """Get current weather for a location"""

    logger.info("Tool Requested : get_weather")

    if not is_authorized(api_key):
        logger.warning("Unauthorized access to tool get_weather")
        return "Error: Unauthorized access. Invalid or missing API key."

    logger.info("Authentication successful for tool: get_weather")

    coords = get_coordinates(location)
    if coords is None:
        return f"Sorry, I couldn't find the location '{location}'."

    weather = get_weather_data(coords["lat"], coords["lon"])
    current = weather.get("current", {})
    temp = current.get("temperature_2m")
    code = current.get("weather_code")
    condition = WEATHER_CODES.get(code, "unknown conditions")

    result = f"Weather in {coords['name']}, {coords['country']}: {temp}°C, {condition}"
    logger.info(f"Weather fetched successfully for {coords['name']}")

    return result


if __name__ == "__main__":
    mcp.run()