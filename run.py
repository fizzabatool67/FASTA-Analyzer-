"""run.py - one-command launcher for the FASTA Sequence Analyzer.

Usage (from inside the fasta_analyzer folder):
    python run.py

It does two things:
  1. installs the libraries in requirements.txt (skipped quickly if already installed)
  2. starts the Streamlit app, which opens in your browser
Press Ctrl+C in the terminal to stop the app.
"""

import subprocess
import sys
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent
REQUIREMENTS_FILE = PROJECT_FOLDER / "requirements.txt"
APP_FILE = PROJECT_FOLDER / "app.py"


def install_requirements():
    """Install streamlit, matplotlib and pandas with the same Python that runs this file."""
    print("Checking and installing required libraries...")
    command = [sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)]
    subprocess.run(command, check=True)


def start_app():
    """Start Streamlit. It prints a local URL and opens the browser."""
    print("Starting the FASTA Sequence Analyzer... (press Ctrl+C to stop)")
    command = [sys.executable, "-m", "streamlit", "run", str(APP_FILE)]
    subprocess.run(command, check=True, cwd=PROJECT_FOLDER)   # so .streamlit/config.toml is found


def main():
    """Install, then run. Friendly messages instead of crashes."""
    try:
        install_requirements()
        start_app()
    except subprocess.CalledProcessError:
        print("Something went wrong. Check your internet connection and Python 3.10+, then try again.")
    except KeyboardInterrupt:
        print("\nApp stopped. Bye!")


if __name__ == "__main__":
    main()
