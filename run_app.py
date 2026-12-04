import sys
import easyocr
import ollama
import streamlit

from pathlib import Path
from streamlit.web.cli import main

if __name__ == "__main__":

    app_path = Path(__file__).resolve().parent / "app.py"

    sys.argv = [
        "streamlit",
        "run",
        str(app_path),
    ]

    main()
    