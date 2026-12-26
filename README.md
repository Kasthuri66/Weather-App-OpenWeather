# Project 05: Weather App with Live OpenWeather API

## Overview
A Python command-line application that fetches real-time current weather (temperature, humidity, wind speed, condition) and a 5-day forecast using the OpenWeatherMap REST API.

## Protecting the API Key
- The secret API key is stored inside a local `.env` file (`OPENWEATHER_KEY`) and loaded via `python-dotenv`.
- `.env` is excluded from version control using `.gitignore` so the key is never committed to GitHub.

## How to Run
1. Install dependencies:
   ```bash
   pip install requests python-dotenv