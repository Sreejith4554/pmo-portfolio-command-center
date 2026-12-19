"""Command-line entry point for portfolio imports and exports."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))

from pmo.workspace import main

if __name__ == '__main__':
    main(ROOT)
