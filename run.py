#!/usr/bin/env python3
from pathlib import Path
import sys

# Keep the checkout runnable with `python run.py` before an editable install.
SOURCE_DIR = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SOURCE_DIR))

from lead_enrichment.cli import main

if __name__ == "__main__":
    main()
