"""Project launcher. Run from the project root with: python main.py"""

from __future__ import annotations

import sys
from pathlib import Path

# Add the src directory so the project can run without first being installed.
SOURCE_DIR = Path(__file__).resolve().parent / "src"
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from graph_search_lab.ui.app import main  # noqa: E402


if __name__ == "__main__":
    main()
