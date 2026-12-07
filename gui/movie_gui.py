# I watched tutorials and cannibalized a lot of code online i hope this works well
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from movies.movie_manager import MovieManager, round_rating

class MovieGUI(ttk.Frame):
    def __init__(self, parent, back_command):
        super().__init__(parent)
        self.manager = MovieManager()
        
        # tabs
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.search_tab = ttk.Frame(self.tabs)
        self.watchlist_tab = ttk.Frame(self.tabs)
        self.viewed_tab = ttk.Frame(self.tabs)
        
        self.tabs.add(self.search_tab, text="Search Movies")
        self.tabs.add(self.watchlist_tab, text="Watchlist")
        self.tabs.add(self.viewed_tab, text="Viewed Movies")
        
        self.build_search_tab()
        self.build_watchlist_tab()
        self.build_viewed_tab()
        
        self.refresh_watchlist()
        self.refresh_viewed()
        self.search_movies()
        #self.display_search_page()
        
        #back button
        ttk.Button(self, text="Back to Main Menu", command=back_command).pack(pady=10)
        
        # table functions
    def create_table(self, parent, columns):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        table = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")

        for column in columns:
            table.heading(column, text=column.title())
            table.column(column, width=120, anchor="center")
            
        if "title" in columns:
            table.column("title", width=200, anchor="w")
            
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        return table
    
    def fill_table(self, table, movies, show_rank=False):
        for item in table.get_children():
            table.delete(item)
            
        for movie in movies:
            values = []
            
            for column in table["columns"]:
                value = movie.get(column, "")
                
                if column == "rating" and isinstance(value, float):
                    value = f"{value:.1f}" # grateful for the last project having this formatting
                    
                values.append(value)
                
            table.insert("", "end", values=values)
            
    def selected_title(self, table):
        selection = table.selection()
        
        if not selection:
            messagebox.showwarning("No Selection", "Please select a movie first.")
            return None
        
        values = table.item(selection[0], "values")
        
        return values[list(table["columns"]).index("title")]
    
    def build_search_tab(self):
        frame = ttk.Frame(self.search_tab)
        frame.pack(fill="x", padx=10, pady=10)
        
        self.search_entry = ttk.Entry(frame)
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda event: self.search_movies())
        
        ttk.Button(frame, text="Search", command=self.search_movies).pack(side="left", padx=5)
        self.search_table = self.create_table(self.search_tab, ("title", "genre", "year"))
        ttk.Button(self.search_tab, text="Add to Watchlist", command=self.add_to_watchlist).pack(side="left", padx=10, pady=10)
        ttk.Button(self.search_tab, text="Add to Viewed List", command=self.add_to_viewed).pack(side="left", padx=10, pady=10)
        ttk.Button(self.search_tab, text="Add Custom Movie", command=self.add_custom_movie).pack(side="left", padx=10, pady=10)
        ttk.Button(self.search_tab, text="Delete Movie", command=self.delete_movie).pack(side="left", padx=10, pady=10)
        
        genres = sorted({movie["genre"] for movie in self.manager.movie_database.values()}, key=str.casefold)
        self.genre_filter = ttk.Combobox(frame, values=["All Genres"] + genres, state="readonly", width=15)
        self.genre_filter.set("All Genres")
        self.genre_filter.pack(side="left", padx=5)
        self.genre_filter.bind("<<ComboboxSelected>>", lambda event: self.search_movies())
        
    def refresh_genres(self):
        genres = sorted({movie["genre"] for movie in self.manager.movie_database.values()}, key=str.casefold)
        current_genre = self.genre_filter.get()
        self.genre_filter["values"] = ["All Genres"] + genres
        
        if current_genre not in genres:
            self.genre_filter.set("All Genres")
        
    def search_movies(self):
        title = self.search_entry.get().strip()
        genre = self.genre_filter.get()
        
        if title:
            movies = self.manager.search_movies(title)
        else:
            movies = list(self.manager.movie_database.values())
            
        if genre != "All Genres":
            movies = [movie for movie in movies if movie["genre"].casefold() == genre.casefold()]
        
        #print("Database contains hi2:", "hi2" in self.manager.movie_database)
        #print("Search results:", movies)
        self.fill_table(self.search_table, movies)
        
        
    def add_to_watchlist(self):
        title = self.selected_title(self.search_table)
        
        if title is None:
            return
        
        if self.manager.add_to_watchlist(title):
            self.refresh_watchlist()
            messagebox.showinfo("Success", f"'{title}' added to watchlist.")
        else:
            messagebox.showwarning("Failed", "Movie already exists in watchlist or could not be saved.")
            
    def add_to_viewed(self):
            title = self.selected_title(self.search_table)
            
            if title is None:
                return
            
            # dupe check
            if self.manager.viewedlist.contains_movie(title):
                messagebox.showwarning("Failed", f"{title} already exists in viewed list.")
                return
            
            rating = simpledialog.askfloat("Rating", "Enter a rating from 0.0 to 10.0")
            
            if rating is None:
                return 
            
            if not 0 <= rating <= 10:
                messagebox.showwarning("Invalid Rating", "Ratings must be between 0.0 and 10.0")
                return
            
            if self.manager.add_to_viewed(title, rating):
                self.refresh_viewed()
                messagebox.showinfo("Success", f"'{title}' added to viewed list.")
            else:
                messagebox.showwarning("Failed", "Movie could not be saved.")
            
    def add_custom_movie(self):
        window = tk.Toplevel(self)
        window.title("Add Custom Movie")
        window.geometry("400x300")
        window.configure(bg="#1E1E1E")
        
        ttk.Label(window, text="Title:").pack(pady=5)
        title_entry = ttk.Entry(window, width=30)
        title_entry.pack()
        
        ttk.Label(window, text="Genre:").pack(pady=5)
        genre_entry = ttk.Entry(window, width=30)
        genre_entry.pack()
                
        ttk.Label(window, text="Release Year:").pack(pady=5)
        year_entry = ttk.Entry(window, width=30)
        year_entry.pack()
        
        def save_custom_movie():
            title = title_entry.get().strip()
            genre = genre_entry.get().strip()
            year_text = year_entry.get().strip()
            
            if not title or not genre:
                messagebox.showwarning("Invalid Input", "Title and Genre cannot be empty.", parent=window)
                return
            
            try:
                year = int(year_text)
            except ValueError:
                messagebox.showwarning("Invalid Input", "Year must be a valid integer.", parent=window)
                return
            
            if self.manager.movie_database.get(title.lower()):
                messagebox.showwarning("Duplicate Movie", "This movie already exists in the database.", parent=window)
                return
            if self.manager.add_custom_movie(title, genre, year):
                self.refresh_genres()
                self.genre_filter.set("All Genres")
                self.search_entry.delete(0, tk.END)
                self.search_movies()
                messagebox.showinfo("Success", f"{title} was added to the movie database.", parent=window)
                window.destroy()
            else:
                messagebox.showerror("Error", "Failed to add the movie. Please try again.", parent=window)
                
        ttk.Button(window, text="Save Movie", command=save_custom_movie).pack(pady=15)
        
     #           
    def delete_movie(self):
        title = self.selected_title(self.search_table)
        
        if title is None:
            return 
        
        confirmed = messagebox.askyesno("Delete Movie", f"Are you sure you want to delete {title} from the database?\nThis will also remove it from your Watchlist and Viewed List.")
        
        if not confirmed:
            return
        
        if self.manager.delete_movie(title):
            self.search_movies()
            self.refresh_watchlist()
            self.refresh_viewed()
            messagebox.showinfo("Success", f"{title} was deleted from the database.")
        else:
            messagebox.showerror("Error", "Failed to delete the movie.")
        self.refresh_genres()
        self.search_movies()
            
    def build_watchlist_tab(self):
        frame = ttk.Frame(self.watchlist_tab)
        frame.pack(fill="x", padx=10, pady=10)
        ttk.Label(frame, text="Sort by:").pack(side="left")
        
        self.watchlist_sort = ttk.Combobox(frame, values=["Priority", "Title", "Genre", "Year"], state="readonly", width=12)
        self.watchlist_sort.set("Priority")
        self.watchlist_sort.pack(side="left", padx=5)
        
        self.watchlist_direction = ttk.Combobox(frame, values=["Ascending", "Descending"], state="readonly", width=12)
        self.watchlist_direction.set("Ascending")
        self.watchlist_direction.pack(side="left", padx=5)
        
        ttk.Button(frame, text="Sort", command=self.refresh_watchlist).pack(side="left", padx=5)
        self.watchlist_table = self.create_table(self.watchlist_tab, ("priority", "title", "genre", "year"))
        
        buttons = ttk.Frame(self.watchlist_tab)
        buttons.pack(pady=10)
        
        ttk.Button(buttons, text="Change Priority", command=self.change_priority).pack(side="left", padx=5)
        ttk.Button(buttons, text="Remove Movie", command=self.remove_watchlist_movie).pack(side="left", padx=5)
        
    def refresh_watchlist(self):
        sort_by = self.watchlist_sort.get().lower()
        ascending = self.watchlist_direction.get() == "Ascending"
        movies = self.manager.get_watchlist(sort_by, ascending)

        # actual priority
        original_movies = self.manager.get_watchlist("priority")

        priorities = {
            movie["title"]: index
            for index, movie in enumerate(original_movies, start=1)
        }

        for item in self.watchlist_table.get_children():
            self.watchlist_table.delete(item)

        for movie in movies:
            self.watchlist_table.insert(
                "", "end",
                values=(
                    priorities[movie["title"]],
                    movie["title"],
                    movie["genre"],
                    movie["year"]
                )
            )
            
    def change_priority(self):
        title = self.selected_title(self.watchlist_table)
        
        if title is None:
            return
        
        position = simpledialog.askinteger("Change Priority", f"Enter a new priority for {title}", minvalue=1, maxvalue=self.manager.watchlist.get_size(), parent=self)
        
        if position is None:
            return
        
        if self.manager.move_watchlist_movie(title, position):
            self.watchlist_sort.set("Priority")
            self.watchlist_direction.set("Ascending")
            self.refresh_watchlist()
        else:
            messagebox.showerror("Error", "Unable to change priority")
        
    def remove_watchlist_movie(self):
        title = self.selected_title(self.watchlist_table)
        
        if title is None:
            return
        
        confirmed = messagebox.askyesno("Remove Movie", f"Are you sure you want to remove {title}?")
        
        if not confirmed:
            return
        
        if self.manager.remove_from_watchlist(title):
            self.refresh_watchlist()
        else:
            messagebox.showerror("Error", "Unable to remove movie.")
            
    def build_viewed_tab(self):
        frame = ttk.Frame(self.viewed_tab)
        frame.pack(fill="x", padx=10, pady=10)
        ttk.Label(frame, text="Sort by:").pack(side="left")
        
        self.viewed_sort = ttk.Combobox(frame, values=["Added", "Title", "Genre", "Year", "Rating"], state="readonly", width=12)
        self.viewed_sort.set("Added")
        self.viewed_sort.pack(side="left", padx=5)
        
        self.viewed_direction = ttk.Combobox(frame, values=["Ascending", "Descending"], state="readonly", width=12)
        self.viewed_direction.set("Ascending")
        self.viewed_direction.pack(side="left", padx=5)
        
        ttk.Button(frame, text="Sort", command=self.refresh_viewed).pack(side="left", padx=5)
        self.viewed_table = self.create_table(self.viewed_tab, ("title", "genre", "year", "rating", "review"))
        self.viewed_table.column("review", width=250, anchor="w")
        
        buttons = ttk.Frame(self.viewed_tab)
        buttons.pack(pady=10)
        
        ttk.Button(buttons, text="Change Rating", command=self.change_viewed_rating).pack(side="left", padx=5)
        ttk.Button(buttons, text="Write/Edit Review", command=self.edit_viewed_review).pack(side="left", padx=5)
        ttk.Button(buttons, text="Remove Movie", command=self.remove_viewed_movie).pack(side="left", padx=5)
        
    def refresh_viewed(self):
        sort_by = self.viewed_sort.get().lower()
        ascending = self.viewed_direction.get() == "Ascending"
        movies = self.manager.get_viewed(sort_by, ascending)
        self.fill_table(self.viewed_table, movies)
        
    def change_viewed_rating(self):
        title = self.selected_title(self.viewed_table)
        
        if title is None:
            return
        
        rating = simpledialog.askfloat("Change Rating", f"Enter a new rating for {title} between 0.0 and 10.0", parent=self)
        
        if rating is None:
            return
        
        if not 0 <= rating <= 10:
            messagebox.showwarning("Invalid Rating", "Ratings must be between 0.0 and 10.0")
            return
        
        if self.manager.modify_viewed_rating(title, rating):
            self.refresh_viewed()
        else:
            messagebox.showwarning("Error", "Unable to update movie rating.")
            
    def edit_viewed_review(self):
        title = self.selected_title(self.viewed_table)
        
        if title is None:
            return
        
        # finding movie and review
        movie = next((movie for movie in self.manager.get_viewed() if movie ["title"] == title), None)
        
        if movie is None:
            return
        
        # window
        window = tk.Toplevel(self)
        window.title(f"Review for {title}")
        window.geometry("400x300")
        window.configure(bg="#1E1E1E")
        
        ttk.Label(window, text=f"Your review for {title}").pack(pady=10)
        
        review_box = tk.Text(window, wrap="word", height=10)
        review_box.pack(fill="both", expand=True, padx=15, pady=5)
        review_box.insert("1.0", movie.get("review", ""))
        
        def save_review():
            review = review_box.get("1.0", "end-1c").strip()
            
            if self.manager.modify_viewed_review(title, review):
                self.refresh_viewed()
                messagebox.showinfo("Success", "Review saved successfully.", parent=window)
                window.destroy()
            else:
                messagebox.showerror("Error", "Unable to save review.", parent=window)
                
        ttk.Button(window, text="Save Review", command=save_review).pack(pady=10)
                
        
        
    def remove_viewed_movie(self):
        title = self.selected_title(self.viewed_table)
            
        if title is None:
            return
            
        confirmed = messagebox.askyesno("Remove Movie", f"Are you sure you want to remove {title}?")
            
        if not confirmed:
            return
            
        if self.manager.remove_from_viewed(title):
            self.refresh_viewed()
        else:
            messagebox.showerror("Error", "Unable to remove movie.")
            
