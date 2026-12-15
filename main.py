# Imports
import tkinter as tk
from tkinter import ttk

# Import Movie / Game GUI classes
from gui.movie_gui import MovieGUI
from gui.game_gui import GameGUI

# Main application class
class MediaVault(tk.Tk):
    """
    Main window of application
    This class handles switching between main menu, Movie Manager, and Game Manager
    """
    def __init__(self):
        super().__init__()
        
        # Set up main window
        self.title("MediaVault")           # Window title
        self.geometry("1200x700")          # Default window size
        self.minsize(750, 450)             # Minimum allowed window size
        self.theme()                       # Apply dark theme
        self.show_main_menu()              # Display main menu
        
    # Helper function to clear all widgets from window
    def clear_window(self):
        """
        Destroys all widgets currently in window
        Used when switching between screens (e.g., menu to Movie Manager)
        """
        for widget in self.winfo_children():
            widget.destroy()
            
    # Build / display main menu
    def show_main_menu(self):
        """
        Creates main menu with MediaVault title / three buttons
        """
        self.clear_window()
        
        # Create a centered frame to hold menu items
        frame = ttk.Frame(self)
        frame.pack(expand=True)
        allfont = "Courier New"
        
        # Title / subtitle
        tk.Label(
            frame, text="MediaVault", 
            font=(allfont, 64, "bold"), 
            fg="#EDEDED", bg="#1E1E1E"
        ).pack(pady=20)
        
        tk.Label(
            frame, text="Movie and Game Collection Manager", 
            font=("Helvetica", 24, "bold"), 
            fg="#B5B5BF", bg="#1E1E1E"
        ).pack(pady=20)
        
        # Helper function to create styled menu buttons
        def menu_button(text, command, color):
            """
            Creates a large, colored button with a pressed/released effect
            """
            button = tk.Label(
                frame,
                text=text,
                font=(allfont, 18, "bold"),
                bg=color,
                fg="white",
                width=25,
                height=2,
                relief="raised",
                bd=3
            )
            button.pack(pady=10)
            
            # Visual feedback when button is pressed
            def press(event):
                button.config(relief="sunken")
                
            def release(event):
                button.config(relief="raised")
                command()
                
            button.bind("<ButtonPress-1>", press)
            button.bind("<ButtonRelease-1>", release)
            return button

        # Create three main menu buttons
        menu_button("Movie Manager", self.show_movies, "#6655AA")  # Purple
        menu_button("Game Manager", self.show_games, "#4182C3")     # Blue
        menu_button("Exit", self.destroy, "#993333")                # Red
        
    # Switch to Movie Manager screen
    def show_movies(self):
        """
        Clears window / displays MovieGUI
        back button in MovieGUI will return to main menu
        """
        self.clear_window()
        movie_gui = MovieGUI(self, self.show_main_menu)
        movie_gui.pack(fill="both", expand=True)
        
    # Switch to Game Manager screen
    def show_games(self):
        """
        Clears window / displays GameGUI
        back button in GameGUI will return to main menu
        """
        self.clear_window()
        game_gui = GameGUI(self, self.show_main_menu)
        game_gui.pack(fill="both", expand=True)
    
    # Apply dark theme to entire application
    def theme(self):
        """
        Configures ttk styles for a custom dark theme
        This affects all ttk widgets (buttons, labels, tabs, tables, etc.)
        across entire application
        """
        style = ttk.Style(self)
        style.theme_use("clam")  # "clam" is a theme that allows easy customization
        allfont = "Courier New"

        # Color palette
        background = "#1E1E1E"   # Dark gray background
        surface = "#292933"      # Slightly lighter surface color
        text = "#EAEAEA"         # Light text
        accent = "#6554A4"       # Purple accent color

        self.configure(bg=background)

        # Frame background
        style.configure(
            "TFrame",
            background=background
        )

        # Labels
        style.configure(
            "TLabel",
            background=background,
            foreground=text,
            font=(allfont, 12)
        )

        # Buttons
        style.configure(
            "TButton",
            background=surface,
            foreground=text,
            padding=(12, 8),
            font=(allfont, 11)
        )

        # Button hover/pressed effects
        style.map(
            "TButton",
            background=[
                ("pressed", background),
                ("active", "#39394A")
            ]
        )

        # Notebook (Tabs)
        style.configure(
            "TNotebook",
            background=background,
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background=surface,
            foreground=text,
            padding=(20, 10),
            font=(allfont, 11)
        )

        # Selected tab gets accent color
        style.map(
            "TNotebook.Tab",
            background=[("selected", accent)],
            foreground=[("selected", "#FFFFFF")],
        )

        # Tables (Treeview)
        # Rows
        style.configure(
            "Treeview",
            background=surface,
            fieldbackground=surface,  # Empty space in table
            foreground=text,
            rowheight=30,
            font=(allfont, 11)
        )

        # Column headings
        style.configure(
            "Treeview.Heading",
            background="#383848",
            foreground=text,
            font=(allfont, 11, "bold")
        )

        # Prevent headings from turning white when clicked
        style.map(
            "Treeview.Heading",
            background=[
                ("active", "#383848"),
                ("pressed", "#6554A4")
            ],
            foreground=[
                ("active", text),
                ("pressed", text)
            ]
        )
        
        # Highlight selected row with accent color
        style.map(
            "Treeview",
            background=[("selected", accent)],
            foreground=[("selected", "#FFFFFF")]
        )

        # Text entry fields
        style.configure(
            "TEntry",
            fieldbackground=surface,
            foreground=text,
            padding=5
        )

        # Dropdown menus (Combobox)
        style.configure(
            "TCombobox",
            fieldbackground=surface,
            background=surface,
            foreground=surface,   # This makes text invisible on closed box?
            arrowcolor=text
        )
        
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", surface)],
            background=[("readonly", surface)],
            foreground=[("readonly", text)],
            arrowcolor=[("readonly", text)]
        )

# Application entry point
if __name__ == "__main__":
    app = MediaVault()
    app.mainloop()
