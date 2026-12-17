
import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db
from datetime import date, datetime, timedelta
import calendar


class DriverDashboard:

    def __init__(self, root, user_id, username):

        self.root = root
        self.user_id = user_id
        self.username = username

        # Main window
        self.window = tk.Toplevel(root)
        self.window.title("YatraSathi - Driver Dashboard")
        self.window.geometry("1400x850")
        self.window.minsize(1100, 700)
        self.window.configure(bg="#F3F7FC")

        self.root.withdraw()

        # Colours
        self.NAVY = "#15385F"
        self.DARK = "#102D50"
        self.BLUE = "#2878C7"
        self.BG = "#F3F7FC"
        self.WHITE = "#FFFFFF"
        self.TEXT = "#263B53"
        self.GREY = "#718096"
        self.GREEN = "#218838"
        self.RED = "#D93636"
        self.ORANGE = "#E69A20"
        self.BORDER = "#DCE6F1"

        self.driver_name = username
        self.current_page = None
        self.buttons = {}

        # Get driver information
        self.driver = self.get_driver()

        if not self.driver:
            messagebox.showerror(
                "Driver Error",
                "Driver account was not found."
            )
            self.window.destroy()
            self.root.deiconify()
            return

        self.driver_name = self.driver[2] or username

        # Check completion date column
        self.ensure_completed_at_column()

        # Create the dashboard
        self.create_layout()
        self.create_navigation()

        # Open dashboard page
        self.navigate("🏠  Dashboard", self.dashboard_page)

        self.window.protocol("WM_DELETE_WINDOW", self.logout)

    # ==========================================
    # DATABASE METHODS
    # ==========================================

    def db_fetch(self, query, values=()):

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to MySQL."
            )
            return []

        cursor = connection.cursor()

        try:
            cursor.execute(query, values)
            result = cursor.fetchall()
            return result

        except Exception as error:
            messagebox.showerror("Database Error", str(error))
            return []

        finally:
            cursor.close()
            connection.close()

    def db_update(self, query, values=()):

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to MySQL."
            )
            return None

        cursor = connection.cursor()

        try:
            cursor.execute(query, values)
            connection.commit()
            return cursor.rowcount

        except Exception as error:
            connection.rollback()
            messagebox.showerror("Database Error", str(error))
            return None

        finally:
            cursor.close()
            connection.close()

    def get_driver(self):

        result = self.db_fetch(
            """
            SELECT id, username, full_name, address, phone, email
            FROM user
            WHERE id = %s AND role = 'driver'
            """,
            (self.user_id,)
        )

        if result:
            return result[0]

        return None

    def ensure_completed_at_column(self):

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to MySQL."
            )
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                "SHOW COLUMNS FROM booking LIKE 'completed_at'"
            )

            if not cursor.fetchone():
                cursor.execute(
                    "ALTER TABLE booking ADD COLUMN completed_at DATETIME NULL"
                )

            connection.commit()
            return True

        except Exception as error:
            connection.rollback()
            messagebox.showerror(
                "Database Update Error",
                str(error)
            )
            return False

        finally:
            if cursor:
                cursor.close()

            connection.close()

    def get_bookings(self):

        return self.db_fetch(
            """
            SELECT
                b.booking_id,
                u.full_name,
                u.phone,
                b.pickup_location,
                b.dropoff_location,
                b.travel_date,
                b.travel_time,
                b.status,
                b.estimated_fare,
                b.completed_at
            FROM booking b
            JOIN user u ON b.customer_id = u.id
            WHERE b.driver_id = %s
            ORDER BY b.booking_id DESC
            """,
            (self.user_id,)
        )

    # ==========================================
    # BOOKING STATUS METHODS
    # ==========================================

    def change_status(self, booking_id, old_status, new_status):

        if new_status == "Completed":

            result = self.db_update(
                """
                UPDATE booking
                SET status = %s,
                    completed_at = NOW()
                WHERE booking_id = %s
                  AND driver_id = %s
                  AND status = %s
                """,
                (new_status, booking_id, self.user_id, old_status)
            )

        else:

            result = self.db_update(
                """
                UPDATE booking
                SET status = %s
                WHERE booking_id = %s
                  AND driver_id = %s
                  AND status = %s
                """,
                (new_status, booking_id, self.user_id, old_status)
            )

        if result is not None and result > 0:

            messagebox.showinfo(
                "Success",
                "Booking " + str(booking_id) +
                " is now " + new_status + "."
            )

            self.refresh_current_page()

        elif result == 0:

            messagebox.showwarning(
                "Booking Update",
                "This booking cannot be updated. Please refresh the bookings."
            )

    def accept_trip(self, booking_id):

        answer = messagebox.askyesno(
            "Accept Trip",
            "Do you want to accept booking " + str(booking_id) + "?"
        )

        if answer:
            self.change_status(
                booking_id,
                "Pending",
                "Accepted"
            )

    def reject_trip(self, booking_id):

        answer = messagebox.askyesno(
            "Reject Trip",
            "Reject this booking and make it available for reassignment?"
        )

        if answer:

            result = self.db_update(
                """
                UPDATE booking
                SET driver_id = NULL
                WHERE booking_id = %s
                  AND driver_id = %s
                  AND status = 'Pending'
                """,
                (booking_id, self.user_id)
            )

            if result is not None and result > 0:

                messagebox.showinfo(
                    "Booking Rejected",
                    "The booking has been unassigned for admin reassignment."
                )

                self.refresh_current_page()

            elif result == 0:

                messagebox.showwarning(
                    "Cannot Reject",
                    "This booking is no longer pending."
                )

    def start_trip(self, booking_id):

        answer = messagebox.askyesno(
            "Start Trip",
            "Are you ready to start booking " + str(booking_id) + "?"
        )

        if answer:
            self.change_status(
                booking_id,
                "Accepted",
                "In Progress"
            )

    def complete_trip(self, booking_id):

        answer = messagebox.askyesno(
            "Complete Trip",
            "Confirm that booking " + str(booking_id) +
            " has been completed?"
        )

        if answer:
            self.change_status(
                booking_id,
                "In Progress",
                "Completed"
            )

    # ==========================================
    # MAIN LAYOUT
    # ==========================================

    def create_layout(self):

        self.sidebar = tk.Frame(
            self.window,
            bg=self.NAVY,
            width=245
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main_area = tk.Frame(
            self.window,
            bg=self.BG
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        tk.Label(
            self.sidebar,
            text="🚕 YatraSathi",
            font=("Arial", 21, "bold"),
            bg=self.NAVY,
            fg=self.WHITE
        ).pack(anchor="w", padx=20, pady=(28, 5))

        tk.Label(
            self.sidebar,
            text="DRIVER PORTAL",
            font=("Arial", 9, "bold"),
            bg=self.NAVY,
            fg="#B9D2EC"
        ).pack(anchor="w", padx=24, pady=(0, 25))

        tk.Label(
            self.sidebar,
            text="DRIVER MENU",
            font=("Arial", 9, "bold"),
            bg=self.NAVY,
            fg="#9FB9D4"
        ).pack(anchor="w", padx=22, pady=(0, 8))

    # ==========================================
    # COMMON PAGE METHODS
    # ==========================================

    def clear_page(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

    def page_header(self, title, subtitle):

        header = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        header.pack(
            fill="x",
            padx=30,
            pady=(23, 12)
        )

        tk.Label(
            header,
            text=title,
            font=("Arial", 23, "bold"),
            bg=self.BG,
            fg=self.DARK
        ).pack(anchor="w")

        tk.Label(
            header,
            text=subtitle,
            font=("Arial", 10),
            bg=self.BG,
            fg=self.GREY
        ).pack(anchor="w", pady=5)

    def make_button(self, parent, text, command, color=None):

        if color is None:
            color = self.BLUE

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 9, "bold"),
            bg=color,
            fg=self.WHITE,
            activebackground=color,
            activeforeground=self.WHITE,
            relief="flat",
            cursor="hand2",
            padx=13,
            pady=8
        )

    def make_card(self, parent, title, value, color):

        card = tk.Frame(
            parent,
            bg=self.WHITE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 9),
            bg=self.WHITE,
            fg=self.GREY
        ).pack(anchor="w", padx=12, pady=(12, 3))

        tk.Label(
            card,
            text=str(value),
            font=("Arial", 21, "bold"),
            bg=self.WHITE,
            fg=color
        ).pack(anchor="w", padx=12, pady=(0, 12))

        return card

    def create_table(self, parent, columns, headings, height=12):

        table_frame = tk.Frame(
            parent,
            bg=self.WHITE
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 18)
        )

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=height
        )

        for column, heading in zip(columns, headings):

            table.heading(column, text=heading)

            table.column(
                column,
                width=125,
                minwidth=75,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table.yview
        )

        table.configure(yscrollcommand=scrollbar.set)

        table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        return table

    def selected_booking(self, table):

        selected = table.selection()

        if not selected:

            messagebox.showwarning(
                "Select Booking",
                "Please select a booking from the table first."
            )

            return None

        values = table.item(selected[0], "values")

        return int(values[0])

    # ==========================================
    # EARNINGS METHODS
    # ==========================================

    def money_value(self, value):

        try:
            return float(value or 0)

        except (TypeError, ValueError):
            return 0.0

    def booking_date(self, value):

        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        if value:

            try:
                return datetime.strptime(
                    str(value)[:10],
                    "%Y-%m-%d"
                ).date()

            except ValueError:
                return None

        return None

    def earnings_date(self, booking):

        completed_at = booking[9] if len(booking) > 9 else None

        return (
            self.booking_date(completed_at)
            or self.booking_date(booking[5])
        )

    def get_earnings_data(self, bookings):

        completed_bookings = [
            booking
            for booking in bookings
            if booking[7] == "Completed"
        ]

        total_earnings = sum(
            self.money_value(booking[8])
            for booking in completed_bookings
        )

        today = date.today()

        today_earnings = 0.0
        month_earnings = 0.0

        for booking in completed_bookings:

            trip_day = self.earnings_date(booking)

            if trip_day == today:
                today_earnings += self.money_value(booking[8])

            if (
                trip_day
                and trip_day.year == today.year
                and trip_day.month == today.month
            ):
                month_earnings += self.money_value(booking[8])

        return (
            total_earnings,
            today_earnings,
            month_earnings,
            completed_bookings
        )

    def draw_earnings_chart(self, canvas, completed_bookings, chart_mode):

        canvas.delete("all")

        width = max(canvas.winfo_width(), 500)
        height = canvas.winfo_height()

        if height < 160:
            height = 205

        left = 58
        right = width - 22
        top = 28
        bottom = height - 42

        chart_height = bottom - top

        if chart_mode == "Daily":

            days = [
                date.today() - timedelta(days=i)
                for i in range(6, -1, -1)
            ]

            labels = [
                day.strftime("%a\n%d")
                for day in days
            ]

            values = [0.0 for day in days]

            for booking in completed_bookings:

                trip_day = self.earnings_date(booking)

                if trip_day in days:

                    index = days.index(trip_day)

                    values[index] += self.money_value(
                        booking[8]
                    )

            chart_title = "Earnings - Last 7 Days"

        else:

            today = date.today()
            months = []

            for offset in range(5, -1, -1):

                month_number = today.month - offset
                year = today.year

                while month_number <= 0:
                    month_number += 12
                    year -= 1

                months.append((year, month_number))

            labels = [
                calendar.month_abbr[month]
                for year, month in months
            ]

            values = [0.0 for month in months]

            for booking in completed_bookings:

                trip_day = self.earnings_date(booking)

                if trip_day:

                    key = (trip_day.year, trip_day.month)

                    if key in months:

                        index = months.index(key)

                        values[index] += self.money_value(
                            booking[8]
                        )

            chart_title = "Earnings - Last 6 Months"

        canvas.create_text(
            left,
            12,
            text=chart_title,
            anchor="w",
            fill=self.DARK,
            font=("Arial", 11, "bold")
        )

        max_value = max(values) if values else 0

        if max_value <= 0:
            max_value = 100

        max_value = max_value * 1.2

        # Horizontal guide lines
        for step in range(5):

            y = bottom - (chart_height * step / 4)
            amount = max_value * step / 4

            canvas.create_line(
                left,
                y,
                right,
                y,
                fill="#E8EEF5"
            )

            canvas.create_text(
                left - 8,
                y,
                text="{:.0f}".format(amount),
                anchor="e",
                fill=self.GREY,
                font=("Arial", 8)
            )

        count = len(values)

        available_width = right - left
        slot_width = available_width / max(count, 1)
        bar_width = min(42, slot_width * 0.55)

        for index, amount in enumerate(values):

            center_x = left + slot_width * (index + 0.5)

            bar_height = (amount / max_value) * chart_height

            x1 = center_x - bar_width / 2
            x2 = center_x + bar_width / 2
            y1 = bottom - bar_height

            canvas.create_rectangle(
                x1,
                y1,
                x2,
                bottom,
                fill=self.BLUE,
                outline=self.BLUE
            )

            canvas.create_text(
                center_x,
                max(top - 2, y1 - 12),
                text="{:.0f}".format(amount),
                fill=self.TEXT,
                font=("Arial", 8, "bold")
            )

            canvas.create_text(
                center_x,
                bottom + 19,
                text=labels[index],
                fill=self.GREY,
                font=("Arial", 8),
                justify="center"
            )

    # ==========================================
    # DASHBOARD PAGE
    # ==========================================

    def dashboard_page(self):

        self.clear_page()

        bookings = self.get_bookings()

        total = len(bookings)

        pending = sum(
            1 for booking in bookings
            if booking[7] == "Pending"
        )

        accepted = sum(
            1 for booking in bookings
            if booking[7] == "Accepted"
        )

        active = sum(
            1 for booking in bookings
            if booking[7] == "In Progress"
        )

        completed = sum(
            1 for booking in bookings
            if booking[7] == "Completed"
        )

        (
            total_earnings,
            today_earnings,
            month_earnings,
            completed_bookings
        ) = self.get_earnings_data(bookings)

        self.page_header(
            "Driver Dashboard",
            "Welcome back, " + self.driver_name +
            "! Manage your trips and view your earnings."
        )

        # Summary cards
        card_frame = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        card_frame.pack(
            fill="x",
            padx=20,
            pady=(4, 10)
        )

        cards = [
            ("Total Bookings", total, self.BLUE),
            ("Pending Trips", pending, self.ORANGE),
            ("Accepted Trips", accepted, self.BLUE),
            ("Active Trips", active, self.GREEN),
            ("Completed Trips", completed, self.GREEN),
            (
                "Total Earnings",
                "NPR {:,.0f}".format(total_earnings),
                self.GREEN
            )
        ]

        for title, value, color in cards:

            card = self.make_card(
                card_frame,
                title,
                value,
                color
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=4
            )

        # Earnings panel
        earnings_panel = tk.Frame(
            self.main_area,
            bg=self.WHITE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        earnings_panel.pack(
            fill="x",
            padx=25,
            pady=(5, 10)
        )

        earnings_top = tk.Frame(
            earnings_panel,
            bg=self.WHITE
        )

        earnings_top.pack(
            fill="x",
            padx=15,
            pady=(10, 2)
        )

        tk.Label(
            earnings_top,
            text="Your Earnings",
            font=("Arial", 14, "bold"),
            bg=self.WHITE,
            fg=self.DARK
        ).pack(side="left")

        self.chart_mode = tk.StringVar(value="Daily")

        chart_choice = ttk.Combobox(
            earnings_top,
            textvariable=self.chart_mode,
            values=["Daily", "Monthly"],
            state="readonly",
            width=12
        )

        chart_choice.pack(side="right")

        earnings_info = tk.Frame(
            earnings_panel,
            bg=self.WHITE
        )

        earnings_info.pack(
            fill="x",
            padx=15,
            pady=(3, 0)
        )

        tk.Label(
            earnings_info,
            text="Today: NPR {:,.2f}".format(today_earnings),
            font=("Arial", 10, "bold"),
            bg=self.WHITE,
            fg=self.GREEN
        ).pack(side="left", padx=(0, 25))

        tk.Label(
            earnings_info,
            text="This Month: NPR {:,.2f}".format(month_earnings),
            font=("Arial", 10, "bold"),
            bg=self.WHITE,
            fg=self.BLUE
        ).pack(side="left")

        chart = tk.Canvas(
            earnings_panel,
            height=205,
            bg=self.WHITE,
            highlightthickness=0
        )

        chart.pack(
            fill="x",
            padx=10,
            pady=(2, 8)
        )

        def update_chart(event=None):

            self.draw_earnings_chart(
                chart,
                completed_bookings,
                self.chart_mode.get()
            )

        chart_choice.bind(
            "<<ComboboxSelected>>",
            update_chart
        )

        chart.bind(
            "<Configure>",
            update_chart
        )

        chart.after(100, update_chart)

        # Recent bookings section
        recent_header = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        recent_header.pack(
            fill="x",
            padx=25,
            pady=(5, 4)
        )

        tk.Label(
            recent_header,
            text="Recent Assigned Bookings",
            font=("Arial", 13, "bold"),
            bg=self.BG,
            fg=self.DARK
        ).pack(side="left")

        recent_area = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        def toggle_recent():

            if recent_area.winfo_ismapped():

                recent_area.pack_forget()

                recent_button.configure(
                    text="＋ SHOW RECENT BOOKINGS"
                )

            else:

                recent_area.pack(
                    fill="both",
                    expand=True,
                    padx=5,
                    pady=(0, 5)
                )

                recent_button.configure(
                    text="－ HIDE RECENT BOOKINGS"
                )

        recent_button = self.make_button(
            recent_header,
            "－ HIDE RECENT BOOKINGS",
            toggle_recent,
            self.NAVY
        )

        recent_button.pack(side="right")

        recent_table = self.create_table(
            recent_area,
            ("id", "customer", "pickup", "dropoff", "date", "status"),
            (
                "Booking ID",
                "Customer",
                "Pickup",
                "Drop-off",
                "Date",
                "Status"
            ),
            height=5
        )

        for booking in bookings[:6]:

            recent_table.insert(
                "",
                "end",
                values=(
                    booking[0],
                    booking[1],
                    booking[3],
                    booking[4],
                    booking[5],
                    booking[7]
                )
            )

        recent_area.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=(0, 5)
        )

    # ==========================================
    # BOOKING MANAGEMENT PAGE
    # ==========================================

    def booking_page(self, page_title, subtitle, filter_status=None):

        self.clear_page()

        self.page_header(
            page_title,
            subtitle
        )

        bookings = self.get_bookings()

        action_frame = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        action_frame.pack(
            fill="x",
            padx=25,
            pady=(5, 10)
        )

        table = self.create_table(
            self.main_area,
            (
                "id", "customer", "phone", "pickup", "dropoff",
                "date", "time", "fare", "status"
            ),
            (
                "Booking ID", "Customer", "Phone", "Pickup",
                "Drop-off", "Date", "Time", "Fare", "Status"
            )
        )

        def load_table():

            for item in table.get_children():
                table.delete(item)

            for booking in bookings:

                if filter_status and booking[7] != filter_status:
                    continue

                table.insert(
                    "",
                    "end",
                    values=(
                        booking[0],
                        booking[1],
                        booking[2],
                        booking[3],
                        booking[4],
                        booking[5],
                        booking[6],
                        booking[8],
                        booking[7]
                    )
                )

        if filter_status == "Pending":

            def accept_selected():

                booking_id = self.selected_booking(table)

                if booking_id is not None:
                    self.accept_trip(booking_id)

            def reject_selected():

                booking_id = self.selected_booking(table)

                if booking_id is not None:
                    self.reject_trip(booking_id)

            self.make_button(
                action_frame,
                "✓ ACCEPT TRIP",
                accept_selected,
                self.GREEN
            ).pack(side="left", padx=5)

            self.make_button(
                action_frame,
                "✕ REJECT TRIP",
                reject_selected,
                self.RED
            ).pack(side="left", padx=5)

        elif filter_status == "Accepted":

            def start_selected():

                booking_id = self.selected_booking(table)

                if booking_id is not None:
                    self.start_trip(booking_id)

            self.make_button(
                action_frame,
                "▶ START TRIP",
                start_selected,
                self.BLUE
            ).pack(side="left", padx=5)

        elif filter_status == "In Progress":

            def complete_selected():

                booking_id = self.selected_booking(table)

                if booking_id is not None:
                    self.complete_trip(booking_id)

            self.make_button(
                action_frame,
                "✓ COMPLETE TRIP",
                complete_selected,
                self.GREEN
            ).pack(side="left", padx=5)

        self.make_button(
            action_frame,
            "↻ REFRESH BOOKINGS",
            self.refresh_current_page,
            self.BLUE
        ).pack(side="left", padx=5)

        load_table()

    # ==========================================
    # ALL BOOKINGS PAGE
    # ==========================================

    def all_bookings_page(self):

        self.clear_page()

        self.page_header(
            "My Bookings",
            "All taxi bookings assigned to your account."
        )

        search_frame = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        search_frame.pack(
            fill="x",
            padx=25,
            pady=10
        )

        search_entry = tk.Entry(
            search_frame,
            font=("Arial", 11),
            width=25
        )

        search_entry.pack(
            side="left",
            padx=5,
            ipady=5
        )

        status_var = tk.StringVar(value="All")

        status_box = ttk.Combobox(
            search_frame,
            textvariable=status_var,
            values=[
                "All",
                "Pending",
                "Accepted",
                "In Progress",
                "Completed",
                "Cancelled"
            ],
            state="readonly",
            width=17
        )

        status_box.pack(
            side="left",
            padx=5
        )

        table = self.create_table(
            self.main_area,
            (
                "id", "customer", "phone", "pickup", "dropoff",
                "date", "time", "fare", "status"
            ),
            (
                "Booking ID", "Customer", "Phone", "Pickup",
                "Drop-off", "Date", "Time", "Fare", "Status"
            )
        )

        def search_bookings():

            for item in table.get_children():
                table.delete(item)

            search_text = search_entry.get().strip().lower()
            selected_status = status_var.get()

            for booking in self.get_bookings():

                if (
                    search_text
                    and search_text not in str(booking[0]).lower()
                ):
                    continue

                if (
                    selected_status != "All"
                    and booking[7] != selected_status
                ):
                    continue

                table.insert(
                    "",
                    "end",
                    values=(
                        booking[0],
                        booking[1],
                        booking[2],
                        booking[3],
                        booking[4],
                        booking[5],
                        booking[6],
                        booking[8],
                        booking[7]
                    )
                )

        controls = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        controls.pack(
            fill="x",
            padx=25,
            pady=5
        )

        self.make_button(
            controls,
            "🔍 SEARCH",
            search_bookings
        ).pack(side="left", padx=5)

        self.make_button(
            controls,
            "↻ REFRESH",
            search_bookings,
            self.GREEN
        ).pack(side="left", padx=5)

        status_box.bind(
            "<<ComboboxSelected>>",
            lambda event: search_bookings()
        )

        search_bookings()

    # ==========================================
    # DRIVER PROFILE PAGE
    # ==========================================

    def profile_page(self):

        self.clear_page()

        self.page_header(
            "My Profile",
            "Manage your personal driver account information."
        )

        details = self.get_driver()

        if not details:
            return

        profile = tk.Frame(
            self.main_area,
            bg=self.WHITE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        profile.pack(
            fill="x",
            padx=40,
            pady=15
        )

        tk.Label(
            profile,
            text="👤",
            font=("Arial", 42),
            bg=self.WHITE,
            fg=self.BLUE
        ).pack(pady=(15, 5))

        tk.Label(
            profile,
            text=details[2] or self.driver_name,
            font=("Arial", 18, "bold"),
            bg=self.WHITE,
            fg=self.DARK
        ).pack(pady=(0, 15))

        fields = [
            ("Full Name", details[2]),
            ("Address", details[3]),
            ("Phone Number", details[4]),
            ("Email", details[5])
        ]

        self.profile_entries = {}

        for label_text, value in fields:

            row = tk.Frame(
                profile,
                bg=self.WHITE
            )

            row.pack(
                fill="x",
                padx=35,
                pady=8
            )

            tk.Label(
                row,
                text=label_text,
                font=("Arial", 10, "bold"),
                bg=self.WHITE,
                fg=self.TEXT,
                width=18,
                anchor="w"
            ).pack(side="left")

            entry = tk.Entry(
                row,
                font=("Arial", 11),
                width=45,
                relief="solid",
                bd=1
            )

            entry.pack(
                side="left",
                padx=10,
                ipady=6
            )

            entry.insert(0, value or "")

            self.profile_entries[label_text] = entry

        self.make_button(
            profile,
            "💾 SAVE CHANGES",
            self.save_profile,
            self.GREEN
        ).pack(pady=25)

    def save_profile(self):

        full_name = self.profile_entries["Full Name"].get().strip()
        address = self.profile_entries["Address"].get().strip()
        phone = self.profile_entries["Phone Number"].get().strip()
        email = self.profile_entries["Email"].get().strip()

        if not all([full_name, address, phone, email]):

            messagebox.showwarning(
                "Missing Information",
                "Please fill in all profile fields."
            )

            return

        result = self.db_update(
            """
            UPDATE user
            SET full_name = %s,
                address = %s,
                phone = %s,
                email = %s
            WHERE id = %s AND role = 'driver'
            """,
            (full_name, address, phone, email, self.user_id)
        )

        if result is not None:

            self.driver_name = full_name

            messagebox.showinfo(
                "Profile Updated",
                "Your profile has been updated successfully."
            )

    # ==========================================
    # MY RATINGS PAGE
    # ==========================================

    def ratings_page(self):

        self.clear_page()

        self.page_header(
            "My Ratings",
            "Customer ratings and feedback from completed trips."
        )

        ratings = self.db_fetch(
            """
            SELECT
                r.rating_id,
                r.booking_id,
                u.full_name,
                r.rating,
                r.feedback,
                r.created_at
            FROM driver_rating r
            JOIN user u ON r.customer_id = u.id
            WHERE r.driver_id = %s
            ORDER BY r.rating_id DESC
            """,
            (self.user_id,)
        )

        total = len(ratings)

        if total > 0:
            average = sum(r[3] for r in ratings) / total
        else:
            average = 0

        summary = tk.Frame(
            self.main_area,
            bg=self.WHITE
        )

        summary.pack(
            fill="x",
            padx=30,
            pady=15
        )

        tk.Label(
            summary,
            text="⭐ {:.1f} / 5".format(average),
            font=("Arial", 23, "bold"),
            bg=self.WHITE,
            fg=self.BLUE
        ).pack(
            side="left",
            padx=20,
            pady=15
        )

        tk.Label(
            summary,
            text="Total Reviews: " + str(total),
            font=("Arial", 12),
            bg=self.WHITE,
            fg=self.GREY
        ).pack(
            side="left",
            padx=20
        )

        table = self.create_table(
            self.main_area,
            (
                "rating_id",
                "booking",
                "customer",
                "rating",
                "feedback",
                "date"
            ),
            (
                "Rating ID",
                "Booking ID",
                "Customer",
                "Rating",
                "Feedback",
                "Date"
            )
        )

        for rating in ratings:

            table.insert(
                "",
                "end",
                values=(
                    rating[0],
                    rating[1],
                    rating[2],
                    str(rating[3]) + " / 5",
                    rating[4] or "No feedback",
                    rating[5]
                )
            )

    # ==========================================
    # NOTIFICATIONS PAGE
    # ==========================================

    def notifications_page(self):

        self.clear_page()

        self.page_header(
            "Notifications",
            "Updates about your assigned bookings."
        )

        bookings = self.get_bookings()

        notification_area = tk.Frame(
            self.main_area,
            bg=self.BG
        )

        notification_area.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        if not bookings:

            tk.Label(
                notification_area,
                text="No notifications available.",
                font=("Arial", 13),
                bg=self.BG,
                fg=self.GREY
            ).pack(pady=30)

            return

        for booking in bookings[:15]:

            item = tk.Frame(
                notification_area,
                bg=self.WHITE,
                highlightbackground=self.BORDER,
                highlightthickness=1
            )

            item.pack(
                fill="x",
                pady=6
            )

            tk.Label(
                item,
                text="🔔 Booking " + str(booking[0]),
                font=("Arial", 12, "bold"),
                bg=self.WHITE,
                fg=self.DARK
            ).pack(
                anchor="w",
                padx=15,
                pady=(12, 4)
            )

            tk.Label(
                item,
                text=(
                    "Customer: " + str(booking[1]) +
                    "     Status: " + str(booking[7])
                ),
                font=("Arial", 10),
                bg=self.WHITE,
                fg=self.TEXT
            ).pack(
                anchor="w",
                padx=15,
                pady=(0, 12)
            )

    # ==========================================
    # REFRESH PAGE
    # ==========================================

    def refresh_current_page(self):

        if self.current_page:
            self.current_page()

    # ==========================================
    # NAVIGATION METHODS
    # ==========================================

    def navigate(self, title, page_function):

        self.current_page = page_function

        for name, button in self.buttons.items():

            if name == title:
                button.configure(bg=self.BLUE)
            else:
                button.configure(bg=self.NAVY)

        page_function()

    def sidebar_button(self, title, page_function):

        button = tk.Button(
            self.sidebar,
            text=title,
            font=("Arial", 10, "bold"),
            bg=self.NAVY,
            fg=self.WHITE,
            activebackground=self.BLUE,
            activeforeground=self.WHITE,
            relief="flat",
            anchor="w",
            padx=20,
            pady=12,
            cursor="hand2",
            command=lambda: self.navigate(title, page_function)
        )

        button.pack(
            fill="x",
            padx=9,
            pady=2
        )

        self.buttons[title] = button

    def create_navigation(self):

        self.sidebar_button(
            "🏠  Dashboard",
            self.dashboard_page
        )

        self.sidebar_button(
            "📋  My Bookings",
            self.all_bookings_page
        )

        self.sidebar_button(
            "🕒  Pending Bookings",
            lambda: self.booking_page(
                "Pending Bookings",
                "Select a booking and accept or reject the trip.",
                "Pending"
            )
        )

        self.sidebar_button(
            "✓  Accepted Trips",
            lambda: self.booking_page(
                "Accepted Trips",
                "Start a trip when you are ready for the journey.",
                "Accepted"
            )
        )

        self.sidebar_button(
            "🚕  Active Trips",
            lambda: self.booking_page(
                "Active Trips",
                "Complete your trips after the journey.",
                "In Progress"
            )
        )

        self.sidebar_button(
            "✅  Completed Trips",
            lambda: self.booking_page(
                "Completed Trips",
                "Your completed taxi journeys.",
                "Completed"
            )
        )

        self.sidebar_button(
            "⭐  My Ratings",
            self.ratings_page
        )

        self.sidebar_button(
            "👤  My Profile",
            self.profile_page
        )

        self.sidebar_button(
            "🔔  Notifications",
            self.notifications_page
        )

        # Logout button
        tk.Button(
            self.sidebar,
            text="🚪  Logout",
            font=("Arial", 10, "bold"),
            bg="#A92D35",
            fg=self.WHITE,
            activebackground=self.RED,
            activeforeground=self.WHITE,
            relief="flat",
            anchor="w",
            padx=20,
            pady=12,
            cursor="hand2",
            command=self.logout
        ).pack(
            side="bottom",
            fill="x",
            padx=9,
            pady=18
        )

        # Table design
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=self.WHITE,
            foreground=self.TEXT,
            fieldbackground=self.WHITE,
            rowheight=34,
            font=("Arial", 9)
        )

        style.configure(
            "Treeview.Heading",
            background=self.NAVY,
            foreground=self.WHITE,
            font=("Arial", 9, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#D7E9FC")],
            foreground=[("selected", self.DARK)]
        )

    # ==========================================
    # LOGOUT
    # ==========================================

    def logout(self):

        answer = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if answer:

            self.window.destroy()
            self.root.deiconify()


# ==========================================
# FUNCTION TO OPEN DRIVER DASHBOARD
# Keeps compatibility with auth.py
# ==========================================

def open_driver_dashboard(root, user_id, username):

    DriverDashboard(root, user_id, username)
