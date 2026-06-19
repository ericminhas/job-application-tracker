"""Rebuild the dashboard from Resume Data.txt and open it in your browser."""

import webbrowser
from pathlib import Path

from build_html import build

if __name__ == "__main__":
    path = build()
    url = path.as_uri()
    print(f"Opening {path.name} ({path})")
    webbrowser.open(url)
