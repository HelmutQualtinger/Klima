"""
Summe des Niederschlags und Durchschnittstemperatur in Rebstein (Jaenner-Juli) je Jahr seit 1950
Datenquelle: Open-Meteo Historical Weather API (ERA5-Land Reanalyse)
Kein API-Key noetig. Laeuft lokal mit normalem Internetzugriff.

pip install requests pandas plotly dash
"""

import json
import requests
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html

LAT, LON = 47.47, 9.57  # Rebstein, Schweiz
START, END = "1950-01-01", "2026-07-31"

url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": LAT,
    "longitude": LON,
    "start_date": START,
    "end_date": END,
    "daily": "precipitation_sum,temperature_2m_mean",
    "timezone": "Europe/Zurich",
}

print("Lade Daten von Open-Meteo ...")
resp = requests.get(url, params=params, timeout=60)
resp.raise_for_status()
data = resp.json()["daily"]

df = pd.DataFrame({
    "date": pd.to_datetime(data["time"]),
    "precip": data["precipitation_sum"],
    "temp": data["temperature_2m_mean"],
})
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# Nur Jaenner bis Juli
df = df[df["month"] <= 7]

# Niederschlag: Summe je Jahr / Temperatur: Durchschnitt je Jahr
yearly_precip = df.groupby("year")["precip"].sum().reset_index()
yearly_temp = df.groupby("year")["temp"].mean().reset_index()


def linear_fit(x, y):
    slope, intercept = np.polyfit(x, y, 1)
    fit_values = slope * x + intercept
    residuals = y - fit_values
    r_squared = 1 - (residuals**2).sum() / ((y - y.mean())**2).sum()
    return slope, intercept, fit_values, r_squared


precip_slope, precip_intercept, precip_fit, precip_r2 = linear_fit(yearly_precip["year"], yearly_precip["precip"])
temp_slope, temp_intercept, temp_fit, temp_r2 = linear_fit(yearly_temp["year"], yearly_temp["temp"])

# Niederschlag-Diagramm
precip_fig = go.Figure()
precip_fig.add_trace(go.Bar(
    x=yearly_precip["year"],
    y=yearly_precip["precip"],
    marker=dict(color="#378ADD"),
    name="Niederschlag Jän-Jul",
    hovertemplate="<b>%{x}</b><br>%{y:.1f} mm<extra></extra>"
))
precip_fig.add_trace(go.Scatter(
    x=yearly_precip["year"],
    y=precip_fit,
    mode="lines",
    name=f"Linearer Fit ({precip_slope:+.2f} mm/Jahr)",
    line=dict(color="#e74c3c", width=2.5),
    hovertemplate="<b>%{x}</b><br>Fit: %{y:.1f} mm<extra></extra>"
))
precip_fig.update_layout(
    title={
        "text": f"Rebstein: Summe Niederschlag Jän-Jul je Jahr ({yearly_precip['year'].min()}-{yearly_precip['year'].max()})",
        "x": 0.5, "xanchor": "center", "font": {"size": 20}
    },
    xaxis=dict(title="Jahr", gridcolor="rgba(128, 128, 128, 0.1)", showgrid=True, dtick=5),
    yaxis=dict(title="Niederschlag (mm)", gridcolor="rgba(128, 128, 128, 0.1)", showgrid=True),
    hovermode="x unified",
    plot_bgcolor="rgba(250, 250, 250, 1)",
    paper_bgcolor="white",
    font=dict(family="system-ui, -apple-system, sans-serif", size=12),
    height=550,
    margin=dict(l=60, r=40, t=80, b=60),
    showlegend=True,
    legend=dict(x=0.02, y=0.98)
)

# Temperatur-Diagramm
temp_fig = go.Figure()
temp_fig.add_trace(go.Bar(
    x=yearly_temp["year"],
    y=yearly_temp["temp"],
    marker=dict(color="#f39c12"),
    name="Ø Temperatur Jän-Jul",
    hovertemplate="<b>%{x}</b><br>%{y:.1f} °C<extra></extra>"
))
temp_fig.add_trace(go.Scatter(
    x=yearly_temp["year"],
    y=temp_fit,
    mode="lines",
    name=f"Linearer Fit ({temp_slope:+.3f} °C/Jahr)",
    line=dict(color="#e74c3c", width=2.5),
    hovertemplate="<b>%{x}</b><br>Fit: %{y:.1f} °C<extra></extra>"
))
temp_fig.update_layout(
    title={
        "text": f"Rebstein: Ø Temperatur Jän-Jul je Jahr ({yearly_temp['year'].min()}-{yearly_temp['year'].max()})",
        "x": 0.5, "xanchor": "center", "font": {"size": 20}
    },
    xaxis=dict(title="Jahr", gridcolor="rgba(128, 128, 128, 0.1)", showgrid=True, dtick=5),
    yaxis=dict(title="Temperatur (°C)", gridcolor="rgba(128, 128, 128, 0.1)", showgrid=True),
    hovermode="x unified",
    plot_bgcolor="rgba(250, 250, 250, 1)",
    paper_bgcolor="white",
    font=dict(family="system-ui, -apple-system, sans-serif", size=12),
    height=550,
    margin=dict(l=60, r=40, t=80, b=60),
    showlegend=True,
    legend=dict(x=0.02, y=0.98)
)

