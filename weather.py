#!/usr/bin/env python3
"""Current weather for any city, using Open-Meteo (no API key needed).

Usage:
    python weather.py --city Dhaka
    python weather.py                # default city: Dhaka

Requires: requests  (pip install -r requirements.txt)
"""

import argparse
import sys

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10

# Plain-English descriptions for WMO weather codes.
WEATHER_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow",
    73: "Snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def describe(code):
    """Return a plain-English description for a WMO weather code."""
    return WEATHER_DESCRIPTIONS.get(code, "Unknown weather")


def get_location(city):
    """Resolve a city name to latitude/longitude via Open-Meteo geocoding."""
    response = requests.get(
        GEOCODING_URL, params={"name": city, "count": 1}, timeout=TIMEOUT
    )
    response.raise_for_status()
    data = response.json()
    results = data.get("results")
    if not results:
        return None
    place = results[0]
    return {
        "name": place.get("name", city),
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def get_weather(latitude, longitude):
    """Fetch current conditions for given coordinates."""
    response = requests.get(
        FORECAST_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        },
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return response.json()["current"]


def main():
    parser = argparse.ArgumentParser(description="Show current weather for a city.")
    parser.add_argument("--city", default="Dhaka", help="City name (default: Dhaka)")
    args = parser.parse_args()

    try:
        location = get_location(args.city)
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 429:
            print("Sorry, the weather service is busy right now (daily limit reached). Please try again later.")
        else:
            print("Sorry, could not reach the weather service. Check your internet and try again.")
        sys.exit(1)
    except requests.exceptions.RequestException:
        print("Sorry, could not reach the weather service. Check your internet and try again.")
        sys.exit(1)

    if location is None:
        print(f"Sorry, I could not find the city '{args.city}'. Check the spelling and try again.")
        sys.exit(1)

    try:
        current = get_weather(location["latitude"], location["longitude"])
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 429:
            print("Sorry, the weather service is busy right now (daily limit reached). Please try again later.")
        else:
            print("Sorry, could not reach the weather service. Check your internet and try again.")
        sys.exit(1)
    except requests.exceptions.RequestException:
        print("Sorry, could not reach the weather service. Check your internet and try again.")
        sys.exit(1)

    place = location["name"]
    if location["country"]:
        place += f", {location['country']}"

    print(f"Weather in {place}")
    print(f"Temperature: {current['temperature_2m']}°C")
    print(f"Humidity: {current['relative_humidity_2m']}%")
    print(f"Wind speed: {current['wind_speed_10m']} km/h")
    print(f"Condition: {describe(current['weather_code'])}")


if __name__ == "__main__":
    main()
