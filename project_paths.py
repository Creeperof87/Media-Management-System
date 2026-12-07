import sys
import shutil
from pathlib import Path

def get_data_folder():
    # when ran in a text editor
    if not getattr(sys, "frozen", False):
        return Path(__file__).resolve().parent / "data"

    # when ran as a standalone program
    data_folder = Path.home() / "MediaVault" / "data"
    data_folder.mkdir(parents=True, exist_ok=True)

    # Original data included by PyInstaller
    bundled_data = Path(sys._MEIPASS) / "data"

    files = [
        "movies.json",
        "watchlist.json",
        "viewedlist.json",
        "all_games.csv",
        "backlog.json",
        "completed_games.json"
    ]

    for filename in files:
        source = bundled_data / filename
        destination = data_folder / filename

        if source.exists() and not destination.exists():
            shutil.copy2(source, destination)

    return data_folder


DATA_FOLDER = get_data_folder()