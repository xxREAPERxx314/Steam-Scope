
import tkinter as tk
from tkinter import ttk, messagebox
import psycopg

# PostgreSQL connection settings
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "Steamscope",
    "user": "course_user"
}

def search_games():
    search_text = search_entry.get().strip()

    # Clear previous search results
    for item in results.get_children():
        results.delete(item)

    try:
        # Ask for the database password when connecting
        from tkinter.simpledialog import askstring

        password = askstring(
            "Database Login",
            "Enter your PostgreSQL password:",
            show="*",
            parent=root
        )

        if password is None:
            return

        with psycopg.connect(
            **DB_CONFIG,
            password=password
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        g.name,
                        s.developer,
                        r.review_score,
                        r.positive,
                        r.negative
                    FROM games g
                    JOIN reviews r
                        ON g.app_id = r.app_id
                    JOIN steamspy s
                        ON g.app_id = s.app_id
                    WHERE g.name ILIKE %s
                    ORDER BY g.name;
                """, ("%" + search_text + "%",))

                rows = cur.fetchall()

        for row in rows:
            results.insert("", tk.END, values=row)

        status_label.config(
            text=f"{len(rows)} matching game(s) found."
        )

    except Exception as error:
        messagebox.showerror(
            "Database Error",
            str(error)
        )

# Create application window
root = tk.Tk()
root.title("SteamScope - Game Search")
root.geometry("950x500")

title_label = tk.Label(
    root,
    text="SteamScope Game Search",
    font=("Arial", 20, "bold")
)
title_label.pack(pady=20)

search_frame = tk.Frame(root)
search_frame.pack(pady=10)

tk.Label(
    search_frame,
    text="Game Name:"
).pack(side=tk.LEFT, padx=5)

search_entry = tk.Entry(search_frame, width=40)
search_entry.pack(side=tk.LEFT, padx=5)

search_button = tk.Button(
    search_frame,
    text="Search Games",
    command=search_games
)
search_button.pack(side=tk.LEFT, padx=5)

columns = (
    "Game",
    "Developer",
    "Review Score",
    "Positive",
    "Negative"
)

results = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=12
)

for column in columns:
    results.heading(column, text=column)
    results.column(column, width=170)

results.pack(pady=15, padx=20, fill=tk.BOTH, expand=True)

status_label = tk.Label(
    root,
    text="Enter a game name and click Search Games."
)
status_label.pack(pady=10)

root.mainloop()
