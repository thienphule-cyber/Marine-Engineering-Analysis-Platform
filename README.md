# Marine Engineering Analysis Platform

A web-based engineering platform for the preliminary design and analysis of small marine vessels.

## Overview

This project is not a ship design — it is a **reusable engineering analysis platform** that supports preliminary marine vessel design through parametric input. Instead of relying on detailed CAD geometry, the platform accepts principal design parameters (dimensions, coefficients, displacement, vessel type) and performs preliminary engineering calculations, interactive visualization, and automated reporting.

The platform is designed to be vessel-agnostic: it can evaluate different types of small vessels (survey vessels, fishing boats, autonomous surface vessels, etc.) as long as their principal parameters are provided. Reference case studies are used to demonstrate and validate the platform, not to define it.

## Research Question

> How can engineering calculations and interactive visualization be integrated into a web platform to support preliminary marine vessel design?

## Project Structure

marine-engineering-platform/
├── backend/ # Python engineering analysis engine + API
│ └── app/
│ ├── core/ # Configuration, constants
│ ├── modules/ # Hydrostatics, stability, resistance/power, weight, mission
│ ├── api/ # Routes and schemas
│ ├── design_management/ # Multi-design creation, comparison, storage
│ ├── reports/ # Automated report generation
│ └── data/ # Case studies and presets
├── frontend/ # Plain HTML/CSS/JavaScript UI
│ ├── css/
│ └── js/
│ ├── components/ # UI rendering modules
│ ├── services/ # API communication
│ └── utils/ # Unit conversion, formatting, validation
└── docs/ # Methodology and validation documentation


## Core Modules

1. **Engineering Analysis Engine** — Hydrostatics, stability, resistance & power, weight estimation, mission performance calculations.
2. **Visualization** — Interactive dashboards, charts, and parameter comparison.
3. **Design Management** — Create, save, and compare multiple design alternatives.
4. **Report Generation** — Automated technical reports and design sheets.
5. **Case Studies** — Reference parametric vessels used to demonstrate and validate the platform.

## Getting Started

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example ../.env
python app/main.py
```

### Frontend

The frontend is plain HTML/CSS/JavaScript — no build step required. Serve it with any static server, for example:

```bash
cd frontend
python -m http.server 5500
```

Then open `http://127.0.0.1:5500` in your browser.

## Technology Stack

- **Backend:** Python
- **Frontend:** HTML, CSS, JavaScript (no framework)
- **Data format:** JSON for case studies and presets

## Status

Work in progress — developed as part of a preliminary design engineering project.