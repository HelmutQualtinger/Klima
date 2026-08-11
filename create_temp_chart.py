#!/usr/bin/env python3
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# CSV einlesen
df = pd.read_csv("rebstein_temperaturen_1950_2025.csv")
df["Datum"] = pd.to_datetime(df["Datum"])

# Gleitender Durchschnitt (12-Monats-Fenster)
df["rolling_avg"] = df["Durchschnittstemperatur (°C)"].rolling(window=12, center=True).mean()

# Diagramm erstellen
fig = go.Figure()

# Obere Grenze (Höchsttemperatur)
fig.add_trace(go.Scatter(
    x=df["Datum"],
    y=df["Höchsttemperatur (°C)"],
    fill=None,
    mode="lines",
    line=dict(color="rgba(0,0,0,0)"),
    showlegend=False,
    hoverinfo="skip"
))

# Untere Grenze (Tiefsttemperatur) mit Füllung dazwischen
fig.add_trace(go.Scatter(
    x=df["Datum"],
    y=df["Tiefsttemperatur (°C)"],
    fill="tonexty",
    mode="lines",
    line=dict(color="rgba(0,0,0,0)"),
    name="Min/Max pro Monat",
    fillcolor="rgba(31, 119, 180, 0.2)",
    hovertemplate="<b>%{x|%b %Y}</b><br>Max: %{text:.1f}°C<extra></extra>",
    text=df["Höchsttemperatur (°C)"],
    showlegend=True
))

# Durchschnittstemperatur als Hauptlinie
fig.add_trace(go.Scatter(
    x=df["Datum"],
    y=df["Durchschnittstemperatur (°C)"],
    mode="lines",
    name="Durchschnittstemperatur",
    line=dict(color="#1f77b4", width=2.5),
    hovertemplate="<b>%{x|%b %Y}</b><br>Ø: %{y:.1f}°C | Min: %{text:.1f}°C | Max: %{customdata:.1f}°C<extra></extra>",
    text=df["Tiefsttemperatur (°C)"],
    customdata=df["Höchsttemperatur (°C)"],
    showlegend=True
))

# Gleitender 12-Monats-Durchschnitt als Trend-Linie
fig.add_trace(go.Scatter(
    x=df["Datum"],
    y=df["rolling_avg"],
    mode="lines",
    name="Gleitender Durchschnitt (12 Monate)",
    line=dict(color="#ff7f0e", width=3),
    hovertemplate="<b>%{x|%b %Y}</b><br>Trend: %{y:.1f}°C<extra></extra>",
    showlegend=True
))

# Layout
fig.update_layout(
    title={
        "text": "Monatliche Temperaturen in Rebstein (1950–2025)",
        "x": 0.5,
        "xanchor": "center",
        "font": {"size": 22}
    },
    xaxis=dict(
        title="Jahr",
        gridcolor="rgba(128, 128, 128, 0.1)",
        showgrid=True
    ),
    yaxis=dict(
        title="Temperatur (°C)",
        gridcolor="rgba(128, 128, 128, 0.1)",
        showgrid=True
    ),
    hovermode="x unified",
    plot_bgcolor="rgba(250, 250, 250, 1)",
    paper_bgcolor="white",
    font=dict(family="system-ui, -apple-system, sans-serif", size=12),
    height=600,
    margin=dict(l=60, r=40, t=80, b=60),
    legend=dict(
        x=0.02,
        y=0.98,
        bgcolor="rgba(255, 255, 255, 0.9)",
        bordercolor="rgba(0, 0, 0, 0.2)",
        borderwidth=1
    )
)

# Dark mode CSS und responsive
fig.write_html(
    "rebstein_temperaturen_chart.html",
    config={
        "responsive": True,
        "displayModeBar": True,
        "displaylogo": False,
        "modeBarButtonsToRemove": ["lasso2d", "select2d"]
    }
)

print("✓ Interaktives Diagramm erstellt: rebstein_temperaturen_chart.html")
print(f"✓ Zeitraum: {df['Datum'].min().strftime('%b %Y')} bis {df['Datum'].max().strftime('%b %Y')}")
print(f"✓ Durchschnittstemperatur insgesamt: {df['Durchschnittstemperatur (°C)'].mean():.2f}°C")
print(f"✓ Höchste Temperatur: {df['Höchsttemperatur (°C)'].max():.1f}°C")
print(f"✓ Niedrigste Temperatur: {df['Tiefsttemperatur (°C)'].min():.1f}°C")
