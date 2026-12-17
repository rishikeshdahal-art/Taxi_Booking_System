
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
from PIL import Image, ImageTk
import mysql.connector
import hashlib
import secrets
from database import connect_db


# =====================================================
# GENERAL DATABASE FUNCTIONS
# =====================================================

def get_database_connection():
    connection = connect_db()

    if connection is None:
        messagebox.showerror(
            "Database Error",
            "Could not connect to the database. Please check database.py."
        )

    return connection


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()


def show_table(title, headings, rows):
    """Display database records in a simple table window."""

    window = tk.Toplevel(root)
    window.title(title)
    window.geometry("1050x550")
    window.configure(bg="white")

    tk.Label(
        window,
        text=title,
        font=("Arial", 22, "bold"),
        fg="#102C52",
        bg="white"
    ).pack(pady=15)

    table_frame = tk.Frame(window, bg="white")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    table = ttk.Treeview(
        table_frame,
        columns=headings,
        show="headings"
    )

    for heading in headings:
        table.heading(heading, text=heading)
        table.column(heading, width=140, anchor="center")

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(yscrollcommand=scrollbar.set)

    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for row in rows:
        table.insert("", "end", values=row)

    tk.Button(
        window,
        text="Close",
        font=("Arial", 12, "bold"),
        bg="#176BCB",
        fg="white",
        command=window.destroy
    ).pack(pady=15)

    return window


# =====================================================
# LOGIN FUNCTION
# =====================================================

