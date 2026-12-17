
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from database import connect_db
from utils import show_table


# ==========================================
# 1. BOOK A TAXI
# ==========================================

def book_taxi(customer_id):

    window = tk.Toplevel()
    window.title("Book a Taxi - YatraSathi")
    window.geometry("450x450")
    window.configure(bg="white")

    tk.Label(
        window,
        text="Book Your Taxi",
        font=("Arial", 20, "bold"),
        fg="#1E3A5F",
        bg="white"
    ).pack(pady=20)

    tk.Label(window, text="Pickup Location", bg="white").pack()
    pickup_entry = tk.Entry(window, width=40)
    pickup_entry.pack(pady=8)

    tk.Label(window, text="Dropoff Location", bg="white").pack()
    dropoff_entry = tk.Entry(window, width=40)
    dropoff_entry.pack(pady=8)

    tk.Label(window, text="Travel Date (YYYY-MM-DD)", bg="white").pack()
    date_entry = tk.Entry(window, width=40)
    date_entry.pack(pady=8)

    tk.Label(window, text="Travel Time (HH:MM)", bg="white").pack()
    time_entry = tk.Entry(window, width=40)
    time_entry.pack(pady=8)

    def submit_booking():

        pickup = pickup_entry.get().strip()
        dropoff = dropoff_entry.get().strip()
        travel_date = date_entry.get().strip()
        travel_time = time_entry.get().strip()

        if not pickup or not dropoff or not travel_date or not travel_time:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields."
            )
            return

        try:
            travel_datetime = datetime.strptime(
                travel_date + " " + travel_time,
                "%Y-%m-%d %H:%M"
            )

            if travel_datetime <= datetime.now():
                messagebox.showwarning(
                    "Invalid Date",
                    "Please select a future date and time."
                )
                return

        except ValueError:
            messagebox.showerror(
                "Invalid Format",
                "Enter date as YYYY-MM-DD and time as HH:MM."
            )
            return

        if pickup.lower() == dropoff.lower():
            messagebox.showwarning(
                "Invalid Location",
                "Pickup and dropoff locations must be different."
            )
            return

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database."
            )
            return

        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO booking
                (customer_id, pickup_location, dropoff_location,
                 travel_date, travel_time, status, driver_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                customer_id,
                pickup,
                dropoff,
                travel_date,
                travel_time,
                "Pending",
                None
            )

            cursor.execute(query, values)
            connection.commit()

            messagebox.showinfo(
                "Booking Successful",
                "Your taxi has been booked successfully!"
            )

            window.destroy()

        except Exception as e:
            connection.rollback()
            messagebox.showerror(
                "Booking Error",
                str(e)
            )

        finally:
            cursor.close()
            connection.close()

    tk.Button(
        window,
        text="Confirm Booking",
        command=submit_booking,
        bg="#1E3A5F",
        fg="white",
        font=("Arial", 12, "bold"),
        padx=20,
        pady=8
    ).pack(pady=25)


# ==========================================
# 2. VIEW CUSTOMER BOOKINGS
# ==========================================