print(f"✓ Zeitraum: {yearly_precip['year'].min()} bis {yearly_precip['year'].max()}")
print(f"✓ Durchschnittliche Jän-Jul-Niederschlagssumme: {yearly_precip['precip'].mean():.1f} mm")
print(f"✓ Linearer Fit Niederschlag: precip = {precip_slope:.3f} * jahr + {precip_intercept:.1f}")
print(f"✓ Steigung: {precip_slope:+.3f} mm/Jahr | R²: {precip_r2:.4f}")

print(f"\n✓ Durchschnittliche Jän-Jul-Temperatur: {yearly_temp['temp'].mean():.1f} °C")
print(f"✓ Linearer Fit Temperatur: temp = {temp_slope:.4f} * jahr + {temp_intercept:.1f}")
print(f"✓ Steigung: {temp_slope:+.4f} °C/Jahr | R²: {temp_r2:.4f}")

# Zusaetzlich als schlanke, eigenstaendige HTML-Datei speichern (Chart.js statt Plotly,
# damit die Datei per Doppelklick sofort laedt statt ueber file:// eine grosse JS-Bibliothek zu ziehen)
with open("chart.min.js", encoding="utf-8") as f:
    CHARTJS_SRC = f.read()

BASE_URL = "https://helmutqualtinger.github.io/Klima"

CHARTJS_TEMPLATE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{base_url}/previews/{page}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{base_url}/{page}.html">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{base_url}/previews/{page}.png">
<script>{chartjs_src}</script>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 0; padding: 24px; background: #fff; }}
  h1 {{ font-size: 20px; text-align: center; }}
  #chart-container {{ max-width: 1100px; height: 550px; margin: 0 auto; }}
</style>
</head>
<body>
<h1>{title}</h1>
<div id="chart-container"><canvas id="chart"></canvas></div>
<script>
new Chart(document.getElementById("chart"), {{
  type: "bar",
  data: {{
    labels: {years},
    datasets: [
      {{
        type: "bar",
        label: {bar_label},
        data: {bar_data},
        backgroundColor: "{bar_color}"
      }},
      {{
        type: "line",
        label: {line_label},
        data: {line_data},
        borderColor: "#e74c3c",
        borderWidth: 2.5,
        pointRadius: 0,
        fill: false
      }}
    ]
  }},
  options: {{
    responsive: true,
    maintainAspectRatio: false,
    interaction: {{ mode: "index", intersect: false }},
    scales: {{
      x: {{ grid: {{ color: "rgba(128,128,128,0.1)" }} }},
      y: {{ title: {{ display: true, text: {y_label} }}, grid: {{ color: "rgba(128,128,128,0.1)" }} }}
    }}
  }}
}});
</script>
</body>
</html>
"""


def write_chartjs_html(path, title, description, years, bar_data, bar_label, bar_color, line_data, line_label, y_label):
    page = path.removesuffix(".html")
    html_out = CHARTJS_TEMPLATE.format(
        title=title,
        description=description,
        base_url=BASE_URL,
        page=page,
        chartjs_src=CHARTJS_SRC,
        years=json.dumps(years),
        bar_label=json.dumps(bar_label),
        bar_data=json.dumps([round(v, 1) for v in bar_data]),
        bar_color=bar_color,
        line_label=json.dumps(line_label),
        line_data=json.dumps([round(v, 1) for v in line_data]),
        y_label=json.dumps(y_label),
    )
    with open(path, "w", encoding="utf-8") as f:
        f.write(html_out)


write_chartjs_html(
    "rebstein_niederschlag_jahressumme.html",
    f"Rebstein: Summe Niederschlag Jän-Jul je Jahr ({yearly_precip['year'].min()}-{yearly_precip['year'].max()})",
    "Jährliche Niederschlagssumme Jänner–Juli in Rebstein, mit linearem Trend.",
    yearly_precip["year"].tolist(),
    yearly_precip["precip"].tolist(), "Niederschlag Jän-Jul (mm)", "#378ADD",
    precip_fit.tolist(), f"Linearer Fit ({precip_slope:+.2f} mm/Jahr)", "Niederschlag (mm)"
)
write_chartjs_html(
    "rebstein_temperatur_jahressumme.html",
    f"Rebstein: Ø Temperatur Jän-Jul je Jahr ({yearly_temp['year'].min()}-{yearly_temp['year'].max()})",
    "Jährliche Durchschnittstemperatur Jänner–Juli in Rebstein, mit linearem Trend.",
    yearly_temp["year"].tolist(),
    yearly_temp["temp"].tolist(), "Ø Temperatur Jän-Jul (°C)", "#f39c12",
    temp_fit.tolist(), f"Linearer Fit ({temp_slope:+.3f} °C/Jahr)", "Temperatur (°C)"
)
print("\n✓ HTML gespeichert: rebstein_niederschlag_jahressumme.html, rebstein_temperatur_jahressumme.html")

# Server starten und beide Diagramme direkt ausliefern
app = Dash(__name__)
app.layout = html.Div([
    dcc.Graph(figure=precip_fig),
    dcc.Graph(figure=temp_fig),
])

if __name__ == "__main__":
    print("\n✓ Server läuft: http://127.0.0.1:8050")
    app.run(debug=False, port=8050)
