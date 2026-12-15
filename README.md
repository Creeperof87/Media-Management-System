# MediaVault

A local movie and video game collection manager built with Python and Tkinter.


## Disclaimer

MediaVault may trigger security warnings (from Windows SmartScreen or macOS Gatekeeper) because the app is unsigned.

- **Windows:** You can choose to run the app anyway.
- **macOS:** You may need to go into **System Settings → Privacy & Security** and allow the app to open.


## How to Download & Run

### Option 1: Download the Release
1. Go to the **Releases** tab on GitHub.
2. Download the `.zip` file.
3. Extract it and run the app file.

### Option 2: Run from an Editor (VS Code, etc.)
Make sure you have [Python](https://www.python.org/downloads/) installed, then run one of the commands below in your editor's terminal.

#### Run without building an executable
# Windows
    py main.py

# macOS
    python3 main.py

#### Build a standalone executable (requires PyInstaller)
First, install PyInstaller:
    pip install pyinstaller

Then run the build command for your OS:

**Windows:**
    py -m PyInstaller --onedir --windowed --name MediaVault --add-data "data:data" main.py

**macOS:**
    python3 -m PyInstaller --onedir --windowed --name MediaVault --add-data "data:data" main.py

This will create an executable in the `dist/` folder.


## Where Your Data Is Saved

Your collections (watchlist, backlog, ratings, reviews, etc.) are saved locally on your computer.

| OS            | Save Location |
| **Windows**   | `C:\Users\<username>\MediaVault\data\` |
| **macOS**     | `~/MediaVault/data/` |

> **Note:** When running from the editor, data is saved in the project's local `data/` folder instead.


## Project Structure

Media-Management-System/
    data/                  # Saved user collections & databases
        all_games.csv
        backlog.json
        completed_games.json
        movies.json
        viewedlist.json
        watchlist.json
    games/                 # Game logic
        game_database.py
        game_linked_list.py
        game_manager.py
    gui/                   # Tkinter interfaces
        game_gui.py
        movie_gui.py
    movies/                # Movie logic
        movie_database.py
        movie_linked_list.py
        movie_manager.py
    main.py                # App entry point & theme
    project_paths.py       # Handles data folder paths
    README.md


## Features

- **Movie Manager**
  - Search movies by full or partial title
  - Filter by genre
  - Add custom movies to the database
  - Watchlist with priority sorting
  - Viewed list with ratings and reviews

- **Game Manager**
  - Search games by title
  - Backlog with priority sorting
  - Completed games with ratings and reviews
  - Sort by name, platform, rating, and more

- **General**
  - Fully offline — no internet connection required
  - Dark-themed GUI
  - Data persists between sessions via JSON files


## Tech Stack

- **Language:** Python
- **GUI:** Tkinter
- **Data Storage:** JSON & CSV
- **Packaging:** PyInstaller
- **Version Control:** Git & GitHub
