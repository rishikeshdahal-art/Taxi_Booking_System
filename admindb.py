"""
YatraSathi - Admin Dashboard
Tkinter admin panel connected to the existing Taxi_Booking_System database.

Uses the existing tables:
- user
- booking
- driver_rating

Password hashing matches auth.py (PBKDF2-HMAC SHA256, 100000 iterations).
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
import hashlib
import secrets

from database import connect_db


NAVY = "#142D4E"
DARK = "#102C4D"
BLUE = "#2878D0"
LIGHT_BLUE = "#EAF4FF"
BG = "#F3F7FC"
WHITE = "#FFFFFF"
TEXT = "#26384A"
GREY = "#718096"
GREEN = "#15966B"
RED = "#D94B4B"
ORANGE = "#D99124"
BORDER = "#D8E5F2"


def hash_password(password, salt):
    """Use the same password hashing method as auth.py."""
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()


def open_admin_dashboard(root, user_id, username):
    window = tk.Toplevel(root)
    window.title("YatraSathi - Admin Dashboard")
    window.geometry("1450x850")
    window.minsize(1120, 700)
    window.configure(bg=BG)

    current_page = None
    nav_buttons = {}

    # ---------------- DATABASE HELPERS ----------------

    def db_fetch(query, values=()):
        connection = connect_db()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to MySQL.",
                parent=window
            )
            return []

        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, values)
            return cursor.fetchall()
        except Exception as error:
            messagebox.showerror("Database Error", str(error), parent=window)
            return []
        finally:
            if cursor:
                cursor.close()
            connection.close()

    def db_change(query, values=()):
        connection = connect_db()
        if connection is None:
            messagebox.showerror(
                "Database Error", "Could not connect to MySQL.",
                parent=window
            )
            return None

        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(query, values)
            connection.commit()
            return cursor.rowcount
        except Exception as error:
            connection.rollback()
            messagebox.showerror("Database Error", str(error), parent=window)
            return None
        finally:
            if cursor:
                cursor.close()
            connection.close()

    def get_admin():
        rows = db_fetch(
            """
            SELECT id, username, full_name, address, phone, email, role
            FROM user
            WHERE id = %s AND role = 'admin'
            """,
            (user_id,)
        )
        return rows[0] if rows else None

    admin = get_admin()
    if not admin:
        messagebox.showerror(
            "Access Denied",
            "This account is not an administrator.",
            parent=root
        )
        window.destroy()
        root.deiconify()
        return

    # ---------------- WINDOW LAYOUT ----------------

    sidebar = tk.Frame(window, bg=NAVY, width=245)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar, text="🚕 YatraSathi",
        font=("Arial", 21, "bold"), bg=NAVY, fg=WHITE
    ).pack(anchor="w", padx=20, pady=(25, 2))

    tk.Label(
        sidebar, text="ADMINISTRATION PANEL",
        font=("Arial", 8, "bold"), bg=NAVY, fg="#AFC9E8"
    ).pack(anchor="w", padx=22, pady=(0, 25))

    main = tk.Frame(window, bg=BG)
    main.pack(side="right", fill="both", expand=True)

    topbar = tk.Frame(main, bg=WHITE, height=65)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)

    top_title = tk.Label(
        topbar, text="Admin Dashboard",
        font=("Arial", 17, "bold"), bg=WHITE, fg=DARK
    )
    top_title.pack(side="left", padx=28, pady=17)

    tk.Label(
        topbar, text=f"Administrator: {admin['full_name'] or username}",
        font=("Arial", 10, "bold"), bg=WHITE, fg=GREY
    ).pack(side="right", padx=25)

    content = tk.Frame(main, bg=BG)
    content.pack(fill="both", expand=True, padx=25, pady=20)

    def clear_page():
        for widget in content.winfo_children():
            widget.destroy()

    def page_heading(title, subtitle):
        tk.Label(
            content, text=title, font=("Arial", 21, "bold"),
            bg=BG, fg=DARK
        ).pack(anchor="w")
        tk.Label(
            content, text=subtitle, font=("Arial", 10),
            bg=BG, fg=GREY
        ).pack(anchor="w", pady=(4, 17))

    def card(parent, title=None):
        frame = tk.Frame(
            parent, bg=WHITE,
            highlightbackground=BORDER, highlightthickness=1
        )
        if title:
            tk.Label(
                frame, text=title, font=("Arial", 11, "bold"),
                bg=WHITE, fg=NAVY
            ).pack(anchor="w", padx=16, pady=(14, 8))
        return frame

    def make_button(parent, text, command, color=BLUE):
        return tk.Button(
            parent, text=text, command=command,
            font=("Arial", 9, "bold"), bg=color, fg=WHITE,
            activebackground=color, activeforeground=WHITE,
            relief="flat", cursor="hand2", padx=13, pady=8
        )

    def make_table(parent, columns, widths=None, height=12):
        holder = tk.Frame(parent, bg=WHITE)
        holder.pack(fill="both", expand=True, padx=14, pady=12)

        table = ttk.Treeview(
            holder, columns=columns, show="headings", height=height
        )
        for index, column in enumerate(columns):
            table.heading(column, text=column)
            width = widths[index] if widths else 125
            table.column(column, width=width, minwidth=70, anchor="center")

        yscroll = ttk.Scrollbar(holder, orient="vertical", command=table.yview)
        xscroll = ttk.Scrollbar(holder, orient="horizontal", command=table.xview)
        table.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        table.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        holder.grid_rowconfigure(0, weight=1)
        holder.grid_columnconfigure(0, weight=1)
        return table

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Treeview", background=WHITE, foreground=TEXT,
        fieldbackground=WHITE, rowheight=31, font=("Arial", 9)
    )
    style.configure(
        "Treeview.Heading", background=NAVY, foreground=WHITE,
        font=("Arial", 9, "bold"), padding=8
    )
    style.map(
        "Treeview", background=[("selected", "#D7E9FC")],
        foreground=[("selected", DARK)]
    )

    # ---------------- SHARED DATA ----------------

    def get_users(role=None):
        if role:
            return db_fetch(
                """
                SELECT id, username, full_name, phone, email, address, role
                FROM user WHERE role = %s ORDER BY id DESC
                """,
                (role,)
            )
        return db_fetch(
            """
            SELECT id, username, full_name, phone, email, address, role
            FROM user WHERE role IN ('customer', 'driver')
            ORDER BY id DESC
            """
        )

    def get_all_bookings():
        return db_fetch(
            """
            SELECT
                b.booking_id, b.customer_id, b.driver_id,
                b.pickup_location, b.dropoff_location,
                b.travel_date, b.travel_time, b.status,
                b.estimated_fare, b.discount_amount, b.vehicle_type,
                c.full_name AS customer_name,
                d.full_name AS driver_name
            FROM booking b
            LEFT JOIN user c ON b.customer_id = c.id
            LEFT JOIN user d ON b.driver_id = d.id
            ORDER BY b.booking_id DESC
            """
        )

    # ---------------- DASHBOARD ----------------

    def dashboard_page():
        clear_page()
        page_heading(
            "Dashboard Overview",
            "Monitor customers, drivers, bookings and trip activity."
        )

        users = get_users()
        bookings = get_all_bookings()
        customers = sum(1 for item in users if item["role"] == "customer")
        drivers = sum(1 for item in users if item["role"] == "driver")
        pending = sum(1 for item in bookings if item["status"] == "Pending")
        completed = sum(1 for item in bookings if item["status"] == "Completed")
        revenue = sum(
            float(item["estimated_fare"] or 0) -
            float(item["discount_amount"] or 0)
            for item in bookings if item["status"] == "Completed"
        )

        stats = [
            ("TOTAL CUSTOMERS", customers, BLUE),
            ("TOTAL DRIVERS", drivers, "#15966B"),
            ("TOTAL BOOKINGS", len(bookings), ORANGE),
            ("PENDING BOOKINGS", pending, RED),
            ("COMPLETED TRIPS", completed, GREEN),
            ("COMPLETED FARES", f"NPR {revenue:,.0f}", NAVY)
        ]

        stats_frame = tk.Frame(content, bg=BG)
        stats_frame.pack(fill="x")

        for index, (label, value, color) in enumerate(stats):
            box = tk.Frame(
                stats_frame, bg=WHITE,
                highlightbackground=BORDER, highlightthickness=1
            )
            box.grid(
                row=index // 3, column=index % 3,
                sticky="nsew", padx=5, pady=5
            )
            tk.Label(
                box, text=label, bg=WHITE, fg=GREY,
                font=("Arial", 9, "bold")
            ).pack(anchor="w", padx=16, pady=(14, 5))
            tk.Label(
                box, text=str(value), bg=WHITE, fg=color,
                font=("Arial", 20, "bold")
            ).pack(anchor="w", padx=16, pady=(0, 14))

        for column in range(3):
            stats_frame.grid_columnconfigure(column, weight=1)

        recent_card = card(content, "Recent Bookings")
        recent_card.pack(fill="both", expand=True, pady=(15, 0))
        table = make_table(
            recent_card,
            ("Booking ID", "Customer", "Driver", "Pickup",
             "Destination", "Date", "Fare", "Status"),
            (85, 130, 130, 145, 145, 100, 95, 100),
            7
        )
        for item in bookings[:10]:
            table.insert(
                "", "end",
                values=(
                    item["booking_id"], item["customer_name"] or "Unknown",
                    item["driver_name"] or "Not assigned",
                    item["pickup_location"], item["dropoff_location"],
                    item["travel_date"],
                    f'NPR {float(item["estimated_fare"] or 0):,.0f}',
                    item["status"]
                )
            )

    # ---------------- USER MANAGEMENT ----------------

    def user_management_page(role):
        clear_page()
        title = "Customer Management" if role == "customer" else "Driver Management"
        page_heading(title, f"View, search, add, edit and manage {role} accounts.")

        toolbar = tk.Frame(content, bg=BG)
        toolbar.pack(fill="x", pady=(0, 10))

        search_var = tk.StringVar()
        tk.Label(
            toolbar, text="Search name / username / phone:",
            bg=BG, fg=TEXT, font=("Arial", 9, "bold")
        ).pack(side="left", padx=(0, 8))
        search_entry = tk.Entry(toolbar, textvariable=search_var, width=28)
        search_entry.pack(side="left", ipady=5)

        table_card = card(content)
        table_card.pack(fill="both", expand=True)
        table = make_table(
            table_card,
            ("ID", "Full Name", "Username", "Phone", "Email", "Address"),
            (60, 160, 120, 120, 180, 200),
            14
        )
        row_data = {}

        def load_rows():
            for row in table.get_children():
                table.delete(row)
            row_data.clear()
            term = search_var.get().strip().lower()
            for item in get_users(role):
                searchable = " ".join(str(item.get(key) or "") for key in
                                      ("full_name", "username", "phone", "email"))
                if term and term not in searchable.lower():
                    continue
                row = table.insert(
                    "", "end",
                    values=(
                        item["id"], item["full_name"] or "",
                        item["username"], item["phone"] or "",
                        item["email"] or "", item["address"] or ""
                    )
                )
                row_data[row] = item

        def selected_user():
            selected = table.selection()
            if not selected:
                messagebox.showwarning(
                    "Select Account", "Please select an account first.",
                    parent=window
                )
                return None
            return row_data.get(selected[0])

        def user_form(existing=None):
            form = tk.Toplevel(window)
            form.title("Edit Account" if existing else "Add Account")
            form.geometry("470x610")
            form.resizable(False, False)
            form.configure(bg=BG)
            form.transient(window)
            form.grab_set()

            tk.Label(
                form, text=("Edit " if existing else "Add ") + role.title(),
                font=("Arial", 18, "bold"), bg=BG, fg=NAVY
            ).pack(pady=(20, 12))

            fields = {}
            labels = ["Full Name", "Username", "Phone", "Email", "Address"]
            for label in labels:
                tk.Label(
                    form, text=label, bg=BG, fg=TEXT,
                    font=("Arial", 9, "bold")
                ).pack(anchor="w", padx=35, pady=(7, 3))
                entry = tk.Entry(form, font=("Arial", 11), relief="solid", bd=1)
                entry.pack(fill="x", padx=35, ipady=6)
                fields[label] = entry
                if existing:
                    key = {
                        "Full Name": "full_name", "Username": "username",
                        "Phone": "phone", "Email": "email", "Address": "address"
                    }[label]
                    entry.insert(0, existing.get(key) or "")

            password_entry = None
            if not existing:
                tk.Label(
                    form, text="Temporary Password (minimum 8 characters)",
                    bg=BG, fg=TEXT, font=("Arial", 9, "bold")
                ).pack(anchor="w", padx=35, pady=(7, 3))
                password_entry = tk.Entry(
                    form, font=("Arial", 11), show="*", relief="solid", bd=1
                )
                password_entry.pack(fill="x", padx=35, ipady=6)

            def save():
                name = fields["Full Name"].get().strip()
                uname = fields["Username"].get().strip()
                phone = fields["Phone"].get().strip()
                email = fields["Email"].get().strip()
                address = fields["Address"].get().strip()

                if not all([name, uname, phone, email, address]):
                    messagebox.showwarning(
                        "Missing Details", "Please complete all fields.",
                        parent=form
                    )
                    return
                if "@" not in email or "." not in email:
                    messagebox.showwarning(
                        "Invalid Email", "Enter a valid email address.",
                        parent=form
                    )
                    return

                if existing:
                    changed = db_change(
                        """
                        UPDATE user
                        SET full_name=%s, username=%s, phone=%s,
                            email=%s, address=%s
                        WHERE id=%s AND role=%s
                        """,
                        (name, uname, phone, email, address,
                         existing["id"], role)
                    )
                else:
                    password = password_entry.get()
                    if len(password) < 8:
                        messagebox.showwarning(
                            "Password", "Password must have at least 8 characters.",
                            parent=form
                        )
                        return
                    salt = secrets.token_hex(16)
                    password_hash = hash_password(password, salt)
                    changed = db_change(
                        """
                        INSERT INTO user
                        (username, password_hash, salt, role,
                         full_name, address, phone, email)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (uname, password_hash, salt, role,
                         name, address, phone, email)
                    )

                if changed is not None:
                    messagebox.showinfo(
                        "Saved", "Account information saved successfully.",
                        parent=form
                    )
                    form.destroy()
                    load_rows()

            make_button(
                form, "SAVE ACCOUNT", save, GREEN
            ).pack(fill="x", padx=35, pady=22)

        def delete_user():
            item = selected_user()
            if not item:
                return
            if not messagebox.askyesno(
                "Confirm Removal",
                f'Remove {item["full_name"] or item["username"]}?\n\n'
                "This may be blocked if the account is linked to booking records.",
                parent=window
            ):
                return
            changed = db_change(
                "DELETE FROM user WHERE id=%s AND role=%s",
                (item["id"], role)
            )
            if changed:
                messagebox.showinfo(
                    "Removed", "Account removed successfully.", parent=window
                )
            load_rows()

        search_var.trace_add("write", lambda *_: load_rows())
        make_button(
            toolbar, "＋ ADD ACCOUNT", lambda: user_form(), GREEN
        ).pack(side="right", padx=4)
        make_button(
            toolbar, "EDIT SELECTED", lambda: (
                user_form(selected_user()) if selected_user() else None
            )
        ).pack(side="right", padx=4)
        make_button(
            toolbar, "REMOVE SELECTED", delete_user, RED
        ).pack(side="right", padx=4)
        load_rows()

    # ---------------- BOOKING MANAGEMENT ----------------

    def booking_management_page():
        clear_page()
        page_heading(
            "Booking Management",
            "View all customer bookings, assign drivers and update trip status."
        )

        toolbar = tk.Frame(content, bg=BG)
        toolbar.pack(fill="x", pady=(0, 10))

        filter_var = tk.StringVar(value="All")
        tk.Label(
            toolbar, text="Filter by status:", bg=BG, fg=TEXT,
            font=("Arial", 9, "bold")
        ).pack(side="left", padx=(0, 8))
        status_filter = ttk.Combobox(
            toolbar, textvariable=filter_var,
            values=("All", "Pending", "Accepted", "In Progress",
                    "Completed", "Cancelled"),
            state="readonly", width=16
        )
        status_filter.pack(side="left")

        table_card = card(content)
        table_card.pack(fill="both", expand=True)
        table = make_table(
            table_card,
            ("ID", "Customer", "Driver", "Pickup", "Destination",
             "Date", "Time", "Fare", "Status"),
            (55, 130, 130, 140, 140, 95, 80, 90, 100),
            13
        )
        booking_rows = {}

        def load_bookings():
            for row in table.get_children():
                table.delete(row)
            booking_rows.clear()
            for item in get_all_bookings():
                if filter_var.get() != "All" and item["status"] != filter_var.get():
                    continue
                row = table.insert(
                    "", "end",
                    values=(
                        item["booking_id"], item["customer_name"] or "Unknown",
                        item["driver_name"] or "Not assigned",
                        item["pickup_location"], item["dropoff_location"],
                        item["travel_date"], str(item["travel_time"]),
                        f'NPR {float(item["estimated_fare"] or 0):,.0f}',
                        item["status"]
                    )
                )
                booking_rows[row] = item

        def selected_booking():
            selected = table.selection()
            if not selected:
                messagebox.showwarning(
                    "Select Booking", "Please select a booking first.",
                    parent=window
                )
                return None
            return booking_rows.get(selected[0])

        def assign_driver():
            item = selected_booking()
            if not item:
                return
            if item["status"] in ("Completed", "Cancelled"):
                messagebox.showwarning(
                    "Cannot Assign", "Completed or cancelled bookings cannot be assigned.",
                    parent=window
                )
                return

            drivers = db_fetch(
                """
                SELECT id, full_name, username
                FROM user WHERE role='driver'
                ORDER BY full_name
                """
            )
            if not drivers:
                messagebox.showwarning(
                    "No Drivers", "Please add a driver account first.", parent=window
                )
                return

            dialog = tk.Toplevel(window)
            dialog.title("Assign Driver")
            dialog.geometry("430x230")
            dialog.resizable(False, False)
            dialog.configure(bg=BG)
            dialog.transient(window)
            dialog.grab_set()

            tk.Label(
                dialog, text=f'Assign Driver to Booking #{item["booking_id"]}',
                font=("Arial", 13, "bold"), bg=BG, fg=NAVY
            ).pack(pady=(25, 15))

            options = {
                f'{driver["full_name"] or driver["username"]} (ID: {driver["id"]})':
                driver["id"] for driver in drivers
            }
            names = list(options.keys())
            current_name = next(
                (name for name, driver_id in options.items()
                 if driver_id == item["driver_id"]), names[0]
            )
            choice = tk.StringVar(value=current_name)
            ttk.Combobox(
                dialog, textvariable=choice, values=names,
                state="readonly", width=42
            ).pack(pady=8)

            def save_assignment():
                driver_id = options.get(choice.get())
                changed = db_change(
                    """
                    UPDATE booking SET driver_id=%s
                    WHERE booking_id=%s
                    AND status NOT IN ('Completed', 'Cancelled')
                    """,
                    (driver_id, item["booking_id"])
                )
                if changed is not None:
                    messagebox.showinfo(
                        "Driver Assigned",
                        "Driver assignment saved. The booking remains in its current status.",
                        parent=dialog
                    )
                    dialog.destroy()
                    load_bookings()

            make_button(dialog, "CONFIRM ASSIGNMENT", save_assignment, GREEN).pack(pady=15)

        def update_status():
            item = selected_booking()
            if not item:
                return

            dialog = tk.Toplevel(window)
            dialog.title("Update Booking Status")
            dialog.geometry("400x220")
            dialog.resizable(False, False)
            dialog.configure(bg=BG)
            dialog.transient(window)
            dialog.grab_set()

            tk.Label(
                dialog, text=f'Booking #{item["booking_id"]}',
                font=("Arial", 14, "bold"), bg=BG, fg=NAVY
            ).pack(pady=(25, 12))
            choice = tk.StringVar(value=item["status"])
            ttk.Combobox(
                dialog, textvariable=choice,
                values=("Pending", "Accepted", "In Progress",
                        "Completed", "Cancelled"),
                state="readonly", width=25
            ).pack(pady=8)

            def save_status():
                new_status = choice.get()
                if new_status in ("Accepted", "In Progress", "Completed") and not item["driver_id"]:
                    messagebox.showwarning(
                        "Driver Required",
                        "Assign a driver before setting this booking to an active or completed status.",
                        parent=dialog
                    )
                    return
                if not messagebox.askyesno(
                    "Confirm Status",
                    f"Change booking status from {item['status']} to {new_status}?",
                    parent=dialog
                ):
                    return
                changed = db_change(
                    "UPDATE booking SET status=%s WHERE booking_id=%s",
                    (new_status, item["booking_id"])
                )
                if changed is not None:
                    dialog.destroy()
                    load_bookings()

            make_button(dialog, "SAVE STATUS", save_status, GREEN).pack(pady=15)

        actions = tk.Frame(content, bg=BG)
        actions.pack(fill="x", pady=10)
        make_button(
            actions, "ASSIGN / REASSIGN DRIVER", assign_driver
        ).pack(side="left", padx=(0, 8))
        make_button(
            actions, "UPDATE BOOKING STATUS", update_status, GREEN
        ).pack(side="left", padx=8)
        make_button(
            actions, "REFRESH", load_bookings, NAVY
        ).pack(side="right")
        status_filter.bind("<<ComboboxSelected>>", lambda event: load_bookings())
        load_bookings()

    # ---------------- RATINGS ----------------

    def ratings_page():
        clear_page()
        page_heading(
            "Ratings & Reviews",
            "Read feedback submitted by customers after completed trips."
        )
        panel = card(content, "Customer Feedback")
        panel.pack(fill="both", expand=True)
        table = make_table(
            panel,
            ("Rating ID", "Booking", "Customer", "Driver", "Stars", "Feedback"),
            (80, 80, 145, 145, 70, 360),
            15
        )
        rows = db_fetch(
            """
            SELECT r.rating_id, r.booking_id, r.rating, r.feedback,
                   c.full_name AS customer_name,
                   d.full_name AS driver_name
            FROM driver_rating r
            LEFT JOIN user c ON r.customer_id = c.id
            LEFT JOIN user d ON r.driver_id = d.id
            ORDER BY r.id DESC
            """
        )
        for item in rows:
            table.insert(
                "", "end",
                values=(
                    item.get("rating_id", ""), item["booking_id"],
                    item["customer_name"] or "Unknown",
                    item["driver_name"] or "Unknown",
                    str(item["rating"]) + "/5",
                    item.get("feedback") or "No written feedback"
                )
            )

    # ---------------- REPORTS ----------------

    def reports_page():
        clear_page()
        page_heading(
            "Reports & Statistics",
            "A summary of booking activity and completed trip fares."
        )

        bookings = get_all_bookings()
        status_counts = {}
        for item in bookings:
            status_counts[item["status"]] = status_counts.get(item["status"], 0) + 1

        completed = [item for item in bookings if item["status"] == "Completed"]
        total_fares = sum(float(item["estimated_fare"] or 0) for item in completed)
        total_discounts = sum(float(item["discount_amount"] or 0) for item in completed)
        net_fares = total_fares - total_discounts

        summary = card(content, "Overall Summary")
        summary.pack(fill="x", pady=(0, 14))

        for label, value in [
            ("Total bookings", len(bookings)),
            ("Pending", status_counts.get("Pending", 0)),
            ("Accepted", status_counts.get("Accepted", 0)),
            ("In Progress", status_counts.get("In Progress", 0)),
            ("Completed", status_counts.get("Completed", 0)),
            ("Cancelled", status_counts.get("Cancelled", 0)),
            ("Completed trip fares before discounts", f"NPR {total_fares:,.2f}"),
            ("Discounts applied to completed trips", f"NPR {total_discounts:,.2f}"),
            ("Completed trip fares after discounts", f"NPR {net_fares:,.2f}")
        ]:
            line = tk.Frame(summary, bg=WHITE)
            line.pack(fill="x", padx=18, pady=5)
            tk.Label(
                line, text=label, bg=WHITE, fg=GREY,
                font=("Arial", 10)
            ).pack(side="left")
            tk.Label(
                line, text=str(value), bg=WHITE, fg=NAVY,
                font=("Arial", 10, "bold")
            ).pack(side="right")

        month_card = card(content, "Bookings by Month")
        month_card.pack(fill="both", expand=True)
        monthly = {}
        for item in bookings:
            try:
                key = item["travel_date"].strftime("%Y-%m")
            except Exception:
                key = str(item["travel_date"])[:7]
            monthly[key] = monthly.get(key, 0) + 1

        month_table = make_table(
            month_card, ("Month", "Number of Bookings"), (200, 200), 7
        )
        for month, count in sorted(monthly.items(), reverse=True):
            month_table.insert("", "end", values=(month, count))

        tk.Label(
            content,
            text="Note: Fare totals use the booking estimated_fare less discount_amount for completed trips; they are not a separate verified payment record.",
            bg=BG, fg=GREY, font=("Arial", 8), wraplength=1050, justify="left"
        ).pack(anchor="w", pady=(8, 0))

    # ---------------- ADMIN PROFILE ----------------

    def profile_page():
        clear_page()
        page_heading(
            "Admin Profile",
            "View and update your administrator contact information."
        )
        current = get_admin()
        if not current:
            messagebox.showerror(
                "Profile Error", "Could not load administrator profile.",
                parent=window
            )
            return

        panel = card(content, "Personal Information")
        panel.pack(fill="x")

        fields = {}
        for label, key in [
            ("Full Name", "full_name"),
            ("Phone", "phone"),
            ("Email", "email"),
            ("Address", "address")
        ]:
            tk.Label(
                panel, text=label, bg=WHITE, fg=TEXT,
                font=("Arial", 9, "bold")
            ).pack(anchor="w", padx=18, pady=(9, 3))
            entry = tk.Entry(panel, font=("Arial", 11), relief="solid", bd=1)
            entry.pack(fill="x", padx=18, ipady=6)
            entry.insert(0, current.get(key) or "")
            fields[key] = entry

        tk.Label(
            panel, text=f'Username: {current["username"]}    |    Role: ADMIN',
            bg=WHITE, fg=GREY, font=("Arial", 9)
        ).pack(anchor="w", padx=18, pady=14)

        def save_profile():
            name = fields["full_name"].get().strip()
            phone = fields["phone"].get().strip()
            email = fields["email"].get().strip()
            address = fields["address"].get().strip()
            if not all([name, phone, email, address]):
                messagebox.showwarning(
                    "Missing Details", "Please complete all fields.",
                    parent=window
                )
                return
            if "@" not in email or "." not in email:
                messagebox.showwarning(
                    "Invalid Email", "Enter a valid email address.",
                    parent=window
                )
                return
            changed = db_change(
                """
                UPDATE user SET full_name=%s, phone=%s, email=%s, address=%s
                WHERE id=%s AND role='admin'
                """,
                (name, phone, email, address, user_id)
            )
            if changed is not None:
                messagebox.showinfo(
                    "Profile Saved", "Your profile has been updated.",
                    parent=window
                )
                topbar.winfo_children()[-1].configure(
                    text=f"Administrator: {name}"
                )

        make_button(panel, "SAVE PROFILE", save_profile, GREEN).pack(
            anchor="w", padx=18, pady=18
        )

    # ---------------- NAVIGATION ----------------

    def navigate(label, function):
        nonlocal current_page
        current_page = function
        top_title.configure(text=label)
        for name, button in nav_buttons.items():
            button.configure(bg=BLUE if name == label else NAVY)
        function()

    def add_nav(label, function):
        button = tk.Button(
            sidebar, text=label, command=lambda: navigate(label, function),
            font=("Arial", 10, "bold"), bg=NAVY, fg=WHITE,
            activebackground=BLUE, activeforeground=WHITE,
            relief="flat", anchor="w", padx=18, pady=12, cursor="hand2"
        )
        button.pack(fill="x", padx=9, pady=2)
        nav_buttons[label] = button

    add_nav("🏠  Dashboard", dashboard_page)
    add_nav("👥  Customers", lambda: user_management_page("customer"))
    add_nav("🚗  Drivers", lambda: user_management_page("driver"))
    add_nav("📋  All Bookings", booking_management_page)
    add_nav("⭐  Ratings & Reviews", ratings_page)
    add_nav("📊  Reports", reports_page)
    add_nav("👤  Admin Profile", profile_page)

    def logout():
        if messagebox.askyesno(
            "Logout", "Are you sure you want to logout?", parent=window
        ):
            window.destroy()
            root.deiconify()

    tk.Button(
        sidebar, text="🚪  Logout", command=logout,
        font=("Arial", 10, "bold"), bg="#A92D35", fg=WHITE,
        activebackground=RED, activeforeground=WHITE,
        relief="flat", anchor="w", padx=18, pady=12, cursor="hand2"
    ).pack(side="bottom", fill="x", padx=9, pady=18)

    window.protocol("WM_DELETE_WINDOW", logout)
    navigate("🏠  Dashboard", dashboard_page)
