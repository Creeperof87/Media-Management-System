import csv
from pathlib import Path
from project_paths import DATA_FOLDER

# Finds the path to the CSV file containing game data
GAME_FILE = DATA_FOLDER / "all_games.csv"

# Function to load games from CSV file
def load_games(path=GAME_FILE):
    """
    Reads CSV file, then returns list of dictionaries
    Each dictionary reps one game and its columns (name, platform, etc)
    If file is missing, prints error / returns None
    """
    try:
        # Open file with UTF-8 encoding.
        with open(path, "r", encoding="utf-8-sig") as file:
            # Use DictReader to turn each row into dictionary
            # Keys are column headers (name, platform, etc.)
            games = list(csv.DictReader(file))
            return games
    except FileNotFoundError:
        # If file doesn't exist, print error / return None
        print("Error: Game database file not found")
        return None

# Function to create lookup dictionary for faster searching
def create_dictionary(games):
    game_database = {}

    for game in games:
        # Create key by combining lowercase name / platform
        key = (
            game["name"].lower().strip(),
            game["platform"].lower().strip()
        )
        # Store whole game dictionary as value
        game_database[key] = game
    return game_database

# Function for exact search
def exact_search(game_database, name, platform):
    """
    Looks for game using exact name / platform
    Returns game dictionary if found, None if not found
    """
    # Create same tuple key used in create_dictionary()
    key = (name.lower().strip(), platform.lower().strip())
    return game_database.get(key)

# Function for partial search
def partial_search(game_database, name):
    """
    Searches for games by name (case-insensitive partial match)
    Returns list of matching game dictionaries
    """
    # Clean up name for comparison
    name = name.lower().strip()
    results = []
    # Loop through all keys in game_database, check if name is in key[0]
    for key in game_database:
        # key[0] is game's name part of tuple key
        # Check if search term is substring of full name
        if name in key[0]:
            results.append(game_database[key])
    return results

# FINISH PLEASE !!!!!! Please check if this code is completed
# wasn't 100% sure if this was completed, but if not, can 
# delete this section and just use the partial_search function directly in the GUI code
# if it was delete this line and comments above, and edit comments below

# Main search function

def find_games(game_database, name):
    """
    Main function called by GUI to find games
    """
    return partial_search(game_database, name)
