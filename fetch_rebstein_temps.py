#!/usr/bin/env python3
import requests
import pandas as pd
from datetime import datetime
import csv

# Rebstein, Schweiz Koordinaten
latitude = 47.47
longitude = 9.57

# Open-Meteo Historical API aufrufen
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": latitude,
    "longitude": longitude,
    "start_date": "1950-01-01",
    "end_date": "2025-12-31",
    "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean",
    "timezone": "Europe/Zurich"
}

print(f"Fetching data from Open-Meteo for Rebstein ({latitude}, {longitude})...")
response = requests.get(url, params=params)
response.raise_for_status()

data = response.json()
daily_data = data["daily"]

# DataFrame erstellen
df = pd.DataFrame({
    "date": pd.to_datetime(daily_data["time"]),
    "temp_max": daily_data["temperature_2m_max"],
    "temp_min": daily_data["temperature_2m_min"],
    "temp_mean": daily_data["temperature_2m_mean"]
})

# Jahr und Monat extrahieren
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# Monatliche Aggregationen berechnen
monthly_stats = df.groupby(["year", "month"]).agg({
    "temp_mean": "mean",
    "temp_max": "max",
    "temp_min": "min"
}).round(2)

# Reset Index für bessere CSV-Struktur
monthly_stats = monthly_stats.reset_index()
monthly_stats.columns = ["Jahr", "Monat", "Durchschnittstemperatur (°C)", "Höchsttemperatur (°C)", "Tiefsttemperatur (°C)"]

# Datum formatieren
monthly_stats["Datum"] = pd.to_datetime(
    monthly_stats["Jahr"].astype(str) + "-" +
    monthly_stats["Monat"].astype(str).str.zfill(2) + "-01"
)

# Spalten neu ordnen
monthly_stats = monthly_stats[["Datum", "Jahr", "Monat", "Durchschnittstemperatur (°C)", "Höchsttemperatur (°C)", "Tiefsttemperatur (°C)"]]

# CSV speichern
output_file = "rebstein_temperaturen_1950_2025.csv"
monthly_stats.to_csv(output_file, index=False, encoding="utf-8-sig")

print(f"✓ CSV-Datei erstellt: {output_file}")
print(f"✓ Zeitraum: 1950-01-01 bis 2025-12-31")
print(f"✓ Gesamte Monate: {len(monthly_stats)}")
print(f"\nErste 5 Zeilen:")
print(monthly_stats.head())
print(f"\nLetzte 5 Zeilen:")
print(monthly_stats.tail())
