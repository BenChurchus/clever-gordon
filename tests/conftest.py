"""Pytest configuration."""

import sys
from pathlib import Path

# Add project root to path so we can import extract modules
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
