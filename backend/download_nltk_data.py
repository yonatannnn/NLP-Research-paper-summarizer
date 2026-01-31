#!/usr/bin/env python3
"""Download required NLTK data into backend/nltk_data (avoids SSL/home-dir issues)."""
import os
import ssl
import nltk

# Use project-local NLTK data
backend_dir = os.path.dirname(os.path.abspath(__file__))
nltk_data_dir = os.path.join(backend_dir, "nltk_data")
os.makedirs(nltk_data_dir, exist_ok=True)
nltk.data.path.insert(0, nltk_data_dir)

# Avoid SSL errors on macOS
ssl._create_default_https_context = ssl._create_unverified_context

packages = ["wordnet", "averaged_perceptron_tagger", "punkt_tab", "punkt", "stopwords"]
for name in packages:
    try:
        nltk.download(name, quiet=True, download_dir=nltk_data_dir)
        print("OK:", name)
    except Exception as e:
        print("Skip", name, ":", e)
print("Done. NLTK data in:", nltk_data_dir)