def login():

    username = email_entry.get().strip()
    password = password_entry.get()

    if username == "" or password == "":
        messagebox.showerror(
            "Error",
            "Please enter username and password."
        )
        return

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id, password_hash, salt, role
            FROM user
            WHERE username = %s
            """,
            (username,)
        )

        result = cursor.fetchone()

        if result is None:
            messagebox.showerror("Error", "Username not found.")
            return

        user_id = result[0]
        saved_hash = result[1]
        salt = result[2]
        user_role = result[3]

        entered_hash = hash_password(password, salt)

        if entered_hash != saved_hash:
            messagebox.showerror("Error", "Incorrect password.")
            return

        messagebox.showinfo(
            "Success",
            "Login successful!"
        )

        root.withdraw()

        if user_role == "customer":
            open_customer_dashboard(user_id, username)

        elif user_role == "driver":
            open_driver_dashboard(user_id, username)

        elif user_role == "admin":
            open_admin_dashboard(user_id, username)

        else:
            root.deiconify()
            messagebox.showerror(
                "Error",
                "Unknown account type."
            )

    except mysql.connector.Error as error:
        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:
        cursor.close()
        connection.close()


# =====================================================
# LOGOUT FUNCTION
# =====================================================

def logout(window):

    window.destroy()
    root.deiconify()

    password_entry.delete(0, tk.END)


# =====================================================
# CUSTOMER DASHBOARD
# =====================================================

def open_customer_dashboard(user_id, username):

    dashboard = tk.Toplevel(root)
    dashboard.title("YatraSathi - Customer Dashboard")
    dashboard.geometry("900x650")
    dashboard.configure(bg="#EAF4FF")
    dashboard.protocol(
        "WM_DELETE_WINDOW",
        lambda: logout(dashboard)
    )

    tk.Label(
        dashboard,
        text="YatraSathi",
        font=("Arial", 30, "bold"),
        fg="#1265C8",
        bg="#EAF4FF"
    ).pack(pady=(35, 5))

    tk.Label(
        dashboard,
        text="Customer Dashboard",
        font=("Arial", 21, "bold"),
        fg="#102C52",
        bg="#EAF4FF"
    ).pack(pady=5)

    tk.Label(
        dashboard,
        text="Welcome, " + username,
        font=("Arial", 14),
        fg="#526A8A",
        bg="#EAF4FF"
    ).pack(pady=10)

    button_frame = tk.Frame(
        dashboard,
        bg="#EAF4FF"
    )
    button_frame.pack(pady=25)

    button_style = {
        "font": ("Arial", 14, "bold"),
        "bg": "#176BCB",
        "fg": "white",
        "activebackground": "#1058AA",
        "activeforeground": "white",
        "relief": "flat",
        "width": 25,
        "pady": 10,
        "cursor": "hand2"
    }

    tk.Button(
        button_frame,
        text="Book a Taxi",
        command=lambda: book_taxi(user_id),
        **button_style
    ).pack(pady=9)

    tk.Button(
        button_frame,
        text="View My Bookings",
        command=lambda: view_customer_bookings(user_id),
        **button_style
    ).pack(pady=9)

    tk.Button(
        button_frame,
        text="Update a Booking",
        command=lambda: update_booking(user_id),
        **button_style
    ).pack(pady=9)

    tk.Button(
        button_frame,
        text="Cancel a Booking",
        command=lambda: cancel_booking(user_id),
        **button_style
    ).pack(pady=9)

    tk.Button(
        dashboard,
        text="Logout",
        font=("Arial", 12, "bold"),
        bg="#D9534F",
        fg="white",
        width=15,
        command=lambda: logout(dashboard)
    ).pack(pady=20)


# =====================================================
# CUSTOMER - BOOK TAXI
# =====================================================

def book_taxi(customer_id):

    booking_window = tk.Toplevel(root)
    booking_window.title("Book a Taxi")
    booking_window.geometry("550x570")
    booking_window.configure(bg="white")

    tk.Label(
        booking_window,
        text="Book Your Taxi",
        font=("Arial", 23, "bold"),
        fg="#102C52",
        bg="white"
    ).pack(pady=20)

    fields = {}

    field_names = [
        "Pickup Location",
        "Drop-off Location",
        "Travel Date (YYYY-MM-DD)",
        "Travel Time (HH:MM)"
    ]

    for field in field_names:

        tk.Label(
            booking_window,
            text=field,
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#263F60"
        ).pack(anchor="w", padx=55, pady=(12, 5))

        entry = tk.Entry(
            booking_window,
            font=("Arial", 13),
            relief="solid",
            bd=1
        )
        entry.pack(fill="x", padx=55, ipady=7)

        fields[field] = entry

    def save_booking():

        pickup = fields["Pickup Location"].get().strip()
        dropoff = fields["Drop-off Location"].get().strip()
        travel_date = fields["Travel Date (YYYY-MM-DD)"].get().strip()
        travel_time = fields["Travel Time (HH:MM)"].get().strip()

        if not pickup or not dropoff or not travel_date or not travel_time:
            messagebox.showerror(
                "Error",
                "Please fill in all booking fields.",
                parent=booking_window
            )
            return

        connection = get_database_connection()

        if connection is None:
            return

        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO booking
                (
                    customer_id,
                    pickup_location,
                    dropoff_location,
                    travel_date,
                    travel_time,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    customer_id,
                    pickup,
                    dropoff,
                    travel_date,
                    travel_time,
                    "Pending"
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Taxi booking created successfully!",
                parent=booking_window
            )

            booking_window.destroy()

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Booking Error",
                "Please check the date and time format.\n\n" + str(error),
                parent=booking_window
            )

        finally:
            cursor.close()
            connection.close()

    tk.Button(
        booking_window,
        text="Confirm Booking",
        font=("Arial", 14, "bold"),
        bg="#176BCB",
        fg="white",
        command=save_booking
    ).pack(fill="x", padx=55, pady=25, ipady=9)


# =====================================================
# CUSTOMER - VIEW BOOKINGS
# =====================================================

def view_customer_bookings(customer_id):

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                booking_id,
                pickup_location,
                dropoff_location,
                travel_date,
                travel_time,
                status,
                driver_id
            FROM booking
            WHERE customer_id = %s
            ORDER BY booking_id DESC
            """,
            (customer_id,)
        )

        rows = cursor.fetchall()

        show_table(
            "My Bookings",
            (
                "Booking ID",
                "Pickup",
                "Drop-off",
                "Date",
                "Time",
                "Status",
                "Driver ID"
            ),
            rows
        )

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))

    finally:
        cursor.close()
        connection.close()


# =====================================================
# CUSTOMER - UPDATE BOOKING
# =====================================================

