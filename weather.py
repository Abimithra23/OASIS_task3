"""
Basic Weather App
Fetches real-time weather data from OpenWeatherMap API.
Usage: python weather.py
"""

import json
import sys
import requests

# ── Configuration ────────────────────────────────────────────────────────────

API_KEY = "ef129cf2fb5495dde6aac040368f22df"
        # Replace with your OpenWeatherMap API key
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
TIMEOUT = 10  # seconds


# ── Helpers ───────────────────────────────────────────────────────────────────

def celsius_to_fahrenheit(c: float) -> float:
    return c * 9 / 5 + 32


def get_weather(location: str) -> dict:
    """
    Fetch weather data for a city name or ZIP code.
    Returns parsed JSON dict on success, raises on error.
    """
    # Determine query param: pure digits → ZIP code, else city name
    if location.isdigit():
        params = {"zip": location, "appid": API_KEY, "units": "metric"}
    else:
        params = {"q": location, "appid": API_KEY, "units": "metric"}

    response = requests.get(BASE_URL, params=params, timeout=TIMEOUT)

    if response.status_code == 200:
        return response.json()

    # Map common HTTP codes to friendly messages
    error_messages = {
        401: "Invalid API key. Get a free key at https://openweathermap.org/api",
        404: "Location not found. Check the city name or ZIP code and try again.",
        429: "Too many requests. Please wait a moment and try again.",
    }
    msg = error_messages.get(
        response.status_code,
        f"Unexpected error (HTTP {response.status_code}).",
    )
    raise ValueError(msg)


def display_weather(data: dict) -> None:
    """Pretty-print the weather data."""
    city        = data["name"]
    country     = data["sys"]["country"]
    temp_c      = data["main"]["temp"]
    temp_f      = celsius_to_fahrenheit(temp_c)
    feels_c     = data["main"]["feels_like"]
    feels_f     = celsius_to_fahrenheit(feels_c)
    humidity    = data["main"]["humidity"]
    description = data["weather"][0]["description"].title()
    wind_speed  = data["wind"]["speed"]          # m/s from API
    wind_kmh    = wind_speed * 3.6

    print()
    print(f"  Weather for {city}, {country}")
    print("  " + "─" * 36)
    print(f"  Condition   : {description}")
    print(f"  Temperature : {temp_c:.1f} °C  /  {temp_f:.1f} °F")
    print(f"  Feels like  : {feels_c:.1f} °C  /  {feels_f:.1f} °F")
    print(f"  Humidity    : {humidity}%")
    print(f"  Wind speed  : {wind_kmh:.1f} km/h  ({wind_speed:.1f} m/s)")
    print()


# ── Main loop ─────────────────────────────────────────────────────────────────

def main() -> None:
    print("╔══════════════════════════════════════╗")
    print("║         Basic Weather App            ║")
    print("╚══════════════════════════════════════╝")

    if API_KEY == "your_api_key_here":
        print("\n⚠  No API key set.")
        print("   Edit weather.py and replace 'your_api_key_here'")
        print("   with your free key from https://openweathermap.org/api\n")
        sys.exit(1)

    while True:
        try:
            location = input("Enter city name or ZIP code (or 'quit' to exit): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if location.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if not location:
            print("  ✗ Please enter a city name or ZIP code.\n")
            continue

        try:
            data = get_weather(location)
            display_weather(data)

        except requests.exceptions.ConnectionError:
            print("  ✗ Network error: could not reach the weather service.")
            print("    Check your internet connection and try again.\n")

        except requests.exceptions.Timeout:
            print(f"  ✗ Request timed out after {TIMEOUT} seconds. Try again.\n")

        except requests.exceptions.RequestException as exc:
            print(f"  ✗ Request failed: {exc}\n")

        except ValueError as exc:
            print(f"  ✗ {exc}\n")


if __name__ == "__main__":
    main()
