# Imports
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from games.game_manager import GameManager

# GameGUI class (inherits from ttk.Frame)
class GameGUI(ttk.Frame):
    def __init__(self, parent, back_command):
        # Initialize parent Frame
        super().__init__(parent)
        self.manager = GameManager()

        # Create Tab system
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)

        # Create three empty frames (one for each tab)
        self.search_tab = ttk.Frame(self.tabs)
        self.backlog_tab = ttk.Frame(self.tabs)
        self.completed_tab = ttk.Frame(self.tabs)

        # Add frames to notebook with labels
        self.tabs.add(self.search_tab, text="Search Games")
        self.tabs.add(self.backlog_tab, text="Backlog")
        self.tabs.add(self.completed_tab, text="Completed Games")

        # Build contents of each tab
        self.build_search_tab()
        self.build_backlog_tab()
        self.build_completed_tab()

        # Load and display data
        self.refresh_backlog()
        self.refresh_completed()
        self.search_games()

        # Back button to return to main menu
        ttk.Button(self, text="Back to Main Menu", command=back_command).pack(pady=10)

    # Helper function to create a scrollable table
    def create_table(self, parent, columns):
        """
        Creates Treeview table with given column names
        Returns table object so rest of code can fill it
        """
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Create table
        table = ttk.Treeview(
            frame, columns=columns,
            show="headings", selectmode="browse"
        )

        # Format column headers and widths
        for column in columns:
            table.heading(
                column, text=column.replace("_", " ").title()
            )
            table.column(column, width=120, anchor="center")

        # Make "name" column wider and left-aligned
        if "name" in columns:
            table.column("name", width=250, anchor="w")

        # Add scrollbar
        scrollbar = ttk.Scrollbar(
            frame, orient="vertical", command=table.yview
        )
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return table

    # Helper function to fill a table with game data
    def fill_table(self, table, games):
        """
        Clears table and inserts each game as new row
        """
        # Clear all existing rows
        for item in table.get_children():
            table.delete(item)

        # Insert each game
        for game in games:
            values = []

            for column in table["columns"]:
                value = game.get(column, "")
                # Format floats (like ratings) to one decimal place
                if column == "rating" and isinstance(value, float):
                    value = f"{value:.1f}"

                values.append(value)

            table.insert("", "end", values=values)

    # Helper function to get selected game from a table
    def selected_game(self, table):
        """
        Returns record (name, platform) of currently selected row
        Shows warning if no row is selected
        """
        selection = table.selection()
        if not selection:
            messagebox.showwarning(
                "No Selection", "Please select a game first."
            )
            return None

        values = table.item(selection[0], "values")
        columns = list(table["columns"])
        name = values[columns.index("name")]
        platform = values[columns.index("platform")]

        return name, platform

    # SEARCH FUNCTION TAB
    def build_search_tab(self):
        # Create search bar frame
        frame = ttk.Frame(self.search_tab)
        frame.pack(fill="x", padx=10, pady=10)

        # Entry box for typing search query
        self.search_entry = ttk.Entry(frame)
        self.search_entry.pack(side="left", fill="x", expand=True)

        # Search button
        ttk.Button(
            frame, text="Search", command=self.search_games
        ).pack(side="left", padx=5)

        # Allow pressing Enter to search
        self.search_entry.bind(
            "<Return>", lambda event: self.search_games()
        )

        # table that shows search results
        self.search_table = self.create_table(
            self.search_tab,
            ("name", "platform", "release_date", "meta_score")
        )

        # Buttons to add selected game to other lists
        ttk.Button(
            self.search_tab,
            text="Add to Backlog",
            command=self.add_to_backlog
        ).pack(side="left", padx=10, pady=10)

        ttk.Button(
            self.search_tab,
            text="Add to Completed Games",
            command=self.add_to_completed
        ).pack(side="left", padx=10, pady=10)

    def search_games(self):
        """Runs search and updates search table"""
        name = self.search_entry.get().strip()

        if name:
            games = self.manager.search_games(name)
        else:
            # If search box is empty, show all games
            games = list(self.manager.game_database.values())

        self.fill_table(self.search_table, games)

    def add_to_backlog(self):
        """Adds selected game to backlog"""
        selected = self.selected_game(self.search_table)
        if selected is None:
            return
        name, platform = selected

        if self.manager.add_to_backlog(name, platform):
            self.refresh_backlog()
            messagebox.showinfo(
                "Success", f"'{name}' added to backlog."
            )
        else:
            messagebox.showwarning(
                "Failed",
                "Game already exists in backlog or could not be saved."
            )

    def add_to_completed(self):
        """Adds selected game to completed list with rating"""
        selected = self.selected_game(self.search_table)
        if selected is None:
            return
        name, platform = selected

        # Check for duplicates
        if self.manager.completedlist.contains_game(name, platform):
            messagebox.showwarning(
                "Failed", "Game already exists in completed list."
            )
            return

        # Ask for a rating (0.0 to 10.0)
        rating = simpledialog.askfloat(
            "Rating", "Enter a rating from 0.0 to 10.0",
            minvalue=0.0, maxvalue=10.0, parent=self
        )
        if rating is None:
            return
        
        if self.manager.add_to_completed(name, platform, rating):
            self.refresh_completed()
            messagebox.showinfo(
                "Success", f"'{name}' added to completed games."
            )
        else:
            messagebox.showwarning(
                "Failed", "Game could not be saved."
            )

    # BACKLOG FUNCTION TAB
    def build_backlog_tab(self):
        # Sorting controls
        frame = ttk.Frame(self.backlog_tab)
        frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame, text="Sort by:").pack(side="left")

        self.backlog_sort = ttk.Combobox(
            frame,
            values=["Priority", "Name", "Platform"],
            state="readonly", width=12
        )
        self.backlog_sort.set("Priority")
        self.backlog_sort.pack(side="left", padx=5)

        self.backlog_direction = ttk.Combobox(
            frame,
            values=["Ascending", "Descending"],
            state="readonly", width=12
        )
        self.backlog_direction.set("Ascending")
        self.backlog_direction.pack(side="left", padx=5)

        ttk.Button(
            frame, text="Sort", command=self.refresh_backlog
        ).pack(side="left", padx=5)

        # Backlog table
        self.backlog_table = self.create_table(
            self.backlog_tab,
            ("priority", "name", "platform", "release_date")
        )

        # Action buttons
        buttons = ttk.Frame(self.backlog_tab)
        buttons.pack(pady=10)

        ttk.Button(
            buttons, text="Change Priority",
            command=self.change_priority
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Remove Game",
            command=self.remove_backlog_game
        ).pack(side="left", padx=5)

    def refresh_backlog(self):
        """Updates backlog table with sorted data"""
        sort_by = self.backlog_sort.get().lower()
        ascending = self.backlog_direction.get() == "Ascending"
        games = self.manager.get_backlog(sort_by, ascending)

        # We need original order to show true priority number
        original_games = self.manager.get_backlog("priority")
        # Create dictionary mapping game (name, platform) to its priority number
        priorities = {
            (game["name"], game["platform"]): index
            for index, game in enumerate(original_games, start=1)
        }

        # Clear and refill table
        for item in self.backlog_table.get_children():
            self.backlog_table.delete(item)
        for game in games:
            self.backlog_table.insert(
                "", "end",
                values=(
                    priorities[(game["name"], game["platform"])],
                    game["name"],
                    game["platform"],
                    game["release_date"]
                )
            )

    def change_priority(self):
        """Prompts user to enter new priority for selected game"""
        selected = self.selected_game(self.backlog_table)
        if selected is None:
            return
        name, platform = selected

        position = simpledialog.askinteger(
            "Change Priority",
            f"Enter a new priority for {name}",
            minvalue=1,
            maxvalue=self.manager.backlog.get_size(),
            parent=self
        )
        if position is None:
            return
        
        if self.manager.move_backlog_game(name, platform, position):
            # After changing priority, reset sort to Priority/Ascending
            self.backlog_sort.set("Priority")
            self.backlog_direction.set("Ascending")
            self.refresh_backlog()
        else:
            messagebox.showerror(
                "Error", "Unable to change priority."
            )

    def remove_backlog_game(self):
        """Removes selected game from backlog"""
        selected = self.selected_game(self.backlog_table)
        if selected is None:
            return
        name, platform = selected

        confirmed = messagebox.askyesno(
            "Remove Game",
            f"Are you sure you want to remove {name}?"
        )
        if not confirmed:
            return
        
        if self.manager.remove_from_backlog(name, platform):
            self.refresh_backlog()
        else:
            messagebox.showerror(
                "Error", "Unable to remove game."
            )

    # COMPLETED FUNCTION TAB
    def build_completed_tab(self):
        # Sorting controls
        frame = ttk.Frame(self.completed_tab)
        frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame, text="Sort by:").pack(side="left")

        self.completed_sort = ttk.Combobox(
            frame,
            values=["Added", "Name", "Platform", "Rating"],
            state="readonly", width=12
        )
        self.completed_sort.set("Added")
        self.completed_sort.pack(side="left", padx=5)

        self.completed_direction = ttk.Combobox(
            frame,
            values=["Ascending", "Descending"],
            state="readonly", width=12
        )
        self.completed_direction.set("Ascending")
        self.completed_direction.pack(side="left", padx=5)

        ttk.Button(
            frame, text="Sort", command=self.refresh_completed
        ).pack(side="left", padx=5)

        # Completed table
        self.completed_table = self.create_table(
            self.completed_tab,
            ("name", "platform", "release_date", "rating", "review")
        )
        self.completed_table.column("review", width=250, anchor="w")

        # Action buttons
        buttons = ttk.Frame(self.completed_tab)
        buttons.pack(pady=10)

        ttk.Button(
            buttons, text="Change Rating",
            command=self.change_completed_rating
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Write/Edit Review",
            command=self.edit_completed_review
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Remove Game",
            command=self.remove_completed_game
        ).pack(side="left", padx=5)

    def refresh_completed(self):
        """Updates completed games table with sorted data"""
        sort_by = self.completed_sort.get().lower()
        ascending = self.completed_direction.get() == "Ascending"

        games = self.manager.get_completed(sort_by, ascending)
        self.fill_table(self.completed_table, games)

    def change_completed_rating(self):
        """Prompts user to enter new rating for selected completed game"""
        selected = self.selected_game(self.completed_table)
        if selected is None:
            return
        name, platform = selected

        rating = simpledialog.askfloat(
            "Change Rating",
            f"Enter a new rating for {name}",
            minvalue=0.0, maxvalue=10.0, parent=self
        )
        if rating is None:
            return

        if self.manager.modify_completed_rating(name, platform, rating):
            self.refresh_completed()
        else:
            messagebox.showwarning(
                "Error", "Unable to update game rating."
            )

    def edit_completed_review(self):
        """Opens pop-up window to write or edit review for selected game"""
        selected = self.selected_game(self.completed_table)
        if selected is None:
            return
        name, platform = selected

        # Find game dictionary to get existing review
        game = next(
            (game for game in self.manager.get_completed()
             if game["name"].lower().strip() == name.lower().strip()
             and game["platform"].lower().strip() == platform.lower().strip()),
            None
        )
        if game is None:
            return

        # Create new pop-up window
        window = tk.Toplevel(self)
        window.title(f"Review for {name}")
        window.geometry("530x320")
        window.configure(bg="#1E1E1E")  # Dark background

        ttk.Label(window, text=f"Your review for {name} ({platform})").pack(pady=10)

        # Text box for review
        review_box = tk.Text(window, wrap="word", height=10)
        review_box.pack(fill="both", expand=True, padx=15, pady=5)
        review_box.insert("1.0", game.get("review", ""))  # Pre-fill with existing review

        def save_review():
            """Inner function to save review and close window"""
            review = review_box.get("1.0", "end-1c").strip()
            
            if self.manager.modify_completed_review(name, platform, review):
                self.refresh_completed()
                messagebox.showinfo("Success", "Review saved successfully.", parent=window)
                window.destroy()
            else:
                messagebox.showerror("Error", "Unable to save review.", parent=window)
        ttk.Button(window, text="Save Review", command=save_review).pack(pady=10)

    def remove_completed_game(self):
        """Removes selected game from completed list"""
        selected = self.selected_game(self.completed_table)
        if selected is None:
            return
        name, platform = selected

        confirmed = messagebox.askyesno(
            "Remove Game",
            f"Are you sure you want to remove {name}?"
        )
        if not confirmed:
            return

        if self.manager.remove_from_completed(name, platform):
            self.refresh_completed()
        else:
            messagebox.showerror(
                "Error", "Unable to remove game."
            )
