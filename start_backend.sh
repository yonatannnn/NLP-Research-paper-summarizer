#!/bin/bash
# Start the FastAPI backend server

cd "$(dirname "$0")/backend"
source venv/bin/activate
exec venv/bin/python3 api.py