def view_customer_bookings(customer_id):

    connection = connect_db()

    if connection is None:
        messagebox.showerror(
            "Database Error",
            "Could not connect to the database."
        )
        return

    try:
        cursor = connection.cursor()

        query = """
            SELECT booking_id, pickup_location, dropoff_location,
                   travel_date, travel_time, status, driver_id
            FROM booking
            WHERE customer_id = %s
            ORDER BY booking_id DESC
        """

        cursor.execute(query, (customer_id,))
        rows = cursor.fetchall()

        headings = (
            "Booking ID",
            "Pickup",
            "Dropoff",
            "Date",
            "Time",
            "Status",
            "Driver ID"
        )

        show_table(
            "My Taxi Bookings",
            headings,
            rows
        )

    except Exception as e:
        messagebox.showerror(
            "Error",
            str(e)
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# 3. UPDATE CUSTOMER BOOKING
# ==========================================

def update_booking(customer_id):

    window = tk.Toplevel()
    window.title("Update Booking - YatraSathi")
    window.geometry("450x420")
    window.configure(bg="white")

    tk.Label(
        window,
        text="Update Your Booking",
        font=("Arial", 19, "bold"),
        fg="#1E3A5F",
        bg="white"
    ).pack(pady=20)

    tk.Label(window, text="Booking ID", bg="white").pack()
    booking_id_entry = tk.Entry(window, width=35)
    booking_id_entry.pack(pady=8)

    tk.Label(window, text="New Pickup Location", bg="white").pack()
    pickup_entry = tk.Entry(window, width=35)
    pickup_entry.pack(pady=8)

    tk.Label(window, text="New Dropoff Location", bg="white").pack()
    dropoff_entry = tk.Entry(window, width=35)
    dropoff_entry.pack(pady=8)

    tk.Label(window, text="New Travel Date (YYYY-MM-DD)", bg="white").pack()
    date_entry = tk.Entry(window, width=35)
    date_entry.pack(pady=8)

    tk.Label(window, text="New Travel Time (HH:MM)", bg="white").pack()
    time_entry = tk.Entry(window, width=35)
    time_entry.pack(pady=8)

    def save_changes():

        booking_id = booking_id_entry.get().strip()
        pickup = pickup_entry.get().strip()
        dropoff = dropoff_entry.get().strip()
        travel_date = date_entry.get().strip()
        travel_time = time_entry.get().strip()

        if not all([booking_id, pickup, dropoff, travel_date, travel_time]):
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields."
            )
            return

        try:
            booking_id = int(booking_id)

            travel_datetime = datetime.strptime(
                travel_date + " " + travel_time,
                "%Y-%m-%d %H:%M"
            )

            if travel_datetime <= datetime.now():
                messagebox.showwarning(
                    "Invalid Date",
                    "Please select a future date and time."
                )
                return

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Check your booking ID, date and time format."
            )
            return

        if pickup.lower() == dropoff.lower():
            messagebox.showwarning(
                "Invalid Location",
                "Pickup and dropoff must be different."
            )
            return

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database."
            )
            return

        try:
            cursor = connection.cursor()

            query = """
                UPDATE booking
                SET pickup_location = %s,
                    dropoff_location = %s,
                    travel_date = %s,
                    travel_time = %s
                WHERE booking_id = %s
                  AND customer_id = %s
                  AND status = 'Pending'
            """

            cursor.execute(
                query,
                (
                    pickup,
                    dropoff,
                    travel_date,
                    travel_time,
                    booking_id,
                    customer_id
                )
            )

            connection.commit()

            if cursor.rowcount > 0:
                messagebox.showinfo(
                    "Updated",
                    "Your booking has been updated successfully!"
                )
                window.destroy()
            else:
                messagebox.showwarning(
                    "Not Updated",
                    "Booking not found, or it is no longer pending."
                )

        except Exception as e:
            connection.rollback()
            messagebox.showerror(
                "Update Error",
                str(e)
            )

        finally:
            cursor.close()
            connection.close()

    tk.Button(
        window,
        text="Save Changes",
        command=save_changes,
        bg="#1E3A5F",
        fg="white",
        font=("Arial", 11, "bold"),
        padx=20,
        pady=8
    ).pack(pady=20)


# ==========================================
# 4. CANCEL CUSTOMER BOOKING
# ==========================================

def cancel_booking(customer_id):

    window = tk.Toplevel()
    window.title("Cancel Booking - YatraSathi")
    window.geometry("400x250")
    window.configure(bg="white")

    tk.Label(
        window,
        text="Cancel Your Booking",
        font=("Arial", 18, "bold"),
        fg="#1E3A5F",
        bg="white"
    ).pack(pady=25)

    tk.Label(
        window,
        text="Enter Booking ID",
        bg="white"
    ).pack()

    booking_id_entry = tk.Entry(window, width=30)
    booking_id_entry.pack(pady=10)

    def confirm_cancel():

        booking_id = booking_id_entry.get().strip()

        if not booking_id:
            messagebox.showwarning(
                "Missing Information",
                "Please enter your booking ID."
            )
            return

        try:
            booking_id = int(booking_id)
        except ValueError:
            messagebox.showerror(
                "Invalid ID",
                "Booking ID must be a number."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Cancellation",
            "Are you sure you want to cancel this booking?"
        )

        if not confirm:
            return

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database."
            )
            return

        try:
            cursor = connection.cursor()

            query = """
                UPDATE booking
                SET status = 'Cancelled'
                WHERE booking_id = %s
                  AND customer_id = %s
                  AND status = 'Pending'
            """

            cursor.execute(
                query,
                (booking_id, customer_id)
            )

            connection.commit()

            if cursor.rowcount > 0:
                messagebox.showinfo(
                    "Cancelled",
                    "Your booking has been cancelled."
                )
                window.destroy()
            else:
                messagebox.showwarning(
                    "Not Cancelled",
                    "Booking not found, or it cannot be cancelled."
                )

        except Exception as e:
            connection.rollback()
            messagebox.showerror(
                "Cancellation Error",
                str(e)
            )

        finally:
            cursor.close()
            connection.close()

    tk.Button(
        window,
        text="Cancel Booking",
        command=confirm_cancel,
        bg="#C0392B",
        fg="white",
        font=("Arial", 11, "bold"),
        padx=20,
        pady=8
    ).pack(pady=15)

# =====================================================
# ADMIN FUNCTIONS
# =====================================================