def update_booking(customer_id):

    booking_id = simpledialog.askinteger(
        "Update Booking",
        "Enter your booking ID:"
    )

    if booking_id is None:
        return

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT status
            FROM booking
            WHERE booking_id = %s AND customer_id = %s
            """,
            (booking_id, customer_id)
        )

        result = cursor.fetchone()

        if result is None:
            messagebox.showerror(
                "Error",
                "Booking not found."
            )
            return

        if result[0] != "Pending":
            messagebox.showerror(
                "Error",
                "Only pending bookings can be updated."
            )
            return

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))
        return

    finally:
        cursor.close()
        connection.close()

    update_window = tk.Toplevel(root)
    update_window.title("Update Booking")
    update_window.geometry("500x470")
    update_window.configure(bg="white")

    tk.Label(
        update_window,
        text="Update Booking",
        font=("Arial", 22, "bold"),
        bg="white",
        fg="#102C52"
    ).pack(pady=20)

    fields = {}

    field_names = [
        "New Pickup Location",
        "New Drop-off Location",
        "New Travel Date (YYYY-MM-DD)",
        "New Travel Time (HH:MM)"
    ]

    for field in field_names:

        tk.Label(
            update_window,
            text=field,
            font=("Arial", 11, "bold"),
            bg="white"
        ).pack(anchor="w", padx=45, pady=(10, 4))

        entry = tk.Entry(
            update_window,
            font=("Arial", 12)
        )
        entry.pack(fill="x", padx=45, ipady=6)

        fields[field] = entry

    def save_changes():

        values = [
            fields[field].get().strip()
            for field in field_names
        ]

        if any(value == "" for value in values):
            messagebox.showerror(
                "Error",
                "Please complete all fields.",
                parent=update_window
            )
            return

        connection2 = get_database_connection()

        if connection2 is None:
            return

        cursor2 = connection2.cursor()

        try:
            cursor2.execute(
                """
                UPDATE booking
                SET pickup_location = %s,
                    dropoff_location = %s,
                    travel_date = %s,
                    travel_time = %s
                WHERE booking_id = %s
                  AND customer_id = %s
                  AND status = 'Pending'
                """,
                (
                    values[0],
                    values[1],
                    values[2],
                    values[3],
                    booking_id,
                    customer_id
                )
            )

            connection2.commit()

            if cursor2.rowcount == 0:
                messagebox.showerror(
                    "Error",
                    "The booking could not be updated.",
                    parent=update_window
                )
            else:
                messagebox.showinfo(
                    "Success",
                    "Booking updated successfully.",
                    parent=update_window
                )
                update_window.destroy()

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=update_window
            )

        finally:
            cursor2.close()
            connection2.close()

    tk.Button(
        update_window,
        text="Save Changes",
        font=("Arial", 13, "bold"),
        bg="#176BCB",
        fg="white",
        command=save_changes
    ).pack(pady=20, ipadx=25, ipady=7)


# =====================================================
# CUSTOMER - CANCEL BOOKING
# =====================================================

def cancel_booking(customer_id):

    booking_id = simpledialog.askinteger(
        "Cancel Booking",
        "Enter the booking ID you want to cancel:"
    )

    if booking_id is None:
        return

    confirm = messagebox.askyesno(
        "Confirm Cancellation",
        "Are you sure you want to cancel this booking?"
    )

    if not confirm:
        return

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE booking
            SET status = 'Cancelled'
            WHERE booking_id = %s
              AND customer_id = %s
              AND status = 'Pending'
            """,
            (booking_id, customer_id)
        )

        connection.commit()

        if cursor.rowcount == 0:
            messagebox.showerror(
                "Error",
                "Booking not found or it cannot be cancelled."
            )
        else:
            messagebox.showinfo(
                "Success",
                "Booking cancelled successfully."
            )

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))

    finally:
        cursor.close()
        connection.close()


# =====================================================
# DRIVER DASHBOARD
# =====================================================

def open_driver_dashboard(driver_id, username):

    dashboard = tk.Toplevel(root)
    dashboard.title("YatraSathi - Driver Dashboard")
    dashboard.geometry("850x550")
    dashboard.configure(bg="#EAF4FF")
    dashboard.protocol(
        "WM_DELETE_WINDOW",
        lambda: logout(dashboard)
    )

    tk.Label(
        dashboard,
        text="YatraSathi",
        font=("Arial", 30, "bold"),
        fg="#1265C8",
        bg="#EAF4FF"
    ).pack(pady=(45, 5))

    tk.Label(
        dashboard,
        text="Driver Dashboard",
        font=("Arial", 22, "bold"),
        fg="#102C52",
        bg="#EAF4FF"
    ).pack(pady=5)

    tk.Label(
        dashboard,
        text="Welcome, " + username,
        font=("Arial", 14),
        bg="#EAF4FF",
        fg="#526A8A"
    ).pack(pady=15)

    tk.Button(
        dashboard,
        text="View Assigned Trips",
        font=("Arial", 14, "bold"),
        bg="#176BCB",
        fg="white",
        width=25,
        pady=12,
        command=lambda: view_driver_bookings(driver_id)
    ).pack(pady=20)

    tk.Button(
        dashboard,
        text="Logout",
        font=("Arial", 12, "bold"),
        bg="#D9534F",
        fg="white",
        width=15,
        command=lambda: logout(dashboard)
    ).pack(pady=10)


