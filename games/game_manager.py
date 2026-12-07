import json
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from project_paths import DATA_FOLDER
from .game_linked_list import LinkedList
from .game_database import load_games, create_dictionary, find_games, exact_search

#DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"
BACKLOG_FILE = DATA_FOLDER / "backlog.json"
COMPLETED_FILE = DATA_FOLDER / "completed_games.json"


def load_collection(path):
    collection = LinkedList()

    try:
        with open(path, "r", encoding="utf-8") as file:
            games = json.load(file)

        for game in games:
            collection.add_game(game)

        return collection

    except FileNotFoundError:
        return collection

    except json.JSONDecodeError:
        print("Error: Invalid JSON")
        return None


def save_collection(collection, path):
    games = collection.get_games()
    temp_path = path.with_suffix(".tmp")

    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(games, file, indent=4)

        temp_path.replace(path)
        return True

    except OSError:
        return False


def round_rating(rating):
    if not isinstance(rating, (int, float)) or isinstance(rating, bool):
        return None

    if not math.isfinite(rating) or rating < 0 or rating > 10:
        return None

    rounded = Decimal(str(rating)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )

    return float(rounded)


class GameManager:
    def __init__(self):
        games = load_games()

        if games is None:
            raise Exception("Unable to load game database")

        self.game_database = create_dictionary(games)

        self.backlog = load_collection(BACKLOG_FILE)
        self.completedlist = load_collection(COMPLETED_FILE)

        if self.backlog is None or self.completedlist is None:
            raise Exception("Unable to load collections in JSON files")

    def search_games(self, name):
        results = find_games(self.game_database, name)
        return results

    def add_to_backlog(self, name, platform, position=None):
        game = exact_search(self.game_database, name, platform)

        if game is None:
            return False

        if self.backlog.contains_game(name, platform):
            return False

        new_game = game.copy()

        if position is None:
            self.backlog.add_game(new_game)
        else:
            inserted = self.backlog.insert_game(new_game, position)

            if not inserted:
                return False

        saved = save_collection(self.backlog, BACKLOG_FILE)

        if not saved:
            self.backlog.remove_game(name, platform)
            return False

        return True

    def move_backlog_game(self, name, platform, new_position):
        original_order = self.backlog.get_games()

        moved = self.backlog.move_game(
            name, platform, new_position
        )

        if not moved:
            return False

        saved = save_collection(self.backlog, BACKLOG_FILE)

        if not saved:
            self.backlog = LinkedList()

            for game in original_order:
                self.backlog.add_game(game)

            return False

        return True

    def remove_from_backlog(self, name, platform):
        original_order = self.backlog.get_games()

        removed = self.backlog.remove_game(name, platform)

        if not removed:
            return False

        saved = save_collection(self.backlog, BACKLOG_FILE)

        if not saved:
            self.backlog = LinkedList()

            for game in original_order:
                self.backlog.add_game(game)

            return False

        return True

    def get_backlog(self, sort_by="priority", ascending=True):
        if sort_by == "priority":
            games = self.backlog.get_games()

            if not ascending:
                games.reverse()

            return games

        if sort_by in ("name", "platform"):
            return self.backlog.get_sorted_games(
                sort_by, ascending
            )

        return self.backlog.get_games()

    def add_to_completed(self, name, platform, rating):
        game = exact_search(self.game_database, name, platform)

        if game is None:
            return False

        if self.completedlist.contains_game(name, platform):
            return False

        rating = round_rating(rating)

        if rating is None:
            return False

        new_game = game.copy()
        new_game["rating"] = rating

        self.completedlist.add_game(new_game)

        saved = save_collection(
            self.completedlist, COMPLETED_FILE
        )

        if not saved:
            self.completedlist.remove_game(name, platform)
            return False

        return True

    def remove_from_completed(self, name, platform):
        original_order = self.completedlist.get_games()

        removed = self.completedlist.remove_game(name, platform)

        if not removed:
            return False

        saved = save_collection(
            self.completedlist, COMPLETED_FILE
        )

        if not saved:
            self.completedlist = LinkedList()

            for game in original_order:
                self.completedlist.add_game(game)

            return False

        return True

    def modify_completed_rating(self, name, platform, rating):
        rating = round_rating(rating)

        if rating is None:
            return False

        original_games = [
            game.copy()
            for game in self.completedlist.get_games()
        ]

        modified = self.completedlist.modify_game(
            name, platform, "rating", rating
        )

        if not modified:
            return False

        saved = save_collection(
            self.completedlist, COMPLETED_FILE
        )

        if not saved:
            self.completedlist = LinkedList()

            for game in original_games:
                self.completedlist.add_game(game)

            return False

        return True

    def get_completed(self, sort_by="added", ascending=True):
        if sort_by == "added":
            games = self.completedlist.get_games()

            if not ascending:
                games.reverse()

            return games

        if sort_by in ("name", "platform", "rating"):
            return self.completedlist.get_sorted_games(
                sort_by, ascending
            )

        return self.completedlist.get_games()
    
    def modify_completed_review(self, name, platform, review):
            if not isinstance(review, str):
                return False
            
            original_games = [game.copy() for game in self.completedlist.get_games()]
            modified = self.completedlist.modify_game(name, platform, "review", review)
            
            if not modified:
                return False
            
            saved = save_collection(self.completedlist, COMPLETED_FILE)
            
            if not saved:
                self.completedlist = LinkedList()
                
                for game in original_games:
                    self.completedlist.add_game(game)
                    
                return False
            return True
