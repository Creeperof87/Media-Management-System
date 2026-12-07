import json
from pathlib import Path
from project_paths import DATA_FOLDER

MOVIE_FILE = DATA_FOLDER / "movies.json"

def load_movies(path=MOVIE_FILE):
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
    
def create_dictionary(movies):
    movie_database = {}
    for movie in movies:
        movie_database[movie["title"].lower().strip()] = movie
    return movie_database

def exact_search(movie_database, title):
    title = title.lower().strip()
    result = movie_database.get(title)
    return result

def partial_search(movie_database, title):
    title = title.lower().strip()
    results = []
    for key in movie_database:
        if title in key:
            results.append(movie_database[key])
    return results

def find_movies(movie_database, title):
    #result = exact_search(movie_database, title)
    return partial_search(movie_database, title)
    """if result is not None:
        return [result]
    else:
        return partial_search(movie_database, title)"""

def add_movie(movie_database, movie):
    title = movie["title"].lower().strip()
    
    if title in movie_database:
        return False
    else:
        movie_database[title] = movie
        return True
    
def save_movies(movie_database, path):
    movies = list (movie_database.values())
    
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(movies, file, indent = 4)
        return True
    except OSError:
        print("Error: Unable to save movie database")
        return False
        