# =====================================================
# DRIVER - VIEW ASSIGNED BOOKINGS
# =====================================================

def view_driver_bookings(driver_id):

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                booking_id,
                customer_id,
                pickup_location,
                dropoff_location,
                travel_date,
                travel_time,
                status
            FROM booking
            WHERE driver_id = %s
            ORDER BY travel_date, travel_time
            """,
            (driver_id,)
        )

        rows = cursor.fetchall()

        show_table(
            "My Assigned Trips",
            (
                "Booking ID",
                "Customer ID",
                "Pickup",
                "Drop-off",
                "Date",
                "Time",
                "Status"
            ),
            rows
        )

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))

    finally:
        cursor.close()
        connection.close()


# =====================================================
# ADMIN DASHBOARD
# =====================================================

def open_admin_dashboard(admin_id, username):

    dashboard = tk.Toplevel(root)
    dashboard.title("YatraSathi - Admin Dashboard")
    dashboard.geometry("900x600")
    dashboard.configure(bg="#EAF4FF")
    dashboard.protocol(
        "WM_DELETE_WINDOW",
        lambda: logout(dashboard)
    )

    tk.Label(
        dashboard,
        text="YatraSathi",
        font=("Arial", 30, "bold"),
        fg="#1265C8",
        bg="#EAF4FF"
    ).pack(pady=(40, 5))

    tk.Label(
        dashboard,
        text="Admin Dashboard",
        font=("Arial", 22, "bold"),
        fg="#102C52",
        bg="#EAF4FF"
    ).pack(pady=5)

    tk.Label(
        dashboard,
        text="Welcome, " + username,
        font=("Arial", 14),
        bg="#EAF4FF",
        fg="#526A8A"
    ).pack(pady=15)

    button_style = {
        "font": ("Arial", 14, "bold"),
        "bg": "#176BCB",
        "fg": "white",
        "width": 27,
        "pady": 10
    }

    tk.Button(
        dashboard,
        text="View All Bookings",
        command=view_all_bookings,
        **button_style
    ).pack(pady=10)

    tk.Button(
        dashboard,
        text="Assign Driver",
        command=assign_driver,
        **button_style
    ).pack(pady=10)

    tk.Button(
        dashboard,
        text="View Registered Drivers",
        command=view_drivers,
        **button_style
    ).pack(pady=10)

    tk.Button(
        dashboard,
        text="Logout",
        font=("Arial", 12, "bold"),
        bg="#D9534F",
        fg="white",
        width=15,
        command=lambda: logout(dashboard)
    ).pack(pady=20)


# =====================================================
# ADMIN - VIEW ALL BOOKINGS
# =====================================================

def view_all_bookings():

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                booking_id,
                customer_id,
                pickup_location,
                dropoff_location,
                travel_date,
                travel_time,
                status,
                driver_id
            FROM booking
            ORDER BY booking_id DESC
            """
        )

        rows = cursor.fetchall()

        show_table(
            "All Taxi Bookings",
            (
                "Booking ID",
                "Customer ID",
                "Pickup",
                "Drop-off",
                "Date",
                "Time",
                "Status",
                "Driver ID"
            ),
            rows
        )

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))

    finally:
        cursor.close()
        connection.close()


# =====================================================
# ADMIN - VIEW DRIVERS
# =====================================================

