"""
Durchschnittlicher Niederschlag in Wien (Jaenner-August) 1980-2026
Datenquelle: Open-Meteo Historical Weather API (ERA5-Land Reanalyse)
Kein API-Key noetig. Laeuft lokal mit normalem Internetzugriff.

pip install requests pandas matplotlib
"""

import requests
import pandas as pd
import matplotlib.pyplot as plt

LAT, LON = 48.2085, 16.3721  # Wien Stephansdom
START, END = "1980-01-01", "2026-08-09"

url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": LAT,
    "longitude": LON,
    "start_date": START,
    "end_date": END,
    "daily": "precipitation_sum",
    "timezone": "Europe/Berlin",
}

print("Lade Daten von Open-Meteo ...")
resp = requests.get(url, params=params, timeout=60)
resp.raise_for_status()
data = resp.json()["daily"]

df = pd.DataFrame({"date": pd.to_datetime(data["time"]), "precip": data["precipitation_sum"]})
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# Nur Jaenner bis August
df = df[df["month"] <= 8]

# Monatssummen pro Jahr
monthly = df.groupby(["year", "month"])["precip"].sum().reset_index()

# Durchschnitt je Monat ueber alle Jahre 1980-2026
avg_per_month = monthly.groupby("month")["precip"].mean()

monatsnamen = ["Jän", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug"]

fig, ax = plt.subplots(figsize=(9, 5.5))
bars = ax.bar(monatsnamen, avg_per_month.values, color="#378ADD")
ax.set_ylabel("Durchschnittlicher Niederschlag (mm)")
ax.set_title(f"Wien: Ø Monatsniederschlag Jän-Aug ({df['year'].min()}-{df['year'].max()})")
ax.bar_label(bars, fmt="%.0f mm")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig("wien_niederschlag.png", dpi=150)
plt.show()

print(avg_per_month.round(1))