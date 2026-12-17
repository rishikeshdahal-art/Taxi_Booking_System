
"""
YatraSathi - Admin Dashboard
Class-based OOP version using Tkinter and MySQL.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import secrets

from database import connect_db


class AdminDashboard:

    def __init__(self, root, user_id, username):

        self.root = root
        self.user_id = user_id
        self.username = username

        # Colours
        self.NAVY = "#142D4E"
        self.DARK = "#102C4D"
        self.BLUE = "#176BCB"
        self.BLUE_HOVER = "#1255A3"
        self.LIGHT_BLUE = "#EAF4FF"
        self.BG = "#F3F7FC"
        self.WHITE = "#FFFFFF"
        self.TEXT = "#26384A"
        self.GREY = "#718096"
        self.GREEN = "#15966B"
        self.RED = "#D94B4B"
        self.ORANGE = "#D99124"
        self.BORDER = "#D8E5F2"

        # Main window
        self.window = tk.Toplevel(root)
        self.window.title("YatraSathi | Admin Dashboard")
        self.window.geometry("1400x850")
        self.window.minsize(1100, 700)
        self.window.configure(bg=self.BG)

        self.nav_buttons = {}

        # Check database structure
        self.user_columns = self.table_columns("user")
        self.booking_columns = self.table_columns("booking")

        self.has_ratings_table = bool(
            self.db_fetch("SHOW TABLES LIKE 'driver_rating'")
        )

        self.check_database()

        if not self.window.winfo_exists():
            return

        # Check admin account
        admin_rows = self.db_fetch(
            """
            SELECT id, username, full_name, address, phone, email, role
            FROM `user`
            WHERE id = %s AND role = 'admin'
            """,
            (self.user_id,),
            dictionary=True
        )

        if not admin_rows:

            messagebox.showerror(
                "Access Denied",
                "This account does not have the admin role.",
                parent=self.window
            )

            self.window.destroy()
            self.root.deiconify()
            return

        self.admin = admin_rows[0]

        # Create dashboard
        self.create_layout()
        self.create_style()
        self.create_navigation()

        self.navigate("🏠  Dashboard", self.dashboard_page)

        self.window.protocol("WM_DELETE_WINDOW", self.logout)

    # ==========================================
    # DATABASE METHODS
    # ==========================================

    def db_fetch(self, sql, values=(), dictionary=True):

        connection = connect_db()

        if connection is None:

            messagebox.showerror(
                "Database Error",
                "Could not connect to MySQL.",
                parent=self.window
            )

            return []

        cursor = None

        try:

            if dictionary:
                cursor = connection.cursor(dictionary=True)
            else:
                cursor = connection.cursor()

            cursor.execute(sql, values)

            return cursor.fetchall()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

            return []

        finally:

            if cursor:
                cursor.close()

            connection.close()

    def db_update(self, sql, values=()):

        connection = connect_db()

        if connection is None:

            messagebox.showerror(
                "Database Error",
                "Could not connect to MySQL.",
                parent=self.window
            )

            return None

        cursor = None

        try:

            cursor = connection.cursor()
            cursor.execute(sql, values)

            connection.commit()

            return cursor.rowcount

        except Exception as error:

            connection.rollback()

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

            return None

        finally:

            if cursor:
                cursor.close()

            connection.close()

    def table_columns(self, table_name):

        rows = self.db_fetch(
            f"SHOW COLUMNS FROM `{table_name}`"
        )

        return {
            row["Field"]
            for row in rows
        }

    def check_database(self):

        required_user = {
            "id", "username", "password_hash", "salt", "role",
            "full_name", "address", "phone", "email"
        }

        required_booking = {
            "booking_id", "customer_id", "pickup_location",
            "dropoff_location", "travel_date", "travel_time",
            "status", "driver_id"
        }

        missing_user = required_user - self.user_columns
        missing_booking = required_booking - self.booking_columns

        if missing_user:

            messagebox.showerror(
                "Database Structure",
                "The user table is missing these columns:\n"
                + ", ".join(sorted(missing_user)),
                parent=self.window
            )

            self.window.destroy()
            return

        if missing_booking:

            messagebox.showerror(
                "Database Structure",
                "The booking table is missing these columns:\n"
                + ", ".join(sorted(missing_booking)),
                parent=self.window
            )

            self.window.destroy()

    def hash_password(self, password, salt):

        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        ).hex()

    def get_users(self, role=None):

        if role:

            return self.db_fetch(
                """
                SELECT id, username, full_name, phone,
                       email, address, role
                FROM `user`
                WHERE role = %s
                ORDER BY id DESC
                """,
                (role,)
            )

        return self.db_fetch(
            """
            SELECT id, username, full_name, phone,
                   email, address, role
            FROM `user`
            WHERE role IN ('customer', 'driver')
            ORDER BY id DESC
            """
        )

    def get_bookings(self):

        optional_columns = []

        for column in (
            "estimated_fare",
            "discount_amount",
            "vehicle_type"
        ):

            if column in self.booking_columns:
                optional_columns.append(f"b.`{column}`")
            else:
                optional_columns.append(f"NULL AS `{column}`")

        sql = f"""
            SELECT
                b.booking_id,
                b.customer_id,
                b.driver_id,
                b.pickup_location,
                b.dropoff_location,
                b.travel_date,
                b.travel_time,
                b.status,
                {optional_columns[0]},
                {optional_columns[1]},
                {optional_columns[2]},
                c.full_name AS customer_name,
                d.full_name AS driver_name

            FROM booking b

            LEFT JOIN `user` c
                ON b.customer_id = c.id

            LEFT JOIN `user` d
                ON b.driver_id = d.id

            ORDER BY b.booking_id DESC
        """

        return self.db_fetch(sql)

    def money(self, value):

        try:
            return "NPR {:,.2f}".format(float(value or 0))

        except (TypeError, ValueError):
            return "NPR 0.00"

    # ==========================================
    # MAIN WINDOW LAYOUT
    # ==========================================

    def create_layout(self):

        self.sidebar = tk.Frame(
            self.window,
            bg=self.NAVY,
            width=245
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="🚕 YatraSathi",
            bg=self.NAVY,
            fg=self.WHITE,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w", padx=20, pady=(25, 3))

        tk.Label(
            self.sidebar,
            text="ADMINISTRATION PANEL",
            bg=self.NAVY,
            fg="#AFC9E8",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=22, pady=(0, 24))

        tk.Frame(
            self.sidebar,
            bg="#315071",
            height=1
        ).pack(fill="x", padx=15, pady=(0, 15))

        self.main = tk.Frame(
            self.window,
            bg=self.BG
        )

        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.topbar = tk.Frame(
            self.main,
            bg=self.WHITE,
            height=68
        )

        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)

        self.title_label = tk.Label(
            self.topbar,
            text="Dashboard Overview",
            bg=self.WHITE,
            fg=self.DARK,
            font=("Segoe UI", 17, "bold")
        )

        self.title_label.pack(side="left", padx=28)

        self.welcome_label = tk.Label(
            self.topbar,
            text="Welcome, " + str(
                self.admin.get("full_name") or self.username
            ),
            bg=self.WHITE,
            fg=self.GREY,
            font=("Segoe UI", 10, "bold")
        )

        self.welcome_label.pack(side="right", padx=25)

        self.content = tk.Frame(
            self.main,
            bg=self.BG
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

    # ==========================================
    # COMMON DESIGN METHODS
    # ==========================================

    def create_style(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background=self.WHITE,
            foreground=self.TEXT,
            fieldbackground=self.WHITE,
            rowheight=30,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Treeview.Heading",
            background=self.NAVY,
            foreground=self.WHITE,
            font=("Segoe UI", 9, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#D7E9FC")],
            foreground=[("selected", self.DARK)]
        )

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):

        tk.Label(
            self.content,
            text=title,
            bg=self.BG,
            fg=self.DARK,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w")

        tk.Label(
            self.content,
            text=subtitle,
            bg=self.BG,
            fg=self.GREY,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(4, 16))

    def make_card(self, parent, title=None):

        frame = tk.Frame(
            parent,
            bg=self.WHITE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        if title:

            tk.Label(
                frame,
                text=title,
                bg=self.WHITE,
                fg=self.NAVY,
                font=("Segoe UI", 11, "bold")
            ).pack(anchor="w", padx=16, pady=(13, 5))

        return frame

    def make_button(self, parent, text, command, colour=None):

        if colour is None:
            colour = self.BLUE

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=colour,
            fg=self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            padx=13,
            pady=8,
            cursor="hand2"
        )

    def make_table(self, parent, columns, widths=None, height=12):

        holder = tk.Frame(
            parent,
            bg=self.WHITE
        )

        holder.pack(
            fill="both",
            expand=True,
            padx=13,
            pady=12
        )

        table = ttk.Treeview(
            holder,
            columns=columns,
            show="headings",
            height=height
        )

        for index, column in enumerate(columns):

            table.heading(column, text=column)

            table.column(
                column,
                width=widths[index] if widths else 120,
                minwidth=65,
                anchor="center"
            )

        ybar = ttk.Scrollbar(
            holder,
            orient="vertical",
            command=table.yview
        )

        xbar = ttk.Scrollbar(
            holder,
            orient="horizontal",
            command=table.xview
        )

        table.configure(
            yscrollcommand=ybar.set,
            xscrollcommand=xbar.set
        )

        table.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")

        holder.grid_rowconfigure(0, weight=1)
        holder.grid_columnconfigure(0, weight=1)

        return table

    # ==========================================
    # DASHBOARD PAGE
    # ==========================================

    def dashboard_page(self):

        self.clear_content()

        self.heading(
            "Dashboard Overview",
            "A quick view of YatraSathi customers, drivers and trip activity."
        )

        users = self.get_users()
        bookings = self.get_bookings()

        customer_count = sum(
            1 for row in users
            if row["role"] == "customer"
        )

        driver_count = sum(
            1 for row in users
            if row["role"] == "driver"
        )

        pending_count = sum(
            1 for row in bookings
            if row["status"] == "Pending"
        )

        completed_count = sum(
            1 for row in bookings
            if row["status"] == "Completed"
        )

        cancelled_count = sum(
            1 for row in bookings
            if row["status"] == "Cancelled"
        )

        revenue = sum(
            float(row.get("estimated_fare") or 0)
            - float(row.get("discount_amount") or 0)
            for row in bookings
            if row["status"] == "Completed"
        )

        stats = [
            ("TOTAL CUSTOMERS", customer_count, self.BLUE),
            ("TOTAL DRIVERS", driver_count, self.GREEN),
            ("TOTAL BOOKINGS", len(bookings), self.ORANGE),
            ("PENDING BOOKINGS", pending_count, self.RED),
            ("COMPLETED TRIPS", completed_count, self.GREEN),
            ("CANCELLED TRIPS", cancelled_count, self.GREY)
        ]

        stats_frame = tk.Frame(
            self.content,
            bg=self.BG
        )

        stats_frame.pack(fill="x")

        for index, (label, value, colour) in enumerate(stats):

            box = tk.Frame(
                stats_frame,
                bg=self.WHITE,
                highlightbackground=self.BORDER,
                highlightthickness=1
            )

            box.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=5,
                pady=5
            )

            tk.Label(
                box,
                text=label,
                bg=self.WHITE,
                fg=self.GREY,
                font=("Segoe UI", 8, "bold")
            ).pack(anchor="w", padx=15, pady=(13, 4))

            tk.Label(
                box,
                text=str(value),
                bg=self.WHITE,
                fg=colour,
                font=("Segoe UI", 20, "bold")
            ).pack(anchor="w", padx=15, pady=(0, 12))

        for column in range(3):
            stats_frame.grid_columnconfigure(column, weight=1)

        revenue_bar = tk.Frame(
            self.content,
            bg=self.WHITE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        revenue_bar.pack(
            fill="x",
            padx=5,
            pady=(12, 10)
        )

        tk.Label(
            revenue_bar,
            text="COMPLETED TRIP FARES (AFTER DISCOUNTS)",
            bg=self.WHITE,
            fg=self.GREY,
            font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=16, pady=13)

        tk.Label(
            revenue_bar,
            text=self.money(revenue),
            bg=self.WHITE,
            fg=self.GREEN,
            font=("Segoe UI", 17, "bold")
        ).pack(side="right", padx=16)

        recent = self.make_card(
            self.content,
            "Recent Bookings"
        )

        recent.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=(4, 0)
        )

        table = self.make_table(
            recent,
            (
                "Booking ID", "Customer", "Driver", "Pickup",
                "Destination", "Date", "Fare", "Status"
            ),
            (75, 120, 120, 130, 130, 95, 105, 95),
            7
        )

        for row in bookings[:10]:

            table.insert(
                "",
                "end",
                values=(
                    row["booking_id"],
                    row.get("customer_name") or "Unknown",
                    row.get("driver_name") or "Not assigned",
                    row["pickup_location"],
                    row["dropoff_location"],
                    row["travel_date"],
                    self.money(row.get("estimated_fare")),
                    row["status"]
                )
            )

    # ==========================================
    # CUSTOMER AND DRIVER MANAGEMENT
    # ==========================================

    def user_management_page(self, role):

        self.clear_content()

        if role == "customer":
            page_title = "Customer Management"
        else:
            page_title = "Driver Management"

        self.heading(
            page_title,
            f"Search, add, edit and remove {role} accounts."
        )

        toolbar = tk.Frame(
            self.content,
            bg=self.BG
        )

        toolbar.pack(fill="x", pady=(0, 10))

        tk.Label(
            toolbar,
            text="Search name, username, phone or email:",
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 8))

        search_var = tk.StringVar()

        search_entry = tk.Entry(
            toolbar,
            textvariable=search_var,
            width=27,
            font=("Segoe UI", 10)
        )

        search_entry.pack(side="left", ipady=5)

        panel = self.make_card(self.content)
        panel.pack(fill="both", expand=True)

        table = self.make_table(
            panel,
            ("ID", "Full Name", "Username", "Phone", "Email", "Address"),
            (55, 155, 120, 115, 180, 220),
            14
        )

        row_lookup = {}

        def load_rows(*args):

            for item_id in table.get_children():
                table.delete(item_id)

            row_lookup.clear()

            term = search_var.get().strip().lower()

            for item in self.get_users(role):

                search_text = " ".join(
                    str(item.get(key) or "")
                    for key in (
                        "full_name", "username", "phone",
                        "email", "address"
                    )
                )

                if term and term not in search_text.lower():
                    continue

                row_id = table.insert(
                    "",
                    "end",
                    values=(
                        item["id"],
                        item.get("full_name") or "",
                        item["username"],
                        item.get("phone") or "",
                        item.get("email") or "",
                        item.get("address") or ""
                    )
                )

                row_lookup[row_id] = item

        def selected_item():

            selection = table.selection()

            if not selection:

                messagebox.showwarning(
                    "Select Account",
                    "Please select an account first.",
                    parent=self.window
                )

                return None

            return row_lookup.get(selection[0])

        def account_form(existing=None):

            form = tk.Toplevel(self.window)

            form.title(
                "Edit Account" if existing else "Add Account"
            )

            form.geometry("470x650")
            form.resizable(False, False)
            form.configure(bg=self.BG)
            form.transient(self.window)
            form.grab_set()

            tk.Label(
                form,
                text=("Edit " if existing else "Add ") + role.title(),
                bg=self.BG,
                fg=self.NAVY,
                font=("Segoe UI", 18, "bold")
            ).pack(pady=(20, 12))

            field_widgets = {}

            field_specs = [
                ("Full Name", "full_name"),
                ("Username", "username"),
                ("Phone", "phone"),
                ("Email", "email"),
                ("Address", "address")
            ]

            for label, key in field_specs:

                tk.Label(
                    form,
                    text=label,
                    bg=self.BG,
                    fg=self.TEXT,
                    font=("Segoe UI", 9, "bold")
                ).pack(anchor="w", padx=35, pady=(8, 3))

                entry = tk.Entry(
                    form,
                    font=("Segoe UI", 11),
                    relief="solid",
                    bd=1
                )

                entry.pack(
                    fill="x",
                    padx=35,
                    ipady=6
                )

                if existing:
                    entry.insert(0, existing.get(key) or "")

                field_widgets[key] = entry

            password_widget = None

            if not existing:

                tk.Label(
                    form,
                    text="Temporary Password (minimum 8 characters)",
                    bg=self.BG,
                    fg=self.TEXT,
                    font=("Segoe UI", 9, "bold")
                ).pack(anchor="w", padx=35, pady=(8, 3))

                password_widget = tk.Entry(
                    form,
                    show="*",
                    font=("Segoe UI", 11),
                    relief="solid",
                    bd=1
                )

                password_widget.pack(
                    fill="x",
                    padx=35,
                    ipady=6
                )

            def save_account():

                values = {
                    key: widget.get().strip()
                    for key, widget in field_widgets.items()
                }

                if not all(values.values()):

                    messagebox.showwarning(
                        "Missing Details",
                        "Please complete every field.",
                        parent=form
                    )

                    return

                if "@" not in values["email"] or "." not in values["email"]:

                    messagebox.showwarning(
                        "Invalid Email",
                        "Enter a valid email address.",
                        parent=form
                    )

                    return

                if existing:

                    result = self.db_update(
                        """
                        UPDATE `user`
                        SET full_name=%s,
                            username=%s,
                            phone=%s,
                            email=%s,
                            address=%s
                        WHERE id=%s AND role=%s
                        """,
                        (
                            values["full_name"],
                            values["username"],
                            values["phone"],
                            values["email"],
                            values["address"],
                            existing["id"],
                            role
                        )
                    )

                else:

                    password = password_widget.get()

                    if len(password) < 8:

                        messagebox.showwarning(
                            "Password",
                            "Password must contain at least 8 characters.",
                            parent=form
                        )

                        return

                    salt = secrets.token_hex(16)

                    password_hash = self.hash_password(
                        password,
                        salt
                    )

                    result = self.db_update(
                        """
                        INSERT INTO `user`
                        (
                            username, password_hash, salt, role,
                            full_name, address, phone, email
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            values["username"],
                            password_hash,
                            salt,
                            role,
                            values["full_name"],
                            values["address"],
                            values["phone"],
                            values["email"]
                        )
                    )

                if result is not None:

                    messagebox.showinfo(
                        "Saved",
                        "Account details saved successfully.",
                        parent=form
                    )

                    form.destroy()
                    load_rows()

            self.make_button(
                form,
                "SAVE ACCOUNT",
                save_account,
                self.GREEN
            ).pack(fill="x", padx=35, pady=22)

        def edit_selected():

            item = selected_item()

            if item:
                account_form(item)

        def delete_selected():

            item = selected_item()

            if not item:
                return

            display_name = (
                item.get("full_name") or item["username"]
            )

            answer = messagebox.askyesno(
                "Confirm Removal",
                f"Remove {display_name}?\n\n"
                "MySQL may prevent deletion if this account is linked to bookings.",
                parent=self.window
            )

            if not answer:
                return

            result = self.db_update(
                "DELETE FROM `user` WHERE id=%s AND role=%s",
                (item["id"], role)
            )

            if result and result > 0:

                messagebox.showinfo(
                    "Removed",
                    "Account removed successfully.",
                    parent=self.window
                )

            load_rows()

        self.make_button(
            toolbar,
            "＋ ADD ACCOUNT",
            lambda: account_form(),
            self.GREEN
        ).pack(side="right", padx=3)

        self.make_button(
            toolbar,
            "EDIT SELECTED",
            edit_selected
        ).pack(side="right", padx=3)

        self.make_button(
            toolbar,
            "REMOVE SELECTED",
            delete_selected,
            self.RED
        ).pack(side="right", padx=3)

        search_var.trace_add("write", load_rows)

        load_rows()

    # ==========================================
    # BOOKING MANAGEMENT
    # ==========================================

    def booking_page(self):

        self.clear_content()

        self.heading(
            "All Bookings",
            "View every booking, assign or change drivers and update trip status."
        )

        toolbar = tk.Frame(
            self.content,
            bg=self.BG
        )

        toolbar.pack(fill="x", pady=(0, 10))

        tk.Label(
            toolbar,
            text="Booking status:",
            bg=self.BG,
            fg=self.TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 8))

        filter_var = tk.StringVar(value="All")

        filter_box = ttk.Combobox(
            toolbar,
            textvariable=filter_var,
            state="readonly",
            width=17,
            values=(
                "All", "Pending", "Accepted",
                "In Progress", "Completed", "Cancelled"
            )
        )

        filter_box.pack(side="left")

        panel = self.make_card(self.content)
        panel.pack(fill="both", expand=True)

        table = self.make_table(
            panel,
            (
                "ID", "Customer", "Driver", "Pickup",
                "Destination", "Date", "Time", "Fare", "Status"
            ),
            (55, 115, 115, 135, 135, 95, 75, 100, 95),
            14
        )

        row_lookup = {}

        def load_bookings(*args):

            for row_id in table.get_children():
                table.delete(row_id)

            row_lookup.clear()

            for item in self.get_bookings():

                if (
                    filter_var.get() != "All"
                    and item["status"] != filter_var.get()
                ):
                    continue

                row_id = table.insert(
                    "",
                    "end",
                    values=(
                        item["booking_id"],
                        item.get("customer_name") or "Unknown",
                        item.get("driver_name") or "Not assigned",
                        item["pickup_location"],
                        item["dropoff_location"],
                        item["travel_date"],
                        item["travel_time"],
                        self.money(item.get("estimated_fare")),
                        item["status"]
                    )
                )

                row_lookup[row_id] = item

        def selected_booking():

            selected = table.selection()

            if not selected:

                messagebox.showwarning(
                    "Select Booking",
                    "Please select a booking first.",
                    parent=self.window
                )

                return None

            return row_lookup.get(selected[0])

        def assign_driver():

            item = selected_booking()

            if not item:
                return

            if item["status"] in ("Completed", "Cancelled"):

                messagebox.showwarning(
                    "Cannot Assign",
                    "Completed or cancelled bookings cannot be assigned.",
                    parent=self.window
                )

                return

            drivers = self.db_fetch(
                """
                SELECT id, username, full_name
                FROM `user`
                WHERE role='driver'
                ORDER BY full_name
                """
            )

            if not drivers:

                messagebox.showwarning(
                    "No Drivers",
                    "Add a driver account first.",
                    parent=self.window
                )

                return

            dialog = tk.Toplevel(self.window)

            dialog.title("Assign Driver")
            dialog.geometry("440x245")
            dialog.resizable(False, False)
            dialog.configure(bg=self.BG)
            dialog.transient(self.window)
            dialog.grab_set()

            tk.Label(
                dialog,
                text=f"Assign driver to booking #{item['booking_id']}",
                bg=self.BG,
                fg=self.NAVY,
                font=("Segoe UI", 13, "bold")
            ).pack(pady=(25, 15))

            choices = {
                f"{driver.get('full_name') or driver['username']} "
                f"(ID {driver['id']})": driver["id"]
                for driver in drivers
            }

            selected_name = next(
                (
                    name for name, value in choices.items()
                    if value == item["driver_id"]
                ),
                list(choices.keys())[0]
            )

            choice = tk.StringVar(value=selected_name)

            ttk.Combobox(
                dialog,
                textvariable=choice,
                values=list(choices.keys()),
                state="readonly",
                width=42
            ).pack(pady=8)

            def save_assignment():

                driver_id = choices.get(choice.get())

                result = self.db_update(
                    """
                    UPDATE booking
                    SET driver_id=%s
                    WHERE booking_id=%s
                    AND status NOT IN ('Completed', 'Cancelled')
                    """,
                    (driver_id, item["booking_id"])
                )

                if result is not None:

                    messagebox.showinfo(
                        "Driver Assigned",
                        "Driver assignment has been saved.",
                        parent=dialog
                    )

                    dialog.destroy()
                    load_bookings()

            self.make_button(
                dialog,
                "CONFIRM ASSIGNMENT",
                save_assignment,
                self.GREEN
            ).pack(pady=18)

        def update_status():

            item = selected_booking()

            if not item:
                return

            dialog = tk.Toplevel(self.window)

            dialog.title("Update Booking Status")
            dialog.geometry("400x230")
            dialog.resizable(False, False)
            dialog.configure(bg=self.BG)
            dialog.transient(self.window)
            dialog.grab_set()

            tk.Label(
                dialog,
                text=f"Booking #{item['booking_id']}",
                bg=self.BG,
                fg=self.NAVY,
                font=("Segoe UI", 14, "bold")
            ).pack(pady=(25, 12))

            choice = tk.StringVar(value=item["status"])

            ttk.Combobox(
                dialog,
                textvariable=choice,
                state="readonly",
                width=25,
                values=(
                    "Pending", "Accepted", "In Progress",
                    "Completed", "Cancelled"
                )
            ).pack(pady=8)

            def save_status():

                new_status = choice.get()

                if (
                    new_status in ("Accepted", "In Progress", "Completed")
                    and not item["driver_id"]
                ):

                    messagebox.showwarning(
                        "Driver Required",
                        "Assign a driver before activating or completing this booking.",
                        parent=dialog
                    )

                    return

                answer = messagebox.askyesno(
                    "Confirm Status",
                    f"Change status from {item['status']} to {new_status}?",
                    parent=dialog
                )

                if not answer:
                    return

                # Save the completion time if the column exists.
                if (
                    new_status == "Completed"
                    and "completed_at" in self.booking_columns
                ):

                    result = self.db_update(
                        """
                        UPDATE booking
                        SET status=%s, completed_at=NOW()
                        WHERE booking_id=%s
                        """,
                        (new_status, item["booking_id"])
                    )

                else:

                    result = self.db_update(
                        """
                        UPDATE booking
                        SET status=%s
                        WHERE booking_id=%s
                        """,
                        (new_status, item["booking_id"])
                    )

                if result is not None:

                    dialog.destroy()
                    load_bookings()

            self.make_button(
                dialog,
                "SAVE STATUS",
                save_status,
                self.GREEN
            ).pack(pady=15)

        actions = tk.Frame(
            self.content,
            bg=self.BG
        )

        actions.pack(fill="x", pady=10)

        self.make_button(
            actions,
            "ASSIGN / REASSIGN DRIVER",
            assign_driver
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            actions,
            "UPDATE STATUS",
            update_status,
            self.GREEN
        ).pack(side="left", padx=8)

        self.make_button(
            actions,
            "REFRESH",
            load_bookings,
            self.NAVY
        ).pack(side="right")

        filter_box.bind(
            "<<ComboboxSelected>>",
            load_bookings
        )

        load_bookings()

    # ==========================================
    # RATINGS AND REVIEWS
    # ==========================================

    def ratings_page(self):

        self.clear_content()

        self.heading(
            "Ratings & Reviews",
            "Read customer feedback about completed trips."
        )

        panel = self.make_card(
            self.content,
            "Customer Feedback"
        )

        panel.pack(fill="both", expand=True)

        if not self.has_ratings_table:

            tk.Label(
                panel,
                text="The driver_rating table has not been created in this database yet.",
                bg=self.WHITE,
                fg=self.GREY,
                font=("Segoe UI", 11)
            ).pack(pady=35)

            return

        rating_columns = self.table_columns("driver_rating")

        rating_id = (
            "rating_id"
            if "rating_id" in rating_columns
            else "id" if "id" in rating_columns
            else None
        )

        if not {"booking_id", "rating"}.issubset(rating_columns):

            tk.Label(
                panel,
                text="The driver_rating table needs booking_id and rating columns to display ratings.",
                bg=self.WHITE,
                fg=self.GREY,
                font=("Segoe UI", 10)
            ).pack(pady=30)

            return

        customer_join = (
            "LEFT JOIN `user` c ON r.customer_id=c.id"
            if "customer_id" in rating_columns else ""
        )

        driver_join = (
            "LEFT JOIN `user` d ON r.driver_id=d.id"
            if "driver_id" in rating_columns else ""
        )

        customer_name = (
            "c.full_name AS customer_name"
            if customer_join else "NULL AS customer_name"
        )

        driver_name = (
            "d.full_name AS driver_name"
            if driver_join else "NULL AS driver_name"
        )

        feedback = (
            "r.feedback AS feedback"
            if "feedback" in rating_columns else "NULL AS feedback"
        )

        order = (
            f"r.`{rating_id}` DESC"
            if rating_id else "r.booking_id DESC"
        )

        rows = self.db_fetch(
            f"""
            SELECT
                r.booking_id,
                r.rating,
                {feedback},
                {customer_name},
                {driver_name}
            FROM driver_rating r
            {customer_join}
            {driver_join}
            ORDER BY {order}
            """
        )

        table = self.make_table(
            panel,
            ("Booking ID", "Customer", "Driver", "Rating", "Feedback"),
            (100, 150, 150, 90, 400),
            15
        )

        for row in rows:

            table.insert(
                "",
                "end",
                values=(
                    row["booking_id"],
                    row.get("customer_name") or "Not available",
                    row.get("driver_name") or "Not available",
                    f"{row['rating']}/5",
                    row.get("feedback") or "No written feedback"
                )
            )

    # ==========================================
    # REPORTS AND STATISTICS
    # ==========================================

    def reports_page(self):

        self.clear_content()

        self.heading(
            "Reports & Statistics",
            "Review booking totals, trip status and recorded fares."
        )

        bookings = self.get_bookings()

        counts = {}

        for item in bookings:

            status = item["status"]

            counts[status] = counts.get(status, 0) + 1

        completed = [
            item for item in bookings
            if item["status"] == "Completed"
        ]

        fare_total = sum(
            float(item.get("estimated_fare") or 0)
            for item in completed
        )

        discount_total = sum(
            float(item.get("discount_amount") or 0)
            for item in completed
        )

        summary = self.make_card(
            self.content,
            "Overall Summary"
        )

        summary.pack(fill="x", pady=(0, 14))

        report_items = [
            ("Total bookings", len(bookings)),
            ("Pending bookings", counts.get("Pending", 0)),
            ("Accepted bookings", counts.get("Accepted", 0)),
            ("Trips in progress", counts.get("In Progress", 0)),
            ("Completed trips", counts.get("Completed", 0)),
            ("Cancelled bookings", counts.get("Cancelled", 0)),
            ("Completed fares before discounts", self.money(fare_total)),
            ("Discounts on completed trips", self.money(discount_total)),
            ("Completed fares after discounts", self.money(fare_total - discount_total))
        ]

        for label, value in report_items:

            line = tk.Frame(
                summary,
                bg=self.WHITE
            )

            line.pack(
                fill="x",
                padx=18,
                pady=5
            )

            tk.Label(
                line,
                text=label,
                bg=self.WHITE,
                fg=self.GREY,
                font=("Segoe UI", 10)
            ).pack(side="left")

            tk.Label(
                line,
                text=str(value),
                bg=self.WHITE,
                fg=self.NAVY,
                font=("Segoe UI", 10, "bold")
            ).pack(side="right")

        monthly = {}

        for item in bookings:

            key = str(item["travel_date"])[:7]

            monthly[key] = monthly.get(key, 0) + 1

        month_panel = self.make_card(
            self.content,
            "Bookings by Month"
        )

        month_panel.pack(
            fill="both",
            expand=True
        )

        month_table = self.make_table(
            month_panel,
            ("Month", "Number of Bookings"),
            (220, 220),
            7
        )

        for month, total in sorted(
            monthly.items(),
            reverse=True
        ):

            month_table.insert(
                "",
                "end",
                values=(month, total)
            )

        tk.Label(
            self.content,
            text=(
                "Fare totals are calculated from estimated_fare minus "
                "discount_amount for completed bookings. "
                "They are estimates, not verified payment records."
            ),
            bg=self.BG,
            fg=self.GREY,
            font=("Segoe UI", 8),
            wraplength=1000,
            justify="left"
        ).pack(anchor="w", pady=(8, 0))

    # ==========================================
    # ADMIN PROFILE
    # ==========================================

    def profile_page(self):

        self.clear_content()

        self.heading(
            "Admin Profile",
            "View and update your administrator contact information."
        )

        rows = self.db_fetch(
            """
            SELECT id, username, full_name, phone, email, address
            FROM `user`
            WHERE id=%s AND role='admin'
            """,
            (self.user_id,)
        )

        if not rows:

            messagebox.showerror(
                "Profile Error",
                "Could not load admin profile.",
                parent=self.window
            )

            return

        current = rows[0]

        panel = self.make_card(
            self.content,
            "Personal Information"
        )

        panel.pack(fill="x")

        fields = {}

        field_list = [
            ("Full Name", "full_name"),
            ("Phone", "phone"),
            ("Email", "email"),
            ("Address", "address")
        ]

        for label, key in field_list:

            tk.Label(
                panel,
                text=label,
                bg=self.WHITE,
                fg=self.TEXT,
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w", padx=18, pady=(9, 3))

            entry = tk.Entry(
                panel,
                font=("Segoe UI", 11),
                relief="solid",
                bd=1
            )

            entry.pack(
                fill="x",
                padx=18,
                ipady=6
            )

            entry.insert(
                0,
                current.get(key) or ""
            )

            fields[key] = entry

        tk.Label(
            panel,
            text=f"Username: {current['username']}    |    Role: ADMIN",
            bg=self.WHITE,
            fg=self.GREY,
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=18, pady=14)

        def save_profile():

            values = {
                key: field.get().strip()
                for key, field in fields.items()
            }

            if not all(values.values()):

                messagebox.showwarning(
                    "Missing Details",
                    "Please complete every field.",
                    parent=self.window
                )

                return

            if "@" not in values["email"] or "." not in values["email"]:

                messagebox.showwarning(
                    "Invalid Email",
                    "Enter a valid email address.",
                    parent=self.window
                )

                return

            result = self.db_update(
                """
                UPDATE `user`
                SET full_name=%s,
                    phone=%s,
                    email=%s,
                    address=%s
                WHERE id=%s AND role='admin'
                """,
                (
                    values["full_name"],
                    values["phone"],
                    values["email"],
                    values["address"],
                    self.user_id
                )
            )

            if result is not None:

                self.admin["full_name"] = values["full_name"]

                self.welcome_label.configure(
                    text=f"Welcome, {values['full_name']}"
                )

                messagebox.showinfo(
                    "Profile Saved",
                    "Your admin profile has been updated.",
                    parent=self.window
                )

        self.make_button(
            panel,
            "SAVE PROFILE",
            save_profile,
            self.GREEN
        ).pack(
            anchor="w",
            padx=18,
            pady=18
        )

    # ==========================================
    # NAVIGATION
    # ==========================================

    def navigate(self, label, page_function):

        self.title_label.configure(text=label)

        for nav_label, button in self.nav_buttons.items():

            if nav_label == label:
                button.configure(bg=self.BLUE)
            else:
                button.configure(bg=self.NAVY)

        page_function()

    def add_navigation(self, label, page_function):

        button = tk.Button(
            self.sidebar,
            text=label,
            command=lambda: self.navigate(label, page_function),
            bg=self.NAVY,
            fg=self.WHITE,
            activebackground=self.BLUE,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            anchor="w",
            padx=18,
            pady=12,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )

        button.pack(
            fill="x",
            padx=9,
            pady=2
        )

        self.nav_buttons[label] = button

    def create_navigation(self):

        self.add_navigation(
            "🏠  Dashboard",
            self.dashboard_page
        )

        self.add_navigation(
            "👥  Customers",
            lambda: self.user_management_page("customer")
        )

        self.add_navigation(
            "🚗  Drivers",
            lambda: self.user_management_page("driver")
        )

        self.add_navigation(
            "📋  All Bookings",
            self.booking_page
        )

        self.add_navigation(
            "⭐  Ratings & Reviews",
            self.ratings_page
        )

        self.add_navigation(
            "📊  Reports",
            self.reports_page
        )

        self.add_navigation(
            "👤  Admin Profile",
            self.profile_page
        )

        tk.Button(
            self.sidebar,
            text="🚪  Logout",
            command=self.logout,
            bg="#A92D35",
            fg=self.WHITE,
            activebackground=self.RED,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            anchor="w",
            padx=18,
            pady=12,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        ).pack(
            side="bottom",
            fill="x",
            padx=9,
            pady=18
        )

    # ==========================================
    # LOGOUT
    # ==========================================

    def logout(self):

        answer = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=self.window
        )

        if answer:

            self.window.destroy()
            self.root.deiconify()

            if hasattr(self.root, "password_entry"):

                try:
                    self.root.password_entry.delete(0, tk.END)

                except Exception:
                    pass


# ==========================================
# FUNCTION USED BY auth.py
# ==========================================

def open_admin_dashboard(root, user_id, username):

    AdminDashboard(root, user_id, username)