def view_drivers():

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id, username, full_name, phone, email
            FROM user
            WHERE role = 'driver'
            """
        )

        rows = cursor.fetchall()

        show_table(
            "Registered Drivers",
            (
                "Driver ID",
                "Username",
                "Full Name",
                "Phone",
                "Email"
            ),
            rows
        )

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", str(error))

    finally:
        cursor.close()
        connection.close()


# =====================================================
# ADMIN - ASSIGN DRIVER
# =====================================================

def assign_driver():

    booking_id = simpledialog.askinteger(
        "Assign Driver",
        "Enter booking ID:"
    )

    if booking_id is None:
        return

    driver_id = simpledialog.askinteger(
        "Assign Driver",
        "Enter registered driver ID:"
    )

    if driver_id is None:
        return

    connection = get_database_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        # Check whether the booking exists and is available.

        cursor.execute(
            """
            SELECT travel_date, travel_time, status
            FROM booking
            WHERE booking_id = %s
            """,
            (booking_id,)
        )

        booking = cursor.fetchone()

        if booking is None:
            messagebox.showerror(
                "Error",
                "Booking ID not found."
            )
            return

        if booking[2] != "Pending":
            messagebox.showerror(
                "Error",
                "This booking is not pending."
            )
            return

        # Check whether the selected user is a driver.

        cursor.execute(
            """
            SELECT id
            FROM user
            WHERE id = %s AND role = 'driver'
            """,
            (driver_id,)
        )

        driver = cursor.fetchone()

        if driver is None:
            messagebox.showerror(
                "Error",
                "The entered ID does not belong to a registered driver."
            )
            return

        # Check whether the driver already has a booking
        # at exactly the same date and time.

        cursor.execute(
            """
            SELECT booking_id
            FROM booking
            WHERE driver_id = %s
              AND travel_date = %s
              AND travel_time = %s
              AND status != 'Cancelled'
            """,
            (driver_id, booking[0], booking[1])
        )

        conflict = cursor.fetchone()

        if conflict is not None:
            messagebox.showerror(
                "Driver Unavailable",
                "This driver already has a booking at that date and time."
            )
            return

        # Assign the driver.

        cursor.execute(
            """
            UPDATE booking
            SET driver_id = %s,
                status = 'Assigned'
            WHERE booking_id = %s
            """,
            (driver_id, booking_id)
        )

        connection.commit()

        messagebox.showinfo(
            "Success",
            "Driver assigned successfully."
        )

    except mysql.connector.Error as error:
        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:
        cursor.close()
        connection.close()


# =====================================================
# REGISTRATION PAGE
# =====================================================

def open_register():

    register_window = tk.Toplevel(root)
    register_window.title("YatraSathi - Register")
    register_window.geometry("1400x900")
    register_window.resizable(False, False)
    register_window.configure(bg="#EAF4FF")

    # LEFT SIDE - KEEPING YOUR ORIGINAL DESIGN

    left_frame = tk.Frame(
        register_window,
        bg="#EAF4FF",
        width=700,
        height=900
    )

    left_frame.pack(side="left", fill="both")
    left_frame.pack_propagate(False)

    tk.Label(
        left_frame,
        text="YatraSathi",
        font=("Arial", 36, "bold"),
        fg="#1265C8",
        bg="#EAF4FF"
    ).pack(pady=(85, 5))

    tk.Label(
        left_frame,
        text="Travel Smart. Travel Together.",
        font=("Arial", 15, "bold"),
        fg="#17345C",
        bg="#EAF4FF"
    ).pack()

    tk.Label(
        left_frame,
        text="Create Your Account",
        font=("Arial", 29, "bold"),
        fg="#102C52",
        bg="#EAF4FF"
    ).pack(pady=(65, 10))

    tk.Label(
        left_frame,
        text="Join YatraSathi and book your next ride\nwith ease!",
        font=("Arial", 16),
        fg="#526A8A",
        bg="#EAF4FF",
        justify="center"
    ).pack()

    try:
        taxi_image = Image.open("yatrasathi_taxi_illustration.png")
        taxi_image = taxi_image.resize((620, 385))
        taxi_photo = ImageTk.PhotoImage(taxi_image)

        taxi_label = tk.Label(
            left_frame,
            image=taxi_photo,
            bg="#EAF4FF"
        )
        taxi_label.image = taxi_photo
        taxi_label.pack(side="bottom", pady=15)

    except Exception:
        tk.Label(
            left_frame,
            text="YatraSathi Taxi Booking System",
            font=("Arial", 18, "bold"),
            bg="#EAF4FF",
            fg="#1265C8"
        ).pack(side="bottom", pady=100)

    # RIGHT SIDE - SCROLLABLE REGISTRATION FORM

    right_frame = tk.Frame(
        register_window,
        bg="white",
        width=700,
        height=900
    )

    right_frame.pack(side="right", fill="both")
    right_frame.pack_propagate(False)

    canvas = tk.Canvas(
        right_frame,
        bg="white",
        highlightthickness=0
    )
    canvas.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(
        right_frame,
        orient="vertical",
        command=canvas.yview
    )
    scrollbar.pack(side="right", fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)

    form_frame = tk.Frame(
        canvas,
        bg="white"
    )

    canvas_window = canvas.create_window(
        (0, 0),
        window=form_frame,
        anchor="nw",
        width=680
    )

    def update_scroll_region(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    form_frame.bind("<Configure>", update_scroll_region)

    def update_canvas_width(event):
        canvas.itemconfig(canvas_window, width=event.width)

    canvas.bind("<Configure>", update_canvas_width)

    tk.Label(
        form_frame,
        text="Register Account",
        font=("Arial", 29, "bold"),
        fg="#102C52",
        bg="white"
    ).pack(pady=(45, 5))

    tk.Label(
        form_frame,
        text="Fill in the details to get started",
        font=("Arial", 15),
        fg="#71829D",
        bg="white"
    ).pack(pady=(0, 15))

    fields = {}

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
            font=("Arial", 12, "bold"),
            fg="#263F60",
            bg="white"
        ).pack(anchor="w", padx=65, pady=(10, 4))

        entry = tk.Entry(
            form_frame,
            font=("Arial", 13),
            bg="#F8FAFD",
            relief="solid",
            bd=1
        )

        if field in ("Password", "Confirm Password"):
            entry.configure(show="*")

        entry.pack(fill="x", padx=65, ipady=7)

        fields[field] = entry

    # ACCOUNT TYPE

    tk.Label(
        form_frame,
        text="Account Type",
        font=("Arial", 13, "bold"),
        fg="#17345C",
        bg="white"
    ).pack(anchor="w", padx=65, pady=(18, 8))

    role = tk.StringVar(value="customer")

    role_frame = tk.Frame(
        form_frame,
        bg="white"
    )
    role_frame.pack(fill="x", padx=65)

    tk.Radiobutton(
        role_frame,
        text="Customer",
        variable=role,
        value="customer",
        font=("Arial", 13),
        bg="#EAF4FF",
        fg="#17345C",
        selectcolor="#D4E8FF"
    ).pack(side="left", padx=10, ipadx=15, ipady=8)

    tk.Radiobutton(
        role_frame,
        text="Driver",
        variable=role,
        value="driver",
        font=("Arial", 13),
        bg="#F8FAFD",
        fg="#17345C",
        selectcolor="#D4E8FF"
    ).pack(side="right", padx=10, ipadx=15, ipady=8)

    # REGISTRATION FUNCTION

    def register_user():

        full_name = fields["Full Name"].get().strip()
        address = fields["Address"].get().strip()
        phone = fields["Phone Number"].get().strip()
        email = fields["Email"].get().strip()
        username = fields["Username"].get().strip()
        password = fields["Password"].get()
        confirm = fields["Confirm Password"].get()

        if (
            not full_name or not address or not phone
            or not email or not username
            or not password or not confirm
        ):
            messagebox.showerror(
                "Error",
                "Please fill in all fields.",
                parent=register_window
            )
            return

        if len(password) < 8:
            messagebox.showerror(
                "Error",
                "Password must have at least 8 characters.",
                parent=register_window
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Error",
                "Passwords do not match.",
                parent=register_window
            )
            return

        if "@" not in email or "." not in email:
            messagebox.showerror(
                "Error",
                "Please enter a valid email address.",
                parent=register_window
            )
            return

        # Generate salt and password hash.

        salt = secrets.token_hex(16)
        password_hash = hash_password(password, salt)

        connection = get_database_connection()

        if connection is None:
            return

        cursor = connection.cursor()

        try:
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
                    role.get(),
                    full_name,
                    address,
                    phone,
                    email
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Account created successfully!",
                parent=register_window
            )

            email_entry.delete(0, tk.END)
            email_entry.insert(0, username)

            register_window.destroy()

        except mysql.connector.Error as error:
            messagebox.showerror(
                "Registration Error",
                "Could not create account. The username may already exist.\n\n"
                + str(error),
                parent=register_window
            )

        finally:
            cursor.close()
            connection.close()

    tk.Button(
        form_frame,
        text="Register  →",
        font=("Arial", 16, "bold"),
        bg="#176BCB",
        fg="white",
        activebackground="#1058AA",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        command=register_user
    ).pack(fill="x", padx=65, pady=22, ipady=10)

    # LOGIN LINK

    bottom_frame = tk.Frame(
        form_frame,
        bg="white"
    )
    bottom_frame.pack(pady=(0, 35))

    tk.Label(
        bottom_frame,
        text="Already have an account?",
        font=("Arial", 12),
        fg="#526A8A",
        bg="white"
    ).pack(side="left")

    login_link = tk.Label(
        bottom_frame,
        text=" Login",
        font=("Arial", 12, "bold"),
        fg="#1265C8",
        bg="white",
        cursor="hand2"
    )
    login_link.pack(side="left")

    login_link.bind(
        "<Button-1>",
        lambda event: register_window.destroy()
    )


# =====================================================
# ORIGINAL LOGIN PAGE - YOUR DESIGN
# =====================================================

root = tk.Tk()

root.title("YatraSathi - Login")
root.geometry("1400x900")
root.resizable(False, False)

# Background image

try:
    background_image = Image.open("image.png")
    background_image = background_image.resize((1400, 900))
    background_photo = ImageTk.PhotoImage(background_image)

    background_label = tk.Label(
        root,
        image=background_photo
    )
    background_label.place(
        x=0,
        y=0,
        relwidth=1,
        relheight=1
    )

except Exception:
    root.configure(bg="#EAF4FF")


# LOGIN PANEL

login_frame = tk.Frame(
    root,
    bg="#DCEAFF",
    width=460,
    height=700
)

login_frame.place(x=850, y=50)
login_frame.pack_propagate(False)


# HEADING

tk.Label(
    login_frame,
    text="Welcome Back!",
    font=("Arial", 30, "bold"),
    fg="#102C52",
    bg="#DCEAFF"
).pack(pady=(65, 10))

tk.Label(
    login_frame,
    text="Login to continue with YatraSathi",
    font=("Arial", 13),
    fg="#526A8A",
    bg="#DCEAFF"
).pack(pady=(0, 35))


# USERNAME

tk.Label(
    login_frame,
    text="Email or Username",
    font=("Arial", 12, "bold"),
    fg="#17345C",
    bg="#DCEAFF"
).pack(anchor="w", padx=45, pady=(10, 7))

email_entry = tk.Entry(
    login_frame,
    font=("Arial", 14),
    relief="solid",
    bd=1
)

email_entry.pack(fill="x", padx=45, ipady=10)


# PASSWORD

tk.Label(
    login_frame,
    text="Password",
    font=("Arial", 12, "bold"),
    fg="#17345C",
    bg="#DCEAFF"
).pack(anchor="w", padx=45, pady=(22, 7))

password_entry = tk.Entry(
    login_frame,
    font=("Arial", 14),
    show="*",
    relief="solid",
    bd=1
)

password_entry.pack(fill="x", padx=45, ipady=10)


# REMEMBER ME

remember_var = tk.IntVar()

tk.Checkbutton(
    login_frame,
    text="Remember Me",
    variable=remember_var,
    font=("Arial", 11),
    bg="#DCEAFF",
    fg="#17345C",
    activebackground="#DCEAFF"
).pack(anchor="w", padx=42, pady=15)


# LOGIN BUTTON

tk.Button(
    login_frame,
    text="LOGIN",
    font=("Arial", 15, "bold"),
    bg="#176BCB",
    fg="white",
    activebackground="#1058AA",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    command=login
).pack(fill="x", padx=45, pady=15, ipady=10)


# GOOGLE BUTTON - DESIGN ONLY

tk.Button(
    login_frame,
    text="Continue with Google",
    font=("Arial", 12),
    bg="white",
    fg="#263F60",
    relief="solid",
    bd=1,
    cursor="hand2"
).pack(fill="x", padx=45, pady=5, ipady=8)


# SIGN UP LINK

signup_frame = tk.Frame(
    login_frame,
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
    lambda event: open_register()
)


# START PROGRAM

root.mainloop()

