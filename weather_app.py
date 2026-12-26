import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_KEY")

BASE = "https://api." + "openweathermap.org/data/2.5"
CURRENT_URL = f"{BASE}/weather"
FORECAST_URL = f"{BASE}/forecast"

CACHE = {}
CACHE_TTL = 300

def fetch_json(url, city):
    if not API_KEY:
        print("Error: OPENWEATHER_KEY not found in .env file.")
        return None

    try:
        response = requests.get(
            url,
            params={"q": city, "appid": API_KEY, "units": "metric"},
            timeout=10,
        )
    except requests.exceptions.RequestException:
        print("Network problem. Please check your internet connection.")
        return None

    if response.status_code == 404:
        print(f"City '{city}' not found. Please check the spelling.")
        return None
    if response.status_code == 401:
        print("Invalid or inactive API key (401). If new, wait a few minutes and try again.")
        return None
    if response.status_code != 200:
        print(f"API error: HTTP {response.status_code}")
        return None

    return response.json()

def get_weather_and_forecast(city):
    key = city.lower()
    now = time.time()

    if key in CACHE and (now - CACHE[key][0]) < CACHE_TTL:
        print("(Loaded from local cache)")
        return CACHE[key][1], CACHE[key][2]

    current_data = fetch_json(CURRENT_URL, city)
    if not current_data:
        return None, None

    forecast_data = fetch_json(FORECAST_URL, city)
    CACHE[key] = (now, current_data, forecast_data)
    return current_data, forecast_data

def display_weather(current, forecast):
    city_name = current.get("name", "Unknown")
    country = current.get("sys", {}).get("country", "")
    main = current.get("main", {})
    weather_list = current.get("weather", [{}])
    wind = current.get("wind", {})

    print("\n==============================================")
    print(f"  WEATHER REPORT: {city_name}, {country}")
    print("==============================================")
    print(f"Temperature : {main.get('temp', 'N/A')} °C")
    print(f"Humidity    : {main.get('humidity', 'N/A')}%")
    print(f"Condition   : {weather_list[0].get('description', 'N/A').capitalize()}")
    print(f"Wind Speed  : {wind.get('speed', 'N/A')} m/s")

    if forecast and "list" in forecast:
        print("\n--- 5-Day Forecast ---")
        print(f"{'DATE':<14} {'TEMP (°C)':<12} {'CONDITION'}")
        print("-" * 44)
        seen_dates = set()
        for entry in forecast["list"]:
            dt_txt = entry.get("dt_txt", "")
            date_part = dt_txt.split(" ")[0]
            if date_part not in seen_dates and ("12:00:00" in dt_txt or len(seen_dates) < 5):
                seen_dates.add(date_part)
                f_temp = entry.get("main", {}).get("temp", "N/A")
                f_desc = entry.get("weather", [{}])[0].get("description", "N/A").capitalize()
                print(f"{date_part:<14} {str(f_temp):<12} {f_desc}")
                if len(seen_dates) == 5:
                    break
    print("==============================================\n")

def main():
    print("=== Live OpenWeather CLI App ===")
    while True:
        city = input("Enter city name (press Enter to quit): ").strip()
        if not city:
            print("Goodbye!")
            break
        current, forecast = get_weather_and_forecast(city)
        if current:
            display_weather(current, forecast)

if __name__ == "__main__":
    main()