import json
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

# Import our custom folder paths / classes
from project_paths import DATA_FOLDER
from .game_linked_list import LinkedList
from .game_database import load_games, create_dictionary, find_games, exact_search

# Define file paths for saving data
# These point to JSON files inside data folder
BACKLOG_FILE = DATA_FOLDER / "backlog.json"
COMPLETED_FILE = DATA_FOLDER / "completed_games.json"

# Load collection from JSON file
def load_collection(path):
    """
    Reads JSON file, returns LinkedList filled with games
    If file doesn't exist, returns empty LinkedList
    """
    collection = LinkedList()
    try:
        with open(path, "r", encoding="utf-8") as file:
            games = json.load(file)
        # Add each game from JSON list into LinkedList
        for game in games:
            collection.add_game(game)
        return collection

    except FileNotFoundError:
        # If file is missing (such as first time running), return empty list
        return collection
    except json.JSONDecodeError:
        print("Error: Invalid JSON")
        return None

# Save collection to JSON file
def save_collection(collection, path):
    """
    Saves LinkedList to JSON file
    Uses temp file first to prevent data corruption if program crashes
    """
    games = collection.get_games()
    temp_path = path.with_suffix(".tmp")
    try:
        # Write to temp file first
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(games, file, indent=4)
        # Replace original file with temp file
        temp_path.replace(path)
        return True
    except OSError:
        return False

# Helper function to safely round ratings
def round_rating(rating):
    """
    Validates / rounds rating to one decimal place
    Returns None if rating is invalid (not a number, out of bounds, etc.)
    """
    # Reject booleans because they are technically integers in Python
    if not isinstance(rating, (int, float)) or isinstance(rating, bool):
        return None
    # Check for infinity, NaN, or out-of-bounds ratings
    if not math.isfinite(rating) or rating < 0 or rating > 10:
        return None
    
    # Round number for accurate rounding
    rounded = Decimal(str(rating)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return float(rounded)


# Main manager class
class GameManager:
    """
    "Brain" of game section
    Connects GUI, linked lists, and JSON files together
    """
    def __init__(self):
        # Load game database into memory
        games = load_games()
        if games is None:
            raise Exception("Unable to load game database") 
        self.game_database = create_dictionary(games)
        
        # Load user's backlog / completed games from JSON files
        self.backlog = load_collection(BACKLOG_FILE)
        self.completedlist = load_collection(COMPLETED_FILE)

        if self.backlog is None or self.completedlist is None:
            raise Exception("Unable to load collections in JSON files")

    # Search function
    def search_games(self, name):
        results = find_games(self.game_database, name)
        return results

    # Add game to backlog
    def add_to_backlog(self, name, platform, position=None):
        """
        Adds game to backlog. If no position given, goes to end
        If position is given, inserts game there
        """
        # First, make sure game exists in database
        game = exact_search(self.game_database, name, platform)
        if game is None:
            return False
        # Prevent duplicates
        if self.backlog.contains_game(name, platform):
            return False
        # Make copy so user doesn't accidentally modify original database
        new_game = game.copy()

        # Add to linked list (either at end or at a specific position)
        if position is None:
            self.backlog.add_game(new_game)
        else:
            inserted = self.backlog.insert_game(new_game, position)
            if not inserted:
                return False

        # Save updated list to JSON file
        saved = save_collection(self.backlog, BACKLOG_FILE)
        # If saving failed, undo change in memory to keep consistent
        if not saved:
            self.backlog.remove_game(name, platform)
            return False

        return True

    # Move a game's priority within backlog
    def move_backlog_game(self, name, platform, new_position):
        # Keep backup of original order in case saving fails
        original_order = self.backlog.get_games()
        
        # Try to move game
        moved = self.backlog.move_game(name, platform, new_position)
        if not moved:
            return False

        # Save new order to JSON file
        saved = save_collection(self.backlog, BACKLOG_FILE)
        # If saving failed, restore original order
        if not saved:
            self.backlog = LinkedList()
            for game in original_order:
                self.backlog.add_game(game)
            return False
        return True

    # Remove game from backlog
    def remove_from_backlog(self, name, platform):
        original_order = self.backlog.get_games()
        removed = self.backlog.remove_game(name, platform)
        if not removed:
            return False

        saved = save_collection(self.backlog, BACKLOG_FILE)
        # If saving fails, restore original list
        if not saved:
            self.backlog = LinkedList()
            for game in original_order:
                self.backlog.add_game(game)
            return False

        return True

    # Get backlog, sorted by name or platform
    def get_backlog(self, sort_by="priority", ascending=True):
        """
        Returns list of backlog games
        'priority' means natural order of linked list
        'name' or 'platform' uses merge sort function
        """
        if sort_by == "priority":
            games = self.backlog.get_games()
            if not ascending:
                games.reverse()
            return games
        if sort_by in ("name", "platform"):
            return self.backlog.get_sorted_games(sort_by, ascending)
        return self.backlog.get_games()

    # Add a game to completed list
    def add_to_completed(self, name, platform, rating):
        game = exact_search(self.game_database, name, platform)
        if game is None:
            return False

        if self.completedlist.contains_game(name, platform):
            return False

        # Validate / round rating
        rating = round_rating(rating)
        if rating is None:
            return False

        new_game = game.copy()
        new_game["rating"] = rating

        self.completedlist.add_game(new_game)
        saved = save_collection(self.completedlist, COMPLETED_FILE)
        # Undo if saving fails
        if not saved:
            self.completedlist.remove_game(name, platform)
            return False

        return True

    # Remove a game from completed list
    def remove_from_completed(self, name, platform):
        original_order = self.completedlist.get_games()
        removed = self.completedlist.remove_game(name, platform)

        if not removed:
            return False

        saved = save_collection(self.completedlist, COMPLETED_FILE)
        if not saved:
            self.completedlist = LinkedList()
            for game in original_order:
                self.completedlist.add_game(game)
            return False

        return True

    # Change rating of a completed game
    def modify_completed_rating(self, name, platform, rating):
        rating = round_rating(rating)
        if rating is None:
            return False

        # Keep a backup in case saving fails
        original_games = [
            game.copy()
            for game in self.completedlist.get_games()
        ]

        # Modify game in linked list
        modified = self.completedlist.modify_game(
            name, platform, "rating", rating
        )

        if not modified:
            return False

        saved = save_collection(self.completedlist, COMPLETED_FILE)
        if not saved:
            self.completedlist = LinkedList()
            for game in original_games:
                self.completedlist.add_game(game)
            return False

        return True

    # Get completed list, optionally sorted
    def get_completed(self, sort_by="added", ascending=True):
        if sort_by == "added":
            games = self.completedlist.get_games()
            if not ascending:
                games.reverse()
            return games

        if sort_by in ("name", "platform", "rating"):
            return self.completedlist.get_sorted_games(sort_by, ascending)

        return self.completedlist.get_games()

    # Change review text of a completed game
    def modify_completed_review(self, name, platform, review):
        if not isinstance(review, str):
            return False

        original_games = [game.copy() for game in self.completedlist.get_games()]
        modified = self.completedlist.modify_game(name, platform, "review", review)

        if not modified:
            return False

        saved = save_collection(self.completedlist, COMPLETED_FILE)
        # If saving fails, restore original list
        if not saved:
            self.completedlist = LinkedList()
            for game in original_games:
                self.completedlist.add_game(game)
            return False
        return True
