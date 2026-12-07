import tkinter as tk
from tkinter import ttk
from gui.movie_gui import MovieGUI
from gui.game_gui import GameGUI

class MediaVault(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("MediaVault")
        self.geometry("1200x700")
        self.minsize(750, 450)
        self.theme()
        self.show_main_menu()
        
    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()
            
    def show_main_menu(self):
        self.clear_window()
        
        frame = ttk.Frame(self)
        frame.pack(expand=True)
        allfont = "Courier New"
        
        tk.Label(frame, text="MediaVault", font=(allfont, 64, "bold"), fg="#EDEDED", bg="#1E1E1E").pack(pady=20)
        tk.Label(frame, text="Movie and Game Collection Manager", font=("Helvetica", 24, "bold"), fg="#B5B5BF", bg="#1E1E1E").pack(pady=20)
        def menu_button(text, command, color):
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
            
            def press(event):
                button.config(relief="sunken")
                
            def release(event):
                button.config(relief="raised")
                command()
                
            button.bind("<ButtonPress-1>", press)
            button.bind("<ButtonRelease-1>", release)
            return button

        menu_button("Movie Manager", self.show_movies, "#6655AA")
        menu_button("Game Manager", self.show_games, "#4182C3")
        menu_button("Exit", self.destroy, "#993333")
        
    def show_movies(self):
        self.clear_window()
        movie_gui = MovieGUI(self, self.show_main_menu)
        movie_gui.pack(fill="both", expand=True)
        
    def show_games(self):
        self.clear_window()
        game_gui = GameGUI(self, self.show_main_menu)
        game_gui.pack(fill="both", expand=True)
    
    # theme that can be customized for the entire application
    def theme(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        allfont = "Courier New"

        background = "#1E1E1E"
        surface = "#292933"
        text = "#EAEAEA"
        accent = "#6554A4"

        self.configure(bg=background)

        # color scheme for frame background across app
        style.configure(
            "TFrame",
            background=background
        )

        # labels
        style.configure(
            "TLabel",
            background=background,
            foreground=text,
            font=(allfont, 12)
        )

        # buttons
        style.configure(
            "TButton",
            background=surface,
            foreground=text,
            padding=(12, 8),
            font=(allfont, 11)
        )

        style.map(
            "TButton",
            background=[
                ("pressed", background),
                ("active", "#39394A")
            ]
        )

        # tabs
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

        style.map(
            "TNotebook.Tab",
            background=[("selected", accent)],
            foreground=[("selected", "#FFFFFF")],
        )

        # tables
        #rows
        style.configure(
            "Treeview",
            background=surface,
            fieldbackground=surface, #incase there is empty space in the search reulsts
            foreground=text,
            rowheight=30,
            font=(allfont, 11)
        )

        #headings such as title, genre, year
        style.configure(
            "Treeview.Heading",
            background="#383848",
            foreground=text,
            font=(allfont, 11, "bold")
        )
        # this literally only exists to stop the headings from turning white and illegible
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
        
        # makes the movie selected colored so you have visual feedback
        style.map(
            "Treeview",
            background=[("selected", accent)],
            foreground=[("selected", "#FFFFFF")]
        )

        # Text inputs
        style.configure(
            "TEntry",
            fieldbackground=surface,
            foreground=text,
            padding=5
        )

        # dropdowns
        style.configure(
            "TCombobox",
            fieldbackground=surface,
            background=surface,
            foreground=surface,
            arrowcolor=text
        )
        
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", surface)],
            background=[("readonly", surface)],
            foreground=[("readonly", text)],
            arrowcolor=[("readonly", text)]
        )
if __name__ == "__main__":
    app = MediaVault()
    app.mainloop()