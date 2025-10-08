#!/usr/bin/env python3
"""
Enhanced Inventory Bot Launcher

This script launches the enhanced version of the Inventory Bot with modern UI.
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the enhanced app
from main_enhanced import main

if __name__ == "__main__":
    main()
