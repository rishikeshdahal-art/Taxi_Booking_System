
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

from auth import login, open_register


class YatraSathiApp:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("YatraSathi - Login")
        self.root.geometry("1400x900")
        self.root.resizable(False, False)

        self.background_photo = None
        self.remember_var = tk.IntVar()

        self.create_background()
        self.create_login_panel()

        self.root.mainloop()

    # =========================================
    # BACKGROUND IMAGE
    # =========================================

    def create_background(self):

        image_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "image.png"
        )

        try:

            background_image = Image.open(image_path)

            background_image = background_image.resize(
                (1400, 900),
                Image.Resampling.LANCZOS
            )

            self.background_photo = ImageTk.PhotoImage(
                background_image
            )

            background_label = tk.Label(
                self.root,
                image=self.background_photo
            )

            background_label.image = self.background_photo

            background_label.place(
                x=0,
                y=0,
                relwidth=1,
                relheight=1
            )

        except Exception as error:

            print("Login background image error:", error)

            self.root.configure(bg="#EAF4FF")

    # =========================================
    # LOGIN PANEL
    # =========================================

    def create_login_panel(self):

        self.login_frame = tk.Frame(
            self.root,
            bg="#DCEAFF",
            width=460,
            height=700
        )

        self.login_frame.place(x=850, y=50)
        self.login_frame.pack_propagate(False)

        self.create_heading()
        self.create_username_field()
        self.create_password_field()
        self.create_remember_option()
        self.create_login_button()
        self.create_google_button()
        self.create_signup_link()

        self.password_entry.bind(
            "<Return>",
            self.login_user
        )

        # Other modules can access this field
        self.root.password_entry = self.password_entry
        self.root.email_entry = self.email_entry

    # =========================================
    # HEADING
    # =========================================

    def create_heading(self):

        tk.Label(
            self.login_frame,
            text="Welcome Back!",
            font=("Arial", 30, "bold"),
            fg="#102C52",
            bg="#DCEAFF"
        ).pack(pady=(65, 10))

        tk.Label(
            self.login_frame,
            text="Login to continue with YatraSathi",
            font=("Arial", 13),
            fg="#526A8A",
            bg="#DCEAFF"
        ).pack(pady=(0, 35))

    # =========================================
    # USERNAME FIELD
    # =========================================

    def create_username_field(self):

        tk.Label(
            self.login_frame,
            text="Email or Username",
            font=("Arial", 12, "bold"),
            fg="#17345C",
            bg="#DCEAFF"
        ).pack(
            anchor="w",
            padx=45,
            pady=(10, 7)
        )

        self.email_entry = tk.Entry(
            self.login_frame,
            font=("Arial", 14),
            relief="solid",
            bd=1
        )

        self.email_entry.pack(
            fill="x",
            padx=45,
            ipady=10
        )

    # =========================================
    # PASSWORD FIELD
    # =========================================

    def create_password_field(self):

        tk.Label(
            self.login_frame,
            text="Password",
            font=("Arial", 12, "bold"),
            fg="#17345C",
            bg="#DCEAFF"
        ).pack(
            anchor="w",
            padx=45,
            pady=(22, 7)
        )

        self.password_entry = tk.Entry(
            self.login_frame,
            font=("Arial", 14),
            show="*",
            relief="solid",
            bd=1
        )

        self.password_entry.pack(
            fill="x",
            padx=45,
            ipady=10
        )

    # =========================================
    # REMEMBER ME
    # =========================================

    def create_remember_option(self):

        tk.Checkbutton(
            self.login_frame,
            text="Remember Me",
            variable=self.remember_var,
            font=("Arial", 11),
            bg="#DCEAFF",
            fg="#17345C",
            activebackground="#DCEAFF"
        ).pack(
            anchor="w",
            padx=42,
            pady=15
        )

    # =========================================
    # LOGIN BUTTON
    # =========================================

    def create_login_button(self):

        tk.Button(
            self.login_frame,
            text="LOGIN",
            font=("Arial", 15, "bold"),
            bg="#176BCB",
            fg="white",
            activebackground="#1058AA",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.login_user
        ).pack(
            fill="x",
            padx=45,
            pady=15,
            ipady=10
        )

    # =========================================
    # GOOGLE BUTTON
    # DESIGN ONLY
    # =========================================

    def create_google_button(self):

        tk.Button(
            self.login_frame,
            text="Continue with Google",
            font=("Arial", 12),
            bg="white",
            fg="#263F60",
            relief="solid",
            bd=1,
            cursor="hand2"
        ).pack(
            fill="x",
            padx=45,
            pady=5,
            ipady=8
        )

    # =========================================
    # SIGN UP LINK
    # =========================================

    def create_signup_link(self):

        signup_frame = tk.Frame(
            self.login_frame,
            bg="#DCEAFF"
        )

        signup_frame.pack(pady=20)

        tk.Label(
            signup_frame,
            text="Don't have an account?",
            font=("Arial", 11),
            fg="#526A8A",
            bg="#DCEAFF"
        ).pack(side="left")

        signup_label = tk.Label(
            signup_frame,
            text=" Sign Up",
            font=("Arial", 11, "bold"),
            fg="#1265C8",
            bg="#DCEAFF",
            cursor="hand2"
        )

        signup_label.pack(side="left")

        signup_label.bind(
            "<Button-1>",
            self.open_registration
        )

    # =========================================
    # LOGIN FUNCTION
    # =========================================

    def login_user(self, event=None):

        login(
            self.root,
            self.email_entry,
            self.password_entry
        )

    # =========================================
    # REGISTRATION FUNCTION
    # =========================================

    def open_registration(self, event=None):

        open_register(self.root)


# =========================================
# START APPLICATION
# =========================================

def start_application():

    app = YatraSathiApp()


if __name__ == "__main__":

    start_application()








