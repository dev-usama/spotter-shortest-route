## Prerequisites

Ensure you have the following installed on your local machine:

  **Python 3.10+**
  **pip3**

## Installation & Setup

Follow these steps to set up and run the project locally on a clean machine.


  ### 1. Set Up a Virtual Environment

  Create a localized virtual environment to isolate the project dependencies:

    python3 -m venv spotter_venv

    source spotter_venv/bin/activate

  ### 2. Install Dependencies

    pip3 install -r requirement.txt

  ### 3. Run Database Migrations

  Create the local SQLite database file and initialize the relational database schemas:

    python manage.py makemigrations
    python manage.py migrate

  ### 4. Ingest Fuel Price Data

  Populate your database with the retail fuel station dataset by executing the custom Django management command:

    python manage.py fuel

  This script reads the raw source data from the data directory, parses the geospatial positions and current pricing, and writes the records directly into `db.sqlite3`.

  ## 5. Running the Application

  Start the local Django development server:

    python manage.py runserver

### Endpoint

  **Method:** `GET`
  **URL:** `http://127.0.0.1:8000/api/route/`

### Query Parameters

The endpoint requires two string parameters representing valid locations within the USA:

  `start`: The origin location (e.g., `New York, NY`)
  `finish`: The destination location (e.g., `Los Angeles, CA`)