#!/bin/sh
set -e

echo "Waiting for environment..."

echo "Starting ETL sequence"
python app/etl/extract_data.py
python app/etl/transform_data.py
python app/etl/load_data.py

echo "ETL sequence finished"

# Keep container running if additional commands are provided
exec "$@"
