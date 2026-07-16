# Race IQ

**Motorsport Intelligence & Performance Analytics**

Race IQ is an interactive motorsport analytics platform that transforms Formula 1 race data into accessible performance intelligence.

Built with Python, Streamlit, FastF1, Pandas, and Plotly, Race IQ provides dynamic analytics across seasons, circuits, drivers, and constructors — supported by a deterministic intelligence engine that automatically surfaces contextual performance insights.

The Formula 1 module is the first implementation of Race IQ, with the platform designed to support additional motorsport series in future versions.

---

## Features

### Season

Explore championship-level performance across a selected Formula 1 season.

- Driver championship standings
- Constructor championship standings
- Championship leaders
- Wins and podium analysis
- Driver points visualisation
- Constructor performance visualisation
- Dynamic season selection

### Circuit

Analyse individual Grand Prix race performance.

- Dynamic Grand Prix selection
- Race results and podium
- Biggest position mover
- Grid position vs finishing position
- Position gains and losses
- Constructor race performance
- Circuit silhouette visuals
- Graceful handling of future or incomplete races

### Driver

Explore detailed individual driver performance.

- Championship position and points
- Wins and podiums
- DNFs / non-finishes
- Average grid position
- Average finishing position
- Average positions gained or lost
- Championship points progression
- Qualifying-to-race conversion
- Recent form
- Race-by-race performance

Race IQ also includes a **Driver A vs Driver B** comparison dashboard for direct head-to-head analysis.

### Constructor

Analyse team performance across a Formula 1 season.

- Constructor championship position
- Championship points
- Wins and podiums
- Average grid and finishing performance
- Driver line-up
- Driver points contribution
- Driver points split
- Top points contributor
- Constructor points progression
- Qualifying-to-race conversion
- Recent team form
- Race-by-race team performance

### Race IQ Intelligence Engine

The Race IQ Intelligence Engine automatically generates contextual insights from calculated race data.

Insights include:

- Performance leaders
- Position gain and loss patterns
- Qualifying-to-race conversion
- Driver consistency
- Points-finishing consistency
- Recent momentum and form
- Constructor momentum
- Driver contribution imbalance
- Notable race performance

The intelligence engine is deterministic and uses Python and Pandas calculations rather than an LLM for factual analytics.

This ensures that generated insights remain grounded in the underlying Formula 1 race data.

---

## Architecture

Race IQ follows a simple analytics architecture:

Season → Circuit → Driver → Constructor → Race IQ Intelligence Engine

The project separates the user interface from the reusable analytics layer.

`app.py`

Handles the Streamlit interface, navigation, dashboard presentation, interactive selections, KPI cards, tables, and Plotly visualisations.

`f1_data.py`

Handles FastF1 data retrieval, caching, data processing, analytics calculations, and the Race IQ Intelligence Engine.

`generate_circuit_assets.py`

A development utility used to generate circuit silhouette assets from FastF1 telemetry data.

`assets/`

Contains generated circuit silhouette images used by the Circuit dashboard.

---

## Tech Stack

- Python
- Streamlit
- FastF1
- Pandas
- NumPy
- Plotly

Development tooling also uses Matplotlib for generating circuit silhouette assets.

---

## Data

Race IQ uses FastF1 as its Formula 1 data source.

The application retrieves available race schedules and race results and processes them through a reusable analytics layer.

Caching is used to reduce repeated data loading and improve dashboard responsiveness.

Race IQ calculations and insights are derived from the race data available through FastF1. Availability may vary for future, incomplete, or historical events.

---
## Try Race IQ
git clone https://github.com/CxnCy/race-iq.git
## author

CxnCy