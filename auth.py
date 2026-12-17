
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import mysql.connector
import hashlib
import secrets
import os

from database import connect_db


# =====================================================
# PASSWORD HASHING
# =====================================================

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()


# =====================================================
# AUTHENTICATION CLASS
# =====================================================

class Authentication:

    def __init__(self, root):
        self.root = root

    # =================================================
    # DATABASE CONNECTION
    # =================================================

    def get_database_connection(self):

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database. Please check database.py."
            )

        return connection

    # =================================================
    # LOGIN
    # =================================================

    def login(self, username_entry, password_entry):

        username = username_entry.get().strip()
        password = password_entry.get()

        if not username or not password:
            messagebox.showerror(
                "Error",
                "Please enter username and password.",
                parent=self.root
            )
            return

        connection = self.get_database_connection()

        if connection is None:
            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT id, username, password_hash, salt, role
                FROM user
                WHERE username = %s
                """,
                (username,)
            )

            result = cursor.fetchone()

            if result is None:
                messagebox.showerror(
                    "Error",
                    "Username not found.",
                    parent=self.root
                )
                return

            user_id, db_username, saved_hash, salt, user_role = result

            entered_hash = hash_password(password, salt)

            if entered_hash != saved_hash:
                messagebox.showerror(
                    "Error",
                    "Incorrect password.",
                    parent=self.root
                )
                return

            messagebox.showinfo(
                "Success",
                "Login successful!",
                parent=self.root
            )

            self.root.withdraw()

            if user_role == "customer":

                from customer import open_customer_dashboard

                open_customer_dashboard(
                    self.root,
                    user_id,
                    db_username
                )

            elif user_role == "driver":

                from driver import open_driver_dashboard

                open_driver_dashboard(
                    self.root,
                    user_id,
                    db_username
                )

            elif user_role == "admin":

                from admin import open_admin_dashboard

                open_admin_dashboard(
                    self.root,
                    user_id,
                    db_username
                )

            else:

                self.root.deiconify()

                messagebox.showerror(
                    "Error",
                    "Unknown account type.",
                    parent=self.root
                )

        except mysql.connector.Error as error:

            self.root.deiconify()

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.root
            )

        except Exception as error:

            self.root.deiconify()

            messagebox.showerror(
                "Login Error",
                str(error),
                parent=self.root
            )

        finally:

            if cursor:
                cursor.close()

            connection.close()

    # =================================================
    # REGISTRATION PAGE
    # =================================================

    def open_register(self):

        self.register_window = tk.Toplevel(self.root)

        self.register_window.title("YatraSathi - Create Account")
        self.register_window.geometry("1100x750")
        self.register_window.resizable(False, False)
        self.register_window.configure(bg="#F3F7FC")

        self.register_window.update_idletasks()

        x = (self.register_window.winfo_screenwidth() - 1100) // 2
        y = (self.register_window.winfo_screenheight() - 750) // 2

        self.register_window.geometry(
            f"1100x750+{x}+{y}"
        )

        self.register_window.transient(self.root)
        self.register_window.grab_set()

        # =================================================
        # LEFT PANEL
        # =================================================

        left_frame = tk.Frame(
            self.register_window,
            bg="#EAF4FF",
            width=440,
            height=750
        )

        left_frame.pack(side="left", fill="y")
        left_frame.pack_propagate(False)

        tk.Label(
            left_frame,
            text="YatraSathi",
            font=("Arial", 34, "bold"),
            fg="#1265C8",
            bg="#EAF4FF"
        ).pack(pady=(65, 8))

        tk.Label(
            left_frame,
            text="Travel Smart. Travel Together.",
            font=("Arial", 13, "bold"),
            fg="#385577",
            bg="#EAF4FF"
        ).pack()

        tk.Label(
            left_frame,
            text="Create Your Account",
            font=("Arial", 24, "bold"),
            fg="#102C52",
            bg="#EAF4FF"
        ).pack(pady=(75, 12))

        tk.Label(
            left_frame,
            text="Join YatraSathi and enjoy a simple\nand convenient taxi booking experience.",
            font=("Arial", 13),
            fg="#526A8A",
            bg="#EAF4FF",
            justify="center"
        ).pack()

        # =================================================
        # REGISTRATION IMAGE
        # =================================================

        image_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "yatrasathi_taxi_illustration.png"
        )

        try:

            taxi_image = Image.open(image_path)

            taxi_image = taxi_image.resize(
                (390, 300),
                Image.Resampling.LANCZOS
            )

            self.taxi_photo = ImageTk.PhotoImage(taxi_image)

            image_label = tk.Label(
                left_frame,
                image=self.taxi_photo,
                bg="#EAF4FF"
            )

            image_label.image = self.taxi_photo
            image_label.pack(side="bottom", pady=25)

        except Exception as error:

            print("Registration image error:", error)

            tk.Label(
                left_frame,
                text="Your Journey Starts Here!",
                font=("Arial", 17, "bold"),
                fg="#1265C8",
                bg="#EAF4FF"
            ).pack(side="bottom", pady=100)

        # =================================================
        # RIGHT PANEL
        # =================================================

        right_frame = tk.Frame(
            self.register_window,
            bg="white",
            width=660,
            height=750
        )

        right_frame.pack(side="right", fill="both", expand=True)
        right_frame.pack_propagate(False)

        form_frame = tk.Frame(
            right_frame,
            bg="white",
            width=500
        )

        form_frame.pack(
            fill="both",
            expand=True,
            padx=65,
            pady=25
        )

        # =================================================
        # FORM HEADING
        # =================================================

        tk.Label(
            form_frame,
            text="Create Account",
            font=("Arial", 26, "bold"),
            fg="#102C52",
            bg="white"
        ).pack(pady=(5, 4))

        tk.Label(
            form_frame,
            text="Enter your details to register with YatraSathi",
            font=("Arial", 11),
            fg="#71829D",
            bg="white"
        ).pack(pady=(0, 14))

        # =================================================
        # INPUT FIELDS
        # =================================================

        self.fields = {}

        field_names = [
            "Full Name",
            "Address",
            "Phone Number",
            "Email",
            "Username",
            "Password",
            "Confirm Password"
        ]

        for field in field_names:

            tk.Label(
                form_frame,
                text=field,
                font=("Arial", 10, "bold"),
                fg="#263F60",
                bg="white"
            ).pack(
                anchor="w",
                pady=(5, 3)
            )

            entry = tk.Entry(
                form_frame,
                font=("Arial", 11),
                bg="#F5F8FC",
                fg="#243B55",
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightbackground="#D8E3F0",
                highlightcolor="#176BCB"
            )

            if field in ("Password", "Confirm Password"):
                entry.configure(show="*")

            entry.pack(
                fill="x",
                ipady=5
            )

            self.fields[field] = entry

        # =================================================
        # ACCOUNT TYPE
        # =================================================

        tk.Label(
            form_frame,
            text="Account Type",
            font=("Arial", 11, "bold"),
            fg="#263F60",
            bg="white"
        ).pack(
            anchor="w",
            pady=(12, 5)
        )

        self.role = tk.StringVar(value="customer")

        role_frame = tk.Frame(
            form_frame,
            bg="white"
        )

        role_frame.pack(anchor="w")

        tk.Radiobutton(
            role_frame,
            text="Customer",
            variable=self.role,
            value="customer",
            font=("Arial", 10),
            bg="white",
            fg="#17345C",
            activebackground="white",
            selectcolor="#DCEBFA"
        ).pack(side="left", padx=(0, 25))

        tk.Radiobutton(
            role_frame,
            text="Driver",
            variable=self.role,
            value="driver",
            font=("Arial", 10),
            bg="white",
            fg="#17345C",
            activebackground="white",
            selectcolor="#DCEBFA"
        ).pack(side="left")

        # =================================================
        # REGISTER USER
        # =================================================

        tk.Button(
            form_frame,
            text="Create Account  →",
            font=("Arial", 13, "bold"),
            bg="#176BCB",
            fg="white",
            activebackground="#1058AA",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.register_user
        ).pack(
            fill="x",
            pady=(15, 10),
            ipady=7
        )

        # =================================================
        # BACK TO LOGIN
        # =================================================

        bottom_frame = tk.Frame(
            form_frame,
            bg="white"
        )

        bottom_frame.pack(pady=(3, 0))

        tk.Label(
            bottom_frame,
            text="Already have an account?",
            font=("Arial", 10),
            fg="#526A8A",
            bg="white"
        ).pack(side="left")

        login_link = tk.Label(
            bottom_frame,
            text=" Login",
            font=("Arial", 10, "bold"),
            fg="#1265C8",
            bg="white",
            cursor="hand2"
        )

        login_link.pack(side="left")

        login_link.bind(
            "<Button-1>",
            lambda event: self.register_window.destroy()
        )

    # =================================================
    # REGISTER USER FUNCTION
    # =================================================

    def register_user(self):

        full_name = self.fields["Full Name"].get().strip()
        address = self.fields["Address"].get().strip()
        phone = self.fields["Phone Number"].get().strip()
        email = self.fields["Email"].get().strip()
        username = self.fields["Username"].get().strip()
        password = self.fields["Password"].get()
        confirm = self.fields["Confirm Password"].get()

        if not all([
            full_name,
            address,
            phone,
            email,
            username,
            password,
            confirm
        ]):

            messagebox.showerror(
                "Error",
                "Please fill in all fields.",
                parent=self.register_window
            )
            return

        if len(password) < 8:

            messagebox.showerror(
                "Error",
                "Password must have at least 8 characters.",
                parent=self.register_window
            )
            return

        if password != confirm:

            messagebox.showerror(
                "Error",
                "Passwords do not match.",
                parent=self.register_window
            )
            return

        if "@" not in email or "." not in email:

            messagebox.showerror(
                "Error",
                "Please enter a valid email address.",
                parent=self.register_window
            )
            return

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        connection = self.get_database_connection()

        if connection is None:
            return

        cursor = None

        try:

            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO user
                (
                    username,
                    password_hash,
                    salt,
                    role,
                    full_name,
                    address,
                    phone,
                    email
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    username,
                    password_hash,
                    salt,
                    self.role.get(),
                    full_name,
                    address,
                    phone,
                    email
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Your account has been created successfully!",
                parent=self.register_window
            )

            # Fill username in login page
            if hasattr(self.root, "email_entry"):

                self.root.email_entry.delete(0, tk.END)
                self.root.email_entry.insert(0, username)

            self.register_window.destroy()

        except mysql.connector.Error as error:

            connection.rollback()

            messagebox.showerror(
                "Registration Error",
                "Could not create account.\n"
                "Username or email may already exist.\n\n"
                + str(error),
                parent=self.register_window
            )

        finally:

            if cursor:
                cursor.close()

            connection.close()


# =====================================================
# COMPATIBILITY FUNCTIONS
# =====================================================

def login(root, username_entry, password_entry):

    auth = Authentication(root)

    auth.login(
        username_entry,
        password_entry
    )


def open_register(root):

    auth = Authentication(root)

    auth.open_register()
