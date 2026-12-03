import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "WSP"))
from web_app import run_server

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    no_browser = ("--no-browser" in sys.argv) or (os.environ.get("WSP_NO_BROWSER") == "1")
    run_server(port, open_browser=not no_browser)
