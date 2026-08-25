"""
Niederschlagssumme Mistelbach (Niederösterreich), Jänner-Juli, je Jahr seit 1950
Datenquelle: Open-Meteo Historical Weather API (ERA5, keine Anmeldung nötig)
"""

import requests
import pandas as pd
import matplotlib.pyplot as plt

# Koordinaten Mistelbach, NÖ
LAT, LON = 48.5667, 16.5667
START, END = "1950-01-01", "2026-07-31"

resp = requests.get(
    "https://archive-daruntapi.open-meteo.com/v1/archive",
    params={
        "latitude": LAT,
        "longitude": LON,
        "start_date": START,
        "end_date": END,
        "daily": "precipitation_sum",
        "timezone": "Europe/Vienna",
    },
    timeout=60,
)
resp.raise_for_status()
data = resp.json()["daily"]

df = pd.DataFrame({"date": pd.to_datetime(data["time"]), "precip_mm": data["precipitation_sum"]})
df = df[df["date"].dt.month <= 7]
df["year"] = df["date"].dt.year

yearly = df.groupby("year")["precip_mm"].sum()

fig, ax = plt.subplots(figsize=(14, 5))
ax.bar(yearly.index, yearly.values, color="#3b82f6")
ax.set_ylabel("Niederschlag (mm)")
ax.set_xlabel("Jahr")
ax.set_title("Mistelbach: Niederschlagssumme Jänner-Juli je Jahr (1950-2026)\n(Quelle: Open-Meteo / ERA5)")
plt.tight_layout()
plt.savefig("niederschlag_mistelbach.png", dpi=150)
plt.show()
