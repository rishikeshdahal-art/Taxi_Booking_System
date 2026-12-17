
import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db


# =====================================
# 1. DATABASE CONNECTION HELPER
# =====================================

def get_database_connection():
    connection = connect_db()

    if connection is None:
        messagebox.showerror(
            "Database Error",
            "Unable to connect to the database!"
        )

    return connection


# =====================================
# 2. PASSWORD HASHING FUNCTION
# =====================================

def hash_password(password, salt=None):

    import hashlib
    import secrets

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    return password_hash, salt


# =====================================
# 3. DISPLAY DATABASE RECORDS
# =====================================

def show_table(title, headings, rows):

    window = tk.Toplevel()
    window.title(title)
    window.geometry("900x500")
    window.configure(bg="white")

    heading_label = tk.Label(
        window,
        text=title,
        font=("Arial", 18, "bold"),
        bg="white",
        fg="#1E3A5F"
    )
    heading_label.pack(pady=15)

    table_frame = tk.Frame(window, bg="white")
    table_frame.pack(fill="both", expand=True, padx=15, pady=10)

    tree = ttk.Treeview(
        table_frame,
        columns=headings,
        show="headings"
    )

    for heading in headings:
        tree.heading(heading, text=heading)
        tree.column(heading, width=130, anchor="center")

    for row in rows:
        tree.insert("", "end", values=row)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    close_button = tk.Button(
        window,
        text="Close",
        command=window.destroy,
        bg="#1E3A5F",
        fg="white",
        font=("Arial", 11, "bold"),
        padx=20,
        pady=5
    )
    close_button.pack(pady=10)


# =====================================
# 4. LOGOUT FUNCTION
# =====================================

def logout(window, root):

    window.destroy()

    root.deiconify()

    # Clear password field if it exists
    if hasattr(root, "password_entry"):
        root.password_entry.delete(0, tk.END)








