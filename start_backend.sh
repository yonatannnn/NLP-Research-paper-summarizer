#!/bin/bash
# Start the FastAPI backend server

cd "$(dirname "$0")/backend"
[ -d nltk_data ] && export NLTK_DATA="$(pwd)/nltk_data"
source venv/bin/activate
exec venv/bin/python3 api.py
