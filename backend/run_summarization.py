#!/usr/bin/env python3
"""
Wrapper script to run summarization from backend directory.
"""

import sys
from pathlib import Path

# Add current directory (backend) to path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

# Import and run main
from main import main

if __name__ == "__main__":
    main()
