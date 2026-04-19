# Urban Heat Monitoring System - Backend API

A FastAPI-based backend for detecting heat-prone infrastructure, monitoring thermal conditions, and suggesting mitigation strategies for Nigerian cities (Lagos and Abuja).

## Project Overview

This system uses satellite thermal data to identify infrastructure assets at risk of heat-related failure, including power transformers, asphalt roads, rail lines, and corrugated iron roofs in informal settlements.

The backend provides three core functions:

1. Detection - Identify which infrastructure assets are heat-prone
2. Monitoring - Track real-time thermal status and generate alerts
3. Mitigation - Suggest and execute cooling strategies

## Tech Stack

- FastAPI - Web framework
- Pydantic - Data validation
- Scikit-learn - ML predictions
- PostgreSQL + SQLAlchemy - Database
- Uvicorn - ASGI server
- Google Earth Engine - Satellite data source (Landsat, Sentinel, GOES-16)

## API Endpoints

Detection Endpoints:

GET /api/detect/heat-prone
- List all heat-prone infrastructure assets

GET /api/detect/heat-prone/{asset_id}
- Check if a specific asset is heat-prone

Monitoring Endpoints:

GET /api/monitor/status
- Get current thermal status of all assets

GET /api/monitor/status/{asset_id}
- Get current status of a single asset

GET /api/monitor/alerts
- Get recent alerts (supports limit parameter)

GET /api/monitor/alerts/{asset_id}
- Get alert history for a specific asset

Mitigation Endpoints:

GET /api/mitigate/suggest/{asset_id}
- Get mitigation recommendations for an asset

POST /api/mitigate/apply/{asset_id}
- Execute a mitigation action

## Installation

Prerequisites:
- Python 3.10 or 3.11 (Python 3.13 has compatibility issues)
- PostgreSQL (optional, mock data works without it)

Setup Steps:

1. Clone the repository
   git clone https://github.com/your-username/urban-heat-backend.git
   cd urban-heat-backend

2. Create virtual environment
   python3.10 -m venv heat
   source heat/bin/activate

3. Install dependencies
   pip install -r requirements.txt

4. Create environment variables file
   cp .env.example .env
   Edit .env with your actual credentials

## Environment Variables

Create a .env file in the root directory with these variables:

DATABASE_URL=postgresql://user:password@localhost:5432/urban_heat_db
GOES16_SATELLITE_ENDPOINT=https://goes16-api.example.com
SMS_GATEWAY_URL=https://sms-api.example.com
SMS_API_KEY=your_sms_api_key

## Running the Server

Start the development server:

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Once running, open your browser to:

http://localhost:8000/docs

This opens the automatic interactive API documentation.

## Project Structure

urban_heat_backend/
├── app/
│   ├── main.py           # Entry point
│   ├── config.py         # Settings and environment variables
│   ├── models/           # Data models
│   ├── routes/           # API endpoints (detect, monitor, mitigate)
│   ├── services/         # Business logic
│   ├── utils/            # Helper functions
│   └── database/         # Database connection
├── requirements.txt      # Dependencies
├── .env                  # Environment variables
└── README.md            # This file

## Data Sources

All thermal data comes from satellite sources:
- Landsat 8 and 9 - Land surface temperature
- Sentinel-3 - Thermal infrared data
- GOES-16 - Hourly thermal imagery for Africa

Google Earth Engine is used to access and process these datasets.

## Current Status

- API structure: Complete
- Endpoints: Working with mock data
- AI Model: Not yet implemented (waiting for training data)
- Database: Schema ready, not yet connected
- GEE Integration: Pending

## Next Steps

1. Integrate Google Earth Engine for real satellite data
2. Train LSTM model with historical temperature data
3. Connect PostgreSQL database for alert history
4. Integrate SMS gateway for real-time notifications

## Branch Strategy

- main - Production-ready code
- backend/fastapi-setup - FastAPI implementation
- feature/geospatial - Google Earth Engine integration
- feature/ml-model - LSTM model training

## Author

Tayo Adesalaam