def view_all_bookings():

    window = tk.Toplevel()
    window.title("All Bookings - YatraSathi")
    window.geometry("1100x550")
    window.configure(bg="white")

    tk.Label(
        window,
        text="All Taxi Bookings",
        font=("Arial", 22, "bold"),
        bg="white",
        fg="#1E3A5F"
    ).pack(pady=15)

    columns = (
        "ID", "Customer", "Pickup", "Dropoff",
        "Date", "Time", "Status", "Driver"
    )

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=125, anchor="center")

    table.pack(fill="both", expand=True, padx=15, pady=15)

    connection = connect_db()

    if connection is None:
        messagebox.showerror("Error", "Database connection failed.")
        window.destroy()
        return

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.booking_id,
                u.username,
                b.pickup_location,
                b.dropoff_location,
                b.travel_date,
                b.travel_time,
                b.status,
                b.driver_id
            FROM booking b
            LEFT JOIN user u ON b.customer_id = u.id
            ORDER BY b.booking_id DESC
        """)

        for row in cursor.fetchall():
            table.insert("", "end", values=row)

    except Exception as error:
        messagebox.showerror("Booking Error", str(error))

    finally:
        if cursor:
            cursor.close()
        connection.close()


# =====================================================
# ASSIGN DRIVER
# =====================================================

def assign_driver():

    window = tk.Toplevel()
    window.title("Assign Driver - YatraSathi")
    window.geometry("450x350")
    window.configure(bg="white")

    tk.Label(
        window,
        text="Assign Driver",
        font=("Arial", 22, "bold"),
        fg="#1E3A5F",
        bg="white"
    ).pack(pady=25)

    tk.Label(
        window,
        text="Booking ID",
        bg="white",
        font=("Arial", 11, "bold")
    ).pack()

    booking_entry = tk.Entry(window, width=35)
    booking_entry.pack(pady=8)

    tk.Label(
        window,
        text="Driver ID",
        bg="white",
        font=("Arial", 11, "bold")
    ).pack()

    driver_entry = tk.Entry(window, width=35)
    driver_entry.pack(pady=8)

    def save_assignment():

        booking_id = booking_entry.get().strip()
        driver_id = driver_entry.get().strip()

        if not booking_id or not driver_id:
            messagebox.showwarning(
                "Missing Information",
                "Enter both Booking ID and Driver ID.",
                parent=window
            )
            return

        try:
            booking_id = int(booking_id)
            driver_id = int(driver_id)
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Booking ID and Driver ID must be numbers.",
                parent=window
            )
            return

        connection = connect_db()

        if connection is None:
            messagebox.showerror("Error", "Database connection failed.")
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT id FROM booking WHERE booking_id = %s",
                (booking_id,)
            )

            if cursor.fetchone() is None:
                messagebox.showerror(
                    "Error",
                    "Booking not found.",
                    parent=window
                )
                return

            cursor.execute(
                "SELECT id FROM user WHERE id = %s AND role = 'driver'",
                (driver_id,)
            )

            if cursor.fetchone() is None:
                messagebox.showerror(
                    "Error",
                    "Driver ID not found.",
                    parent=window
                )
                return

            cursor.execute("""
                UPDATE booking
                SET driver_id = %s
                WHERE booking_id = %s
            """, (driver_id, booking_id))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Driver assigned successfully!",
                parent=window
            )

            window.destroy()

        except Exception as error:
            connection.rollback()
            messagebox.showerror(
                "Assignment Error",
                str(error),
                parent=window
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    tk.Button(
        window,
        text="Assign Driver",
        command=save_assignment,
        bg="#176BCB",
        fg="white",
        font=("Arial", 12, "bold"),
        relief="flat",
        padx=25,
        pady=9
    ).pack(pady=25)


# =====================================================
# VIEW REGISTERED DRIVERS
# =====================================================

def view_registered_drivers():

    window = tk.Toplevel()
    window.title("Registered Drivers - YatraSathi")
    window.geometry("850x500")
    window.configure(bg="white")

    tk.Label(
        window,
        text="Registered Drivers",
        font=("Arial", 22, "bold"),
        bg="white",
        fg="#1E3A5F"
    ).pack(pady=20)

    columns = ("Driver ID", "Username", "Full Name", "Phone", "Email")

    table = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=150, anchor="center")

    table.pack(fill="both", expand=True, padx=15, pady=15)

    connection = connect_db()

    if connection is None:
        messagebox.showerror("Error", "Database connection failed.")
        window.destroy()
        return

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, username, full_name, phone, email
            FROM user
            WHERE role = 'driver'
            ORDER BY id DESC
        """)

        for row in cursor.fetchall():
            table.insert("", "end", values=row)

    except Exception as error:
        messagebox.showerror("Driver Error", str(error))

    finally:
        if cursor:
            cursor.close()
        connection.close()
