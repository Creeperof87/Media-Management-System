# Imports
import json
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

# Import our custom folder paths / classes
from project_paths import DATA_FOLDER
from .movie_linked_list import LinkedList
from .movie_database import load_movies, create_dictionary, find_movies, exact_search, add_movie, save_movies, MOVIE_FILE

# Define file paths for saving data
# These point to JSON files inside data folder
WATCHLIST_FILE = DATA_FOLDER / "watchlist.json"
VIEWED_FILE = DATA_FOLDER / "viewedlist.json"

# Function to load collection from JSON file
def load_collection(path):
    """
    Reads JSON file and returns LinkedList filled with movies
    If file doesn't exist, it returns an empty LinkedList
    """
    collection = LinkedList()
    
    try:
        with open(path, "r", encoding="utf-8") as file:
            movies = json.load(file)
        # Add each movie from JSON list into our LinkedList
        for movie in movies:
            collection.add_movie(movie)
            
        return collection
    
    except FileNotFoundError:
        # If file is missing (e.g., first time running), return an empty list
        return collection
    except json.JSONDecodeError:
        print("Error: Invalid JSON")
        return None
    
# Function to save collection to JSON file
def save_collection(collection, path):
    """
    Saves LinkedList to JSON file
    It uses temp file first to prevent data corruption if program crashes
    """
    movies = collection.get_movies()
    temp_path = path.with_suffix(".tmp")
    
    try:
        # Write to temp file first
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(movies, file, indent=4)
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
    # Reject booleans (True/False) because they are technically integers in Python
    if not isinstance(rating, (int, float)) or isinstance(rating, bool):
        return None
    # Check for infinity, NaN, or out-of-bounds ratings
    if not math.isfinite(rating) or rating < 0 or rating > 10:
        return None
    
    # Round number using Decimal for accurate rounding
    rounded = Decimal(str(rating)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(rounded)

# Main manager class
class MovieManager:
    """
    This class is "brain" of movie section
    It connects GUI, linked lists, and JSON files together
    """
    def __init__(self):
        # Load movie database (movies.json) into memory
        movies = load_movies()
        self.movie_database = create_dictionary(movies)
        
        # Load user's watchlist / viewed list from JSON files
        self.watchlist = load_collection(WATCHLIST_FILE)
        self.viewedlist = load_collection(VIEWED_FILE)
        if self.watchlist is None or self.viewedlist is None:
            raise Exception("Unable to load collections in json files")
        
    # Search function (used by GUI)
    def search_movies(self, title):
        results = find_movies(self.movie_database, title)
        return results
    
    # Add custom movie to database
    def add_custom_movie(self, title, genre, year):
        """
        Adds user-created movie to main movie database
        Validates inputs, saves to JSON, rolls back on failure
        """
        title = title.strip()
        genre = genre.strip()
        
        # Validate inputs
        if not title or not genre:
            return False
        if not type(year) is int:
            return False
        
        movie = {"title": title, "genre": genre, "year": year}
        added = add_movie(self.movie_database, movie)
        if not added:
            return False
        
        saved = save_movies(self.movie_database, MOVIE_FILE)
        # Roll back if saving fails
        if not saved:
            del self.movie_database[title.lower()]
            return False
        return True
    
    # Delete movie from entire database / all lists
    def delete_movie(self, title):
        """
        Removes movie from database, watchlist, viewed list
        Uses backups to roll back if any of saves fail
        """
        key = title.lower().strip()
        if key not in self.movie_database:
            return False
        
        # Create backups before making any changes
        original_database = self.movie_database.copy()
        original_watchlist = self.watchlist.get_movies()
        original_viewedlist = self.viewedlist.get_movies()
        
        # Remove movie from database / both lists
        del self.movie_database[key]
        self.watchlist.remove_movie(title)
        self.viewedlist.remove_movie(title)
        
        # Save all three files
        saved_database = save_movies(self.movie_database, MOVIE_FILE)
        saved_watchlist = save_collection(self.watchlist, WATCHLIST_FILE)
        saved_viewedlist = save_collection(self.viewedlist, VIEWED_FILE)
        
        # If ANY save fails, roll back everything
        if not (saved_database and saved_watchlist and saved_viewedlist):
            self.movie_database = original_database
            self.watchlist = LinkedList()
            self.viewedlist = LinkedList()

            for movie in original_watchlist:
                self.watchlist.add_movie(movie)
            for movie in original_viewedlist:
                self.viewedlist.add_movie(movie)
            return False
        return True
    
    # Add movie to watchlist
    def add_to_watchlist(self, title, position=None):
        """
        Adds movie to watchlist
        If no position is given, it goes to end
        """
        # Make sure movie exists in database
        movie = exact_search(self.movie_database, title)
        if movie is None:
            return False
        
        # Prevent duplicates
        if self.watchlist.contains_movie(title):
            return False
        
        new_movie = movie.copy()

        if position is None:
            self.watchlist.add_movie(new_movie)
        else:
            inserted = self.watchlist.insert_movie(new_movie, position)
            if not inserted:
                return False
        
        saved = save_collection(self.watchlist, WATCHLIST_FILE)
        if not saved:
            self.watchlist.remove_movie(title)
            return False
        
        return True
    
    # Move movie's priority within watchlist
    def move_watchlist_movie(self, title, new_position):
        original_order = self.watchlist.get_movies()
        moved = self.watchlist.move_movie(title, new_position)
        if not moved:
            return False
        
        saved = save_collection(self.watchlist, WATCHLIST_FILE)
        if not saved:
            self.watchlist = LinkedList()
            for movie in original_order:
                self.watchlist.add_movie(movie)
            return False
        
        return True
    
    # Remove movie from watchlist
    def remove_from_watchlist(self, title):
        original_order = self.watchlist.get_movies()
        removed = self.watchlist.remove_movie(title)
        if not removed:
            return False
        
        saved = save_collection(self.watchlist, WATCHLIST_FILE)
        if not saved:
            self.watchlist = LinkedList()
            for movie in original_order:
                self.watchlist.add_movie(movie)
            return False
        
        return True
    
    # Get watchlist, optionally sorted
    def get_watchlist(self, sort_by="priority", ascending=True):
        if sort_by == "priority":
            movies = self.watchlist.get_movies()
            if not ascending:
                movies.reverse()
            return movies
        
        if sort_by in ("title", "genre", "year"):
            return self.watchlist.get_sorted_movies(sort_by, ascending)
        
        return self.watchlist.get_movies()
    
    # Add movie to viewed list
    def add_to_viewed(self, title, rating):
        movie = exact_search(self.movie_database, title)
        if movie is None:
            return False
        
        if self.viewedlist.contains_movie(title):
            return False
        
        rating = round_rating(rating)
        if rating is None:
            return False
        
        new_movie = movie.copy()
        new_movie["rating"] = rating
        
        self.viewedlist.add_movie(new_movie)
        saved = save_collection(self.viewedlist, VIEWED_FILE)
        if not saved:
            self.viewedlist.remove_movie(title)
            return False
        
        return True
    
    # Remove movie from viewed list
    def remove_from_viewed(self, title):
        original_order = self.viewedlist.get_movies()
        removed = self.viewedlist.remove_movie(title)
        if not removed:
            return False
        
        saved = save_collection(self.viewedlist, VIEWED_FILE)
        if not saved:
            self.viewedlist = LinkedList()
            for movie in original_order:
                self.viewedlist.add_movie(movie)
            return False
        
        return True
        
    # Change rating of viewed movie
    def modify_viewed_rating(self, title, rating):
        rating = round_rating(rating)
        if rating is None:
            return False
        
        original_movies = [movie.copy() for movie in self.viewedlist.get_movies()]
        modified = self.viewedlist.modify_movie(title, "rating", rating)
        if not modified:
            return False
        
        saved = save_collection(self.viewedlist, VIEWED_FILE)
        if not saved:
            self.viewedlist = LinkedList()
            for movie in original_movies:
                self.viewedlist.add_movie(movie)
            return False
        return True
        
    # Get viewed list, optionally sorted
    def get_viewed(self, sort_by="added", ascending=True):
        if sort_by == "added":
            movies = self.viewedlist.get_movies()
            if not ascending:
                movies.reverse()
            return movies
        
        if sort_by in ("title", "genre", "year", "rating"):
            return self.viewedlist.get_sorted_movies(sort_by, ascending)
        
        return self.viewedlist.get_movies()
    
    # Change review text of viewed movie
    def modify_viewed_review(self, title, review):
        if not isinstance(review, str):
            return False
        
        original_movies = [movie.copy() for movie in self.viewedlist.get_movies()]
        modified = self.viewedlist.modify_movie(title, "review", review)
        if not modified:
            return False
        
        saved = save_collection(self.viewedlist, VIEWED_FILE)
        if not saved:
            self.viewedlist = LinkedList()
            for movie in original_movies:
                self.viewedlist.add_movie(movie)
            return False
        return True
