# Fuel Route Optimization API

A high-performance Django REST Framework microservice that calculates the most cost-effective fueling strategy for cross-country road trips within the United States. Given a start and finish location, the API generates the optimal driving route via the Open Source Routing Machine (OSRM) API, computes required refueling stops based on a strict 500-mile vehicle range constraint at 10 MPG, and selects the absolute cheapest fuel stations within each regional corridor using a locally indexed pricing dataset.

---

## Prerequisites

Ensure you have the following installed on your local machine:

* **Python 3.10+**
* **pip** (Python package installer)

---

## Installation & Setup

Follow these steps to set up and run the project locally on a clean machine.

### 1. Extract and Navigate to the Project Root

Extract the project archive and open your terminal inside the root directory:

```bash
cd fuel-route-optimization

```

### 2. Set Up a Virtual Environment

Create a localized virtual environment to isolate the project dependencies:

```bash
# Create the virtual environment
python -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows (Command Prompt):
venv\Scripts\activate
# On Windows (PowerShell):
.\venv\Scripts\activate.ps1

```

### 3. Install Dependencies

Install Django, Django REST Framework, and the necessary network utilities:

```bash
pip install django djangorestframework requests

```

*(Note: If a `requirements.txt` file is present in the root directory, you can alternatively run `pip install -r requirements.txt`)*

---

## Database Initialization & Data Ingestion

The application uses an isolated SQLite database indexed locally to guarantee low-latency search queries during live execution.

### 1. Run Database Migrations

Create the local SQLite database file and initialize the relational database schemas:

```bash
python manage.py makemigrations
python manage.py migrate

```

### 2. Ingest Fuel Price Data

Populate your database with the retail fuel station dataset by executing the custom Django management command:

```bash
python manage.py fuel

```

This script reads the raw source data from the data directory, parses the geospatial positions and current pricing, and writes the records directly into `db.sqlite3`.

---

## Running the Application

Start the local Django development server:

```bash
python manage.py runserver

```

The server will initialize locally at `http://127.0.0.1:8000/`.

---

## API Testing with Postman

### Endpoint

* **Method:** `GET`
* **URL:** `http://127.0.0.1:8000/api/route/`

### Query Parameters

The endpoint requires two string parameters representing valid locations within the USA:

* `start`: The origin location (e.g., `New York, NY`)
* `finish`: The destination location (e.g., `Los Angeles, CA`)

### Sample Postman Request URL

```text
http://127.0.0.1:8000/api/route/?start=New York, NY&finish=Los Angeles, CA

```

### Expected JSON Response Structure

The API returns a `200 OK` HTTP status alongside a compressed, optimized dataset:

```json
{
  "total_distance": 2794.25,
  "total_fuel_cost": 892.40,
  "optimal_fuel_stops": [
    {
      "truckstop_name": "TA Travel Center",
      "address": "123 Highway Ave",
      "city": "Harrisburg",
      "state": "PA",
      "price_per_gallon": 3.15,
      "estimated_cost_to_refuel": 157.50
    }
  ],
  "route_points": [
    [40.7128, -74.0060],
    [40.2732, -76.8867]
  ]
}

```

---

## Project Structure Overview

The architecture minimizes complexity by isolating operational code within a single application layout:

* **`route_map/`**: Global configuration directory containing project settings (`settings.py`) and primary endpoint routing configuration (`urls.py`).
* **`routing/`**: Core application module containing the operational infrastructure:
* `models.py`: Database schema mapping out fuel station attributes.
* `views.py`: Request handling, validation layers, and serialization execution.
* `optimizer.py`: Algorithmic engine handling metric conversions, Douglas-Peucker path simplification, coordinate normalization, and look-ahead optimization.
* `management/commands/fuel.py`: Dedicated backend parsing command for CSV data processing.