# Imports
import sys
import shutil
from pathlib import Path

# Function to determine where data folder is located
def get_data_folder():
    """
    Determines correct path to 'data' folder
    It behaves differently depending on whether app is:
        1. Run from a text editor (like VS Code) - uses local 'data' folder
        2. Compiled into a standalone executable (via PyInstaller) - copies data
           to user's home directory so it can be saved permanently
    """
    # Case 1: Running from text editor
    # 'sys.frozen' is only True when app is compiled into an executable
    # If it's not frozen, we are running in an editor, so just use local folder
    if not getattr(sys, "frozen", False):
        return Path(__file__).resolve().parent / "data"

    # Case 2: Running as a standalone executable
    # Create a folder in user's home directory: ~/MediaVault/data
    data_folder = Path.home() / "MediaVault" / "data"
    data_folder.mkdir(parents=True, exist_ok=True)

    # Original data files bundled inside executable by PyInstaller
    bundled_data = Path(sys._MEIPASS) / "data"

    # List of all data files app needs
    files = [
        "movies.json",
        "watchlist.json",
        "viewedlist.json",
        "all_games.csv",
        "backlog.json",
        "completed_games.json"
    ]

    # Copy each bundled file to user's data folder (only if it doesn't exist yet)
    for filename in files:
        source = bundled_data / filename
        destination = data_folder / filename
        # This prevents overwriting user's saved data on future launches
        if source.exists() and not destination.exists():
            shutil.copy2(source, destination)
    return data_folder

# Global variable used by all other modules
# When any file imports 'DATA_FOLDER', this function runs and provides path
DATA_FOLDER = get_data_folder()
