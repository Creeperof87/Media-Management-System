import csv
from pathlib import Path
from project_paths import DATA_FOLDER

#GAME_FILE = Path(__file__).resolve().parent.parent / "data" / "all_games.csv"
GAME_FILE = DATA_FOLDER / "all_games.csv"

def load_games(path=GAME_FILE):
    try:
        with open(path, "r", encoding="utf-8-sig") as file:
            games = list(csv.DictReader(file))
            return games
    except FileNotFoundError:
        print("Error: Game database file not found")
        return None

def create_dictionary(games):
    game_database = {}

    for game in games:
        key = (
            game["name"].lower().strip(),
            game["platform"].lower().strip()
        )
        game_database[key] = game

    return game_database

def exact_search(game_database, name, platform):
    key = (name.lower().strip(), platform.lower().strip())
    return game_database.get(key)

def partial_search(game_database, name):
    name = name.lower().strip()
    results = []

    for key in game_database:
        if name in key[0]:
            results.append(game_database[key])

    return results

def find_games(game_database, name):
    return partial_search(game_database, name)
