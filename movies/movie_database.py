# Imports
import json
from pathlib import Path

# Import folder path where our data files live
from project_paths import DATA_FOLDER

# Define file path for movie database
MOVIE_FILE = DATA_FOLDER / "movies.json"

# Function to load movies from JSON file
def load_movies(path=MOVIE_FILE):
    """
    Reads JSON file, returns list of movie dictionaries
    If file is missing or contains invalid JSON, returns None
    """
    try:
        with open(path, "r", encoding="utf-8") as file:
            movies = json.load(file)
            return movies
    except FileNotFoundError:
        print("Error: Movie database file not found")
        return None
    except json.JSONDecodeError:
        print("Error: Movie database contains invalid JSON.")
        return None
    
# Function to create lookup dictionary for fast searching
def create_dictionary(movies):
    """
    Takes list of movies, turns it into dictionary
    Key is lowercase movie title
    Allows for O(1) average time exact searches later
    """
    movie_database = {}
    for movie in movies:
        # Create key by lowering / stripping title
        movie_database[movie["title"].lower().strip()] = movie
    return movie_database

# Function for an exact search
def exact_search(movie_database, title):
    """
    Looks for movie using exact title
    Returns movie dictionary if found, or None if not found
    """
    title = title.lower().strip()
    result = movie_database.get(title)
    return result

# Function for partial search
def partial_search(movie_database, title):
    """
    Searches for movies where search 'title' is contained within full title
    Returns list of matching movie dictionaries
    """
    title = title.lower().strip()
    results = []
    for key in movie_database:
        # Check if search term is substring of full title key
        if title in key:
            results.append(movie_database[key])
    return results

# Main search function that combines both search types?
def find_movies(movie_database, title):
    """
    Main function called by GUI to find movies
    Currently, it only uses partial_search
    """
    # Note: commented-out code below shows original plan to try
    # an exact search first, then fall back to partial search.
    # result = exact_search(movie_database, title)
    return partial_search(movie_database, title)
    """if result is not None:
        return [result]
    else:
        return partial_search(movie_database, title)"""

# Function to add new movie to database
def add_movie(movie_database, movie):
    """
    Adds new movie to dictionary database
    Returns True if added, False if movie already exists
    """
    title = movie["title"].lower().strip()
    
    if title in movie_database:
        return False
    else:
        movie_database[title] = movie
        return True
    
# Function to save movie database to JSON file
def save_movies(movie_database, path):
    """
    Saves all movies in dictionary back to JSON file
    Returns True if successful, False if there was an error
    """
    # Convert dictionary values back into list
    movies = list(movie_database.values())
    
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(movies, file, indent=4)
        return True
    except OSError:
        print("Error: Unable to save movie database")
        return False
