
"""
YatraSathi - Customer Dashboard
Class-based Python Tkinter application connected to MySQL.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import calendar
import math

from database import connect_db


# ==========================================================
# COLOURS
# ==========================================================

NAVY = "#142D4E"
BLUE = "#2878D0"
LIGHT_BLUE = "#EAF4FF"
WHITE = "#FFFFFF"
TEXT = "#26384A"
GREY = "#718096"
GREEN = "#15966B"
RED = "#D94B4B"
BORDER = "#D8E5F2"


# ==========================================================
# CUSTOMER DASHBOARD CLASS
# ==========================================================

class CustomerDashboard:

    def __init__(self, root, user_id, username):

        self.root = root
        self.user_id = user_id
        self.username = username

        self.window = tk.Toplevel(root)
        self.window.title("YatraSathi - Customer Dashboard")
        self.window.geometry("1450x850")
        self.window.minsize(1100, 700)
        self.window.configure(bg=LIGHT_BLUE)

        self.dark_mode = False

        self.customer = self.get_customer()

        if self.customer:
            self.customer_name = (
                self.customer.get("full_name") or username
            )
        else:
            self.customer_name = username

        self.create_layout()
        self.dashboard_page()

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.logout
        )

    # ======================================================
    # DATABASE FUNCTIONS
    # ======================================================

    def run_query(self, query, values=(), fetch=False):

        connection = connect_db()

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Could not connect to the database."
            )
            return None

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, values)

            if fetch:
                return cursor.fetchall()

            connection.commit()
            return True

        except Exception as error:

            connection.rollback()

            messagebox.showerror(
                "Database Error",
                str(error)
            )

            return None

        finally:

            if cursor:
                cursor.close()

            connection.close()

    def get_customer(self):

        result = self.run_query(
            """
            SELECT id, username, full_name, address,
                   phone, email, role
            FROM user
            WHERE id = %s
            """,
            (self.user_id,),
            True
        )

        return result[0] if result else None

    def get_bookings(self):

        result = self.run_query(
            """
            SELECT
                b.booking_id,
                b.pickup_location,
                b.dropoff_location,
                b.travel_date,
                b.travel_time,
                b.status,
                b.driver_id,
                b.estimated_fare,
                b.discount_amount,
                b.promo_code,
                b.vehicle_type,
                b.distance_km,
                u.full_name AS driver_name

            FROM booking b

            LEFT JOIN user u ON b.driver_id = u.id

            WHERE b.customer_id = %s

            ORDER BY b.booking_id DESC
            """,
            (self.user_id,),
            True
        )

        return result or []

    def get_drivers(self):

        result = self.run_query(
            """
            SELECT id, full_name
            FROM user
            WHERE role = 'driver'
            ORDER BY full_name
            """,
            (),
            True
        )

        return result or []

    # ======================================================
    # MAIN LAYOUT
    # ======================================================

    def create_layout(self):

        self.sidebar = tk.Frame(
            self.window,
            bg=NAVY,
            width=250
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main_area = tk.Frame(
            self.window,
            bg=LIGHT_BLUE
        )
        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.top_bar = tk.Frame(
            self.main_area,
            bg=WHITE,
            height=65
        )
        self.top_bar.pack(fill="x")
        self.top_bar.pack_propagate(False)

        self.page_area = tk.Frame(
            self.main_area,
            bg=LIGHT_BLUE
        )
        self.page_area.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        self.create_sidebar()
        self.create_topbar()

    # ======================================================
    # SIDEBAR
    # ======================================================

    def create_sidebar(self):

        tk.Label(
            self.sidebar,
            text="🚕 YatraSathi",
            font=("Arial", 22, "bold"),
            bg=NAVY,
            fg=WHITE
        ).pack(anchor="w", padx=20, pady=(28, 4))

        tk.Label(
            self.sidebar,
            text="YOUR JOURNEY, OUR PRIORITY",
            font=("Arial", 7, "bold"),
            bg=NAVY,
            fg="#AFCBE8"
        ).pack(anchor="w", padx=22, pady=(0, 28))

        tk.Label(
            self.sidebar,
            text="CUSTOMER ACCOUNT",
            font=("Arial", 8, "bold"),
            bg=NAVY,
            fg="#AFCBE8"
        ).pack(anchor="w", padx=22)

        tk.Label(
            self.sidebar,
            text=self.customer_name,
            font=("Arial", 12, "bold"),
            bg=NAVY,
            fg=WHITE,
            wraplength=205
        ).pack(anchor="w", padx=22, pady=(5, 25))

        self.navigation_button(
            "🏠  Dashboard",
            self.dashboard_page
        )

        self.navigation_button(
            "🚕  Book a Taxi",
            self.book_taxi_page
        )

        self.navigation_button(
            "📋  My Bookings",
            self.my_bookings_page
        )

        self.navigation_button(
            "✏️  Update Booking",
            self.update_booking_page
        )

        self.navigation_button(
            "❌  Cancel Booking",
            self.cancel_booking_page
        )

        self.navigation_button(
            "⭐  Rate Driver",
            self.rate_driver_page
        )

        self.navigation_button(
            "👤  My Profile",
            self.profile_page
        )

        tk.Frame(
            self.sidebar,
            bg=NAVY
        ).pack(fill="both", expand=True)

        self.navigation_button(
            "🚪  Logout",
            self.logout
        )

    def navigation_button(self, text, command):

        button = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            font=("Arial", 10, "bold"),
            bg=NAVY,
            fg=WHITE,
            activebackground=BLUE,
            activeforeground=WHITE,
            anchor="w",
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=13
        )

        button.pack(fill="x", padx=10, pady=2)

        return button

    # ======================================================
    # TOP BAR AND THEME
    # ======================================================

    def create_topbar(self):

        tk.Label(
            self.top_bar,
            text="Customer Portal",
            font=("Arial", 15, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(side="left", padx=25)

        tk.Label(
            self.top_bar,
            text=f"Welcome, {self.customer_name}",
            font=("Arial", 10),
            bg=WHITE,
            fg=GREY
        ).pack(side="right", padx=25)

        self.theme_button = tk.Button(
            self.top_bar,
            text="☾ Dark Mode",
            command=self.toggle_theme,
            font=("Arial", 9, "bold"),
            bg=LIGHT_BLUE,
            fg=NAVY,
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=8
        )

        self.theme_button.pack(side="right", padx=10)

    def toggle_theme(self):

        self.dark_mode = not self.dark_mode

        if self.dark_mode:

            self.window.configure(bg="#111827")
            self.theme_button.config(text="☀ Light Mode")

            self.set_widget_theme(
                self.window,
                "#111827",
                "#1F2937",
                "#E5E7EB"
            )

        else:

            self.window.configure(bg=LIGHT_BLUE)
            self.theme_button.config(text="☾ Dark Mode")

            self.set_widget_theme(
                self.window,
                LIGHT_BLUE,
                WHITE,
                TEXT
            )

        self.window.after(100, self.refresh_theme)

    def set_widget_theme(self, widget, background, card, foreground):

        try:

            old_bg = widget.cget("bg")

            if old_bg == LIGHT_BLUE:
                widget.configure(bg=background)

            elif old_bg == WHITE:
                widget.configure(bg=card)

            elif old_bg == TEXT:
                widget.configure(fg=foreground)

        except (tk.TclError, TypeError):
            pass

        for child in widget.winfo_children():
            self.set_widget_theme(
                child,
                background,
                card,
                foreground
            )

    def refresh_theme(self):

        style = ttk.Style(self.window)

        if self.dark_mode:

            style.configure(
                "Treeview",
                background="#1F2937",
                foreground="#E5E7EB",
                fieldbackground="#1F2937",
                rowheight=29
            )

            style.configure(
                "Treeview.Heading",
                background="#374151",
                foreground="#E5E7EB"
            )

        else:

            style.configure(
                "Treeview",
                background=WHITE,
                foreground=TEXT,
                fieldbackground=WHITE,
                rowheight=29
            )

            style.configure(
                "Treeview.Heading",
                background=LIGHT_BLUE,
                foreground=NAVY
            )

    # ======================================================
    # COMMON DESIGN FUNCTIONS
    # ======================================================

    def clear_page(self):

        for widget in self.page_area.winfo_children():
            widget.destroy()

    def page_heading(self, title, description):

        background = "#111827" if self.dark_mode else LIGHT_BLUE
        foreground = "#E5E7EB" if self.dark_mode else NAVY
        secondary = "#9CA3AF" if self.dark_mode else GREY

        tk.Label(
            self.page_area,
            text=title,
            font=("Arial", 23, "bold"),
            bg=background,
            fg=foreground
        ).pack(anchor="w")

        tk.Label(
            self.page_area,
            text=description,
            font=("Arial", 10),
            bg=background,
            fg=secondary
        ).pack(anchor="w", pady=(4, 18))

    def create_card(self, parent, title=None):

        background = "#1F2937" if self.dark_mode else WHITE

        card = tk.Frame(
            parent,
            bg=background,
            highlightbackground=BORDER,
            highlightthickness=1
        )

        if title:

            tk.Label(
                card,
                text=title,
                font=("Arial", 13, "bold"),
                bg=background,
                fg=NAVY if not self.dark_mode else WHITE
            ).pack(anchor="w", padx=18, pady=(15, 10))

        return card

    def make_label(self, parent, text):

        tk.Label(
            parent,
            text=text,
            font=("Arial", 10, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(anchor="w", padx=18, pady=(8, 4))

    def make_entry(self, parent, variable):

        entry = tk.Entry(
            parent,
            textvariable=variable,
            font=("Arial", 11),
            relief="solid",
            bd=1,
            bg="#F8FBFF",
            fg=TEXT
        )

        entry.pack(fill="x", padx=18, ipady=8)

        return entry

    def make_button(self, parent, text, command, color=BLUE):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 10, "bold"),
            bg=color,
            fg=WHITE,
            activebackground=NAVY,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=11
        )

    # ======================================================
    # CALENDAR PICKER
    # ======================================================

    def open_calendar(self, variable):

        # Close any previously opened date/time picker before opening this one.
        for picker_name in ("_date_picker_popup", "_time_picker_popup"):
            old_picker = getattr(self, picker_name, None)
            if old_picker is not None:
                try:
                    if old_picker.winfo_exists():
                        old_picker.grab_release()
                        old_picker.destroy()
                except tk.TclError:
                    pass

        popup = tk.Toplevel(self.window)
        self._date_picker_popup = popup
        popup.title("Select Travel Date")
        popup.geometry("340x390")
        popup.configure(bg=WHITE)
        popup.resizable(False, False)
        popup.transient(self.window)
        popup.update_idletasks()
        popup.grab_set()
        popup.focus_force()
        popup.protocol("WM_DELETE_WINDOW", popup.destroy)

        today = date.today()

        current_year = today.year
        current_month = today.month

        heading = tk.Label(
            popup,
            text="",
            font=("Arial", 15, "bold"),
            bg=WHITE,
            fg=NAVY
        )
        heading.pack(pady=15)

        calendar_frame = tk.Frame(
            popup,
            bg=WHITE
        )
        calendar_frame.pack(pady=5)

        def choose_date(chosen_date):

            variable.set(
                chosen_date.strftime("%Y-%m-%d")
            )

            popup.destroy()

        def display_month(year, month):

            for widget in calendar_frame.winfo_children():
                widget.destroy()

            heading.config(
                text=f"{calendar.month_name[month]} {year}"
            )

            days = [
                "Mon", "Tue", "Wed",
                "Thu", "Fri", "Sat", "Sun"
            ]

            for column, day_name in enumerate(days):

                tk.Label(
                    calendar_frame,
                    text=day_name,
                    width=4,
                    font=("Arial", 9, "bold"),
                    bg=WHITE,
                    fg=BLUE
                ).grid(
                    row=0,
                    column=column,
                    padx=2,
                    pady=5
                )

            weeks = calendar.monthcalendar(year, month)

            for row, week in enumerate(weeks, start=1):

                for column, day_number in enumerate(week):

                    if day_number == 0:
                        continue

                    chosen_date = date(
                        year,
                        month,
                        day_number
                    )

                    state = (
                        "normal" if chosen_date >= today
                        else "disabled"
                    )

                    tk.Button(
                        calendar_frame,
                        text=str(day_number),
                        width=4,
                        bg=LIGHT_BLUE,
                        fg=NAVY,
                        relief="flat",
                        state=state,
                        command=lambda d=chosen_date: choose_date(d)
                    ).grid(
                        row=row,
                        column=column,
                        padx=2,
                        pady=3
                    )

        def previous_month():

            nonlocal current_month, current_year

            if current_month == 1:
                current_month = 12
                current_year -= 1
            else:
                current_month -= 1

            if (current_year, current_month) < (
                today.year,
                today.month
            ):
                current_year = today.year
                current_month = today.month

            display_month(current_year, current_month)

        def next_month():

            nonlocal current_month, current_year

            if current_month == 12:
                current_month = 1
                current_year += 1
            else:
                current_month += 1

            display_month(current_year, current_month)

        navigation = tk.Frame(
            popup,
            bg=WHITE
        )
        navigation.pack(pady=12)

        tk.Button(
            navigation,
            text="◀ Previous",
            command=previous_month,
            bg=LIGHT_BLUE,
            relief="flat"
        ).pack(side="left", padx=8)

        tk.Button(
            navigation,
            text="Next ▶",
            command=next_month,
            bg=LIGHT_BLUE,
            relief="flat"
        ).pack(side="left", padx=8)

        display_month(current_year, current_month)

    # ======================================================
    # TIME PICKER
    # ============================================

    def open_clock(self, variable):
        """Open a round analogue clock with working time controls."""
        # Close any previously opened date/time picker before opening this one.
        for picker_name in ("_date_picker_popup", "_time_picker_popup"):
            old_picker = getattr(self, picker_name, None)
            if old_picker is not None:
                try:
                    if old_picker.winfo_exists():
                        old_picker.grab_release()
                        old_picker.destroy()
                except tk.TclError:
                    pass

        popup = tk.Toplevel(self.window)
        self._time_picker_popup = popup
        popup.title("Choose Travel Time")
        popup.geometry("430x520")
        popup.configure(bg=WHITE)
        popup.resizable(False, False)
        popup.transient(self.window)
        popup.update_idletasks()
        popup.grab_set()
        popup.focus_force()
        popup.protocol("WM_DELETE_WINDOW", popup.destroy)

        tk.Label(
            popup, text="Choose Your Pickup Time",
            font=("Arial", 17, "bold"), bg=WHITE, fg=NAVY
        ).pack(pady=(18, 4))

        tk.Label(
            popup, text="Set the hour and minute using the controls below.",
            font=("Arial", 9), bg=WHITE, fg=GREY
        ).pack(pady=(0, 10))

        clock = tk.Canvas(
            popup, width=230, height=230, bg=WHITE,
            highlightthickness=0
        )
        clock.pack(pady=4)

        # Read an existing value when the user reopens the clock.
        initial_hour, initial_minute, initial_period = "09", "00", "AM"
        if variable.get():
            try:
                old_time = datetime.strptime(variable.get(), "%H:%M")
                hour24 = old_time.hour
                initial_period = "AM" if hour24 < 12 else "PM"
                initial_hour = f"{(hour24 % 12) or 12:02d}"
                initial_minute = f"{old_time.minute:02d}"
            except ValueError:
                pass

        hour_var = tk.StringVar(value=initial_hour)
        minute_var = tk.StringVar(value=initial_minute)
        period_var = tk.StringVar(value=initial_period)

        controls = tk.Frame(popup, bg=WHITE)
        controls.pack(pady=8)

        for col, label in enumerate(("HOUR", "MINUTE", "PERIOD")):
            tk.Label(
                controls, text=label, bg=WHITE, fg=GREY,
                font=("Arial", 8, "bold")
            ).grid(row=0, column=col, padx=8, pady=(0, 5))

        hour_box = ttk.Combobox(
            controls, textvariable=hour_var,
            values=[f"{i:02d}" for i in range(1, 13)],
            state="readonly", width=7, justify="center"
        )
        minute_box = ttk.Combobox(
            controls, textvariable=minute_var,
            values=[f"{i:02d}" for i in range(0, 60)],
            state="readonly", width=7, justify="center"
        )
        period_box = ttk.Combobox(
            controls, textvariable=period_var,
            values=["AM", "PM"], state="readonly",
            width=7, justify="center"
        )
        hour_box.grid(row=1, column=0, padx=8)
        minute_box.grid(row=1, column=1, padx=8)
        period_box.grid(row=1, column=2, padx=8)

        digital = tk.Label(
            popup, text="", font=("Arial", 23, "bold"),
            bg=WHITE, fg=BLUE
        )
        digital.pack(pady=(8, 12))

        def draw_clock():
            clock.delete("all")
            cx = cy = 115
            radius = 99
            clock.create_oval(
                cx-radius, cy-radius, cx+radius, cy+radius,
                fill="#F3F8FF", outline=BLUE, width=3
            )
            clock.create_oval(
                cx-4, cy-4, cx+4, cy+4, fill=NAVY, outline=NAVY
            )

            for number in range(1, 13):
                angle = math.radians(number * 30 - 90)
                x = cx + 78 * math.cos(angle)
                y = cy + 78 * math.sin(angle)
                clock.create_text(
                    x, y, text=str(number),
                    font=("Arial", 11, "bold"), fill=NAVY
                )

            hour = int(hour_var.get()) % 12
            minute = int(minute_var.get())
            hour_angle = math.radians((hour + minute / 60) * 30 - 90)
            minute_angle = math.radians(minute * 6 - 90)

            clock.create_line(
                cx, cy,
                cx + 48 * math.cos(hour_angle),
                cy + 48 * math.sin(hour_angle),
                fill=NAVY, width=6, capstyle=tk.ROUND
            )
            clock.create_line(
                cx, cy,
                cx + 70 * math.cos(minute_angle),
                cy + 70 * math.sin(minute_angle),
                fill=BLUE, width=3, capstyle=tk.ROUND
            )
            clock.create_oval(
                cx-5, cy-5, cx+5, cy+5, fill=GREEN, outline=GREEN
            )
            digital.config(
                text=f"{hour_var.get()}:{minute_var.get()} {period_var.get()}"
            )

        for control in (hour_box, minute_box, period_box):
            control.bind("<<ComboboxSelected>>", lambda event: draw_clock())

        def confirm_time():
            hour = int(hour_var.get())
            minute = int(minute_var.get())
            if period_var.get() == "AM":
                hour24 = 0 if hour == 12 else hour
            else:
                hour24 = 12 if hour == 12 else hour + 12

            variable.set(f"{hour24:02d}:{minute:02d}")
            popup.destroy()

        draw_clock()

        tk.Button(
            popup, text="✓ CONFIRM TIME", command=confirm_time,
            font=("Arial", 10, "bold"), bg=GREEN, fg=WHITE,
            activebackground="#087A56", activeforeground=WHITE,
            relief="flat", cursor="hand2", pady=12
        ).pack(fill="x", padx=35, pady=(4, 18))

    # ======================================================
    # DASHBOARD PAGE
    # ======================================================

    def dashboard_page(self):

        self.clear_page()

        self.page_heading(
            "Dashboard",
            "Welcome to your YatraSathi customer account."
        )

        bookings = self.get_bookings()

        total = len(bookings)

        pending = sum(
            1 for item in bookings
            if item["status"] == "Pending"
        )

        completed = sum(
            1 for item in bookings
            if item["status"] == "Completed"
        )

        statistics = tk.Frame(
            self.page_area,
            bg=LIGHT_BLUE
        )
        statistics.pack(fill="x", pady=(0, 18))

        cards = [
            ("📋 Total Bookings", total, BLUE),
            ("⏳ Pending Bookings", pending, "#D99124"),
            ("✓ Completed Trips", completed, GREEN)
        ]

        for title, value, color in cards:

            card = tk.Frame(
                statistics,
                bg=WHITE,
                highlightbackground=BORDER,
                highlightthickness=1
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12)
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 10),
                bg=WHITE,
                fg=GREY
            ).pack(
                anchor="w",
                padx=18,
                pady=(17, 5)
            )

            tk.Label(
                card,
                text=str(value),
                font=("Arial", 25, "bold"),
                bg=WHITE,
                fg=color
            ).pack(
                anchor="w",
                padx=18,
                pady=(0, 15)
            )

        welcome_card = self.create_card(self.page_area)
        welcome_card.pack(fill="x", pady=(0, 18))

        tk.Label(
            welcome_card,
            text="🚕 Where would you like to go today?",
            font=("Arial", 17, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w", padx=22, pady=(20, 7))

        tk.Label(
            welcome_card,
            text="Book a taxi, choose a driver and manage your journeys easily.",
            font=("Arial", 10),
            bg=WHITE,
            fg=GREY
        ).pack(anchor="w", padx=22, pady=(0, 15))

        self.make_button(
            welcome_card,
            "🚕 BOOK A TAXI",
            self.book_taxi_page
        ).pack(anchor="w", padx=22, pady=(0, 20))

        recent_card = self.create_card(
            self.page_area,
            "Recent Bookings"
        )
        recent_card.pack(fill="both", expand=True)

        columns = (
            "ID", "Pickup", "Destination",
            "Date", "Time", "Status"
        )

        table = ttk.Treeview(
            recent_card,
            columns=columns,
            show="headings",
            height=6
        )

        for column in columns:

            table.heading(column, text=column)
            table.column(
                column,
                width=125,
                anchor="center"
            )

        table.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        for booking in bookings[:6]:

            table.insert(
                "",
                "end",
                values=(
                    booking["booking_id"],
                    booking["pickup_location"],
                    booking["dropoff_location"],
                    booking["travel_date"],
                    str(booking["travel_time"]),
                    booking["status"]
                )
            )

        self.refresh_theme()

    # ======================================================
    # BOOK A TAXI PAGE
    # ======================================================

    def book_taxi_page(self):
        """One-page taxi booking form with vehicle cards and live fare summary."""
        self.clear_page()
        self.page_heading(
            "🚕 Book a Taxi",
            "Plan your journey, choose a vehicle and confirm your ride."
        )

        # Compact two-column layout keeps every booking section together.
        content = tk.Frame(self.page_area, bg=LIGHT_BLUE)
        content.pack(fill="both", expand=True)

        left = tk.Frame(content, bg=LIGHT_BLUE)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))

        right = tk.Frame(content, bg=LIGHT_BLUE, width=320)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        pickup_var = tk.StringVar()
        dropoff_var = tk.StringVar()
        date_var = tk.StringVar()
        time_var = tk.StringVar()
        vehicle_var = tk.StringVar(value="Car")
        driver_var = tk.StringVar(value="Select a driver")
        # Fixed base fare by vehicle type. Distance is not entered by the customer.
        vehicle_prices = {
            "Bike": 250.00,
            "Car": 500.00,
            "Premium Car": 900.00
        }
        fare_var = tk.StringVar(value=f"{vehicle_prices['Car']:.2f}")
        promo_var = tk.StringVar()
        discount_var = tk.StringVar(value="0.00")
        final_fare_var = tk.StringVar(value="500.00")

        # ---------- Reusable compact controls ----------
        def section(parent, title):
            card = tk.Frame(
                parent, bg=WHITE, highlightbackground=BORDER,
                highlightthickness=1
            )
            card.pack(fill="x", pady=(0, 10))
            tk.Label(
                card, text=title, font=("Arial", 12, "bold"),
                bg=WHITE, fg=NAVY
            ).pack(anchor="w", padx=14, pady=(11, 5))
            return card

        def field(parent, label, variable, width=None):
            tk.Label(
                parent, text=label, font=("Arial", 9, "bold"),
                bg=WHITE, fg=TEXT
            ).pack(anchor="w", padx=14, pady=(5, 3))
            entry = tk.Entry(
                parent, textvariable=variable, font=("Arial", 10),
                relief="solid", bd=1, bg="#F8FBFF", fg=TEXT,
                width=width
            )
            entry.pack(fill="x", padx=14, ipady=6)
            return entry

        # ---------- Journey details ----------
        journey = section(left, "📍  Journey Details")
        field(journey, "Pickup Location", pickup_var)
        field(journey, "Drop-off Location", dropoff_var)

        date_time = tk.Frame(journey, bg=WHITE)
        date_time.pack(fill="x", padx=14, pady=(8, 14))
        date_col = tk.Frame(date_time, bg=WHITE)
        date_col.pack(side="left", fill="x", expand=True, padx=(0, 6))
        time_col = tk.Frame(date_time, bg=WHITE)
        time_col.pack(side="left", fill="x", expand=True, padx=6)
        driver_col = tk.Frame(date_time, bg=WHITE)
        driver_col.pack(side="left", fill="x", expand=True, padx=(6, 0))

        tk.Label(
            date_col, text="Travel Date", bg=WHITE, fg=TEXT,
            font=("Arial", 9, "bold")
        ).pack(anchor="w", pady=(0, 4))
        date_entry = tk.Entry(
            date_col, textvariable=date_var, state="readonly",
            readonlybackground="#F8FBFF", font=("Arial", 10),
            relief="solid", bd=1
        )
        date_entry.pack(fill="x", ipady=6)
        tk.Button(
            date_col, text="📅 Choose Date",
            command=lambda: self.open_calendar(date_var),
            bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
            font=("Arial", 8, "bold"), pady=7
        ).pack(fill="x", pady=(5, 0))

        tk.Label(
            time_col, text="Travel Time", bg=WHITE, fg=TEXT,
            font=("Arial", 9, "bold")
        ).pack(anchor="w", pady=(0, 4))
        time_entry = tk.Entry(
            time_col, textvariable=time_var, state="readonly",
            readonlybackground="#F8FBFF", font=("Arial", 10),
            relief="solid", bd=1
        )
        time_entry.pack(fill="x", ipady=6)
        tk.Button(
            time_col, text="◷ Select Time",
            command=lambda: self.open_clock(time_var),
            bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
            font=("Arial", 8, "bold"), pady=7
        ).pack(fill="x", pady=(5, 0))

        # ---------- Vehicle cards with drawn illustrations ----------
        vehicles = section(left, "🚘  Choose Your Vehicle")
        vehicle_row = tk.Frame(vehicles, bg=WHITE)
        vehicle_row.pack(fill="x", padx=10, pady=(2, 12))

        vehicle_data = [
            ("Bike", "Two-wheeler", "Base fare: NPR 250", "#EAF4FF"),
            ("Car", "Standard sedan", "Base fare: NPR 500", "#EAF8F1"),
            ("Premium Car", "Comfort ride", "Base fare: NPR 900", "#FFF4E8"),
        ]
        vehicle_cards = {}
        vehicle_marks = {}

        def draw_vehicle(canvas, kind, color):
            canvas.delete("all")
            # simple vector vehicle illustrations; no external image files needed
            if kind == "Bike":
                canvas.create_oval(23, 48, 57, 82, outline=NAVY, width=3)
                canvas.create_oval(111, 48, 145, 82, outline=NAVY, width=3)
                canvas.create_line(40, 65, 73, 36, 122, 65, 40, 65,
                                  fill=color, width=5, smooth=True)
                canvas.create_line(73, 36, 92, 35, fill=NAVY, width=3)
                canvas.create_line(92, 35, 111, 49, fill=NAVY, width=3)
                canvas.create_line(66, 35, 60, 24, fill=NAVY, width=3)
                canvas.create_line(60, 24, 79, 24, fill=NAVY, width=3)
                canvas.create_line(81, 35, 91, 17, fill=NAVY, width=3)
                canvas.create_oval(76, 7, 95, 26, fill="#F4C9A8", outline=NAVY)
            else:
                canvas.create_oval(22, 56, 55, 88, fill=NAVY, outline=NAVY)
                canvas.create_oval(112, 56, 145, 88, fill=NAVY, outline=NAVY)
                canvas.create_polygon(
                    18, 61, 32, 39, 55, 29, 111, 29, 133, 48,
                    151, 57, 151, 72, 18, 72,
                    fill=color, outline=NAVY, width=2
                )
                canvas.create_polygon(
                    43, 38, 59, 32, 82, 32, 82, 52, 34, 52,
                    fill="#D9EDFF", outline=NAVY
                )
                canvas.create_polygon(
                    88, 32, 108, 32, 126, 49, 88, 52,
                    fill="#D9EDFF", outline=NAVY
                )
                canvas.create_line(18, 62, 151, 62, fill=NAVY, width=2)
                canvas.create_oval(27, 61, 50, 84, fill="#DCE6F1", outline=NAVY, width=2)
                canvas.create_oval(117, 61, 140, 84, fill="#DCE6F1", outline=NAVY, width=2)
                if kind == "Premium Car":
                    canvas.create_line(28, 55, 140, 55, fill="#D6A84B", width=3)
                    canvas.create_polygon(57, 28, 108, 28, 125, 48, 57, 48,
                                          fill="#DCEBFA", outline=NAVY)
            canvas.create_text(
                83, 95, text="YATRASATHI", fill=GREY,
                font=("Arial", 6, "bold")
            )

        def select_vehicle(kind):
            vehicle_var.set(kind)
            fare_var.set(f"{vehicle_prices[kind]:.2f}")
            for name, card in vehicle_cards.items():
                selected = name == kind
                card.config(
                    highlightbackground=BLUE if selected else BORDER,
                    highlightthickness=2 if selected else 1
                )
                vehicle_marks[name].config(
                    text="● Selected" if selected else "○ Select",
                    fg=BLUE if selected else GREY
                )

        for name, subtitle, price_text, tint in vehicle_data:
            card = tk.Frame(
                vehicle_row, bg=WHITE, highlightbackground=BORDER,
                highlightthickness=1, cursor="hand2"
            )
            card.pack(side="left", fill="both", expand=True, padx=4)
            vehicle_cards[name] = card

            art = tk.Canvas(
                card, width=165, height=105, bg=tint,
                highlightthickness=0
            )
            art.pack(fill="x", padx=5, pady=(5, 2))
            draw_vehicle(art, name, BLUE if name != "Premium Car" else "#D6A84B")

            tk.Label(
                card, text=name, bg=WHITE, fg=NAVY,
                font=("Arial", 10, "bold")
            ).pack(pady=(3, 0))
            tk.Label(
                card, text=subtitle, bg=WHITE, fg=GREY,
                font=("Arial", 8)
            ).pack()
            tk.Label(
                card, text=price_text, bg=WHITE, fg=GREEN,
                font=("Arial", 8, "bold")
            ).pack(pady=(2, 0))
            mark = tk.Label(
                card, text="○ Select", bg=WHITE, fg=GREY,
                font=("Arial", 8, "bold")
            )
            mark.pack(pady=(3, 8))
            vehicle_marks[name] = mark

            for widget in (card, art):
                widget.bind("<Button-1>", lambda event, n=name: select_vehicle(n))
            for widget in card.winfo_children():
                widget.bind("<Button-1>", lambda event, n=name: select_vehicle(n))

        select_vehicle("Car")

        # ---------- Driver selection (visible beside date and time) ----------
        tk.Label(
            driver_col, text="Choose Driver", bg=WHITE, fg=TEXT,
            font=("Arial", 9, "bold")
        ).pack(anchor="w", pady=(0, 4))

        driver_options = ["Select a driver"]
        driver_lookup = {}
        driver_controls = tk.Frame(driver_col, bg=WHITE)
        driver_controls.pack(fill="x")

        driver_box = ttk.Combobox(
            driver_controls,
            textvariable=driver_var,
            values=driver_options,
            state="readonly",
            font=("Arial", 9)
        )
        driver_box.pack(side="left", fill="x", expand=True, ipady=5)

        driver_status = tk.Label(
            driver_col,
            text="Loading drivers...",
            font=("Arial", 7),
            bg=WHITE,
            fg=GREY,
            anchor="w"
        )
        driver_status.pack(fill="x", pady=(4, 0))

        def refresh_driver_options():
            """Reload registered driver accounts from the database."""
            drivers = self.get_drivers() or []
            driver_lookup.clear()
            options = ["Select a driver"]

            for driver in drivers:
                full_name = driver.get("full_name") or "Unnamed Driver"
                driver_id = driver.get("id")
                display = f"{full_name} (ID: {driver_id})"
                options.append(display)
                driver_lookup[display] = driver_id

            driver_box.configure(values=options)

            if len(options) > 1:
                if driver_var.get() not in driver_lookup:
                    driver_var.set("Select a driver")
                driver_status.config(
                    text=f"{len(drivers)} registered driver(s)",
                    fg=GREEN
                )
                driver_box.configure(state="readonly")
            else:
                driver_var.set("Select a driver")
                driver_status.config(
                    text="No drivers registered. Contact admin.",
                    fg=RED
                )
                driver_box.configure(state="disabled")

        tk.Button(
            driver_controls,
            text="↻",
            command=refresh_driver_options,
            bg=BLUE,
            fg=WHITE,
            activebackground=NAVY,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            font=("Arial", 9, "bold"),
            padx=9,
            pady=5
        ).pack(side="left", padx=(5, 0))

        refresh_driver_options()

        # ---------- Fare and summary ----------
        fare_card = section(right, "💰  Fare Details")
        fare_entry = field(fare_card, "Estimated Fare (NPR)", fare_var)
        fare_entry.configure(state="readonly", readonlybackground="#F1F6FC")
        field(fare_card, "Promo Code", promo_var)

        tk.Label(
            fare_card, text="🎁 Enter YATRA to receive a discount.",
            font=("Arial", 8, "bold"), bg=WHITE, fg=GREEN
        ).pack(anchor="w", padx=14, pady=(8, 2))

        discount_label = tk.Label(
            fare_card, text="Discount: NPR 0.00",
            font=("Arial", 9, "bold"), bg=WHITE, fg=GREEN
        )
        discount_label.pack(anchor="w", padx=14, pady=5)

        summary = section(right, "📋  Booking Summary")
        tk.Label(
            summary, text="Final estimated fare",
            font=("Arial", 9), bg=WHITE, fg=GREY
        ).pack(anchor="w", padx=14, pady=(8, 2))
        summary_fare = tk.Label(
            summary, text="NPR 500.00",
            font=("Arial", 21, "bold"), bg=WHITE, fg=GREEN
        )
        summary_fare.pack(anchor="w", padx=14, pady=(0, 7))

        summary_vehicle = tk.Label(
            summary, text="Vehicle: Car",
            font=("Arial", 9), bg=WHITE, fg=TEXT
        )
        summary_vehicle.pack(anchor="w", padx=14, pady=(0, 3))
        summary_driver = tk.Label(
            summary, text="Driver: Not selected",
            font=("Arial", 9), bg=WHITE, fg=TEXT
        )
        summary_driver.pack(anchor="w", padx=14, pady=(0, 3))
        tk.Label(
            summary, text="Fare depends on selected vehicle",
            font=("Arial", 8), bg=WHITE, fg=GREY
        ).pack(anchor="w", padx=14, pady=(0, 10))

        def calculate_fare(show_message=True):
            try:
                fare = float(fare_var.get())
                if fare <= 0:
                    raise ValueError
            except ValueError:
                if show_message:
                    messagebox.showerror(
                        "Invalid Fare",
                        "The selected vehicle has an invalid fare. Please select a vehicle again."
                    )
                return False

            code = promo_var.get().strip().upper()
            if code and code != "YATRA":
                if show_message:
                    messagebox.showwarning(
                        "Invalid Promo Code",
                        "Please enter YATRA or clear the promo code."
                    )
                return False

            discount = 0.0
            if code == "YATRA":
                if fare >= 900:
                    discount = 100
                elif fare >= 700:
                    discount = 75
                elif fare >= 500:
                    discount = 50
                elif fare >= 300:
                    discount = 30
                else:
                    discount = 10

            final = fare - discount
            discount_var.set(f"{discount:.2f}")
            final_fare_var.set(f"{final:.2f}")
            discount_label.config(text=f"Discount: NPR {discount:.2f}")
            summary_fare.config(text=f"NPR {final:.2f}")
            summary_vehicle.config(text=f"Vehicle: {vehicle_var.get()}")

            if code == "YATRA" and show_message:
                messagebox.showinfo(
                    "Promo Applied",
                    f"YATRA applied successfully! You saved NPR {discount:.2f}."
                )
            return True

        # Keep the fare summary current while the customer edits the fare.
        fare_var.trace_add("write", lambda *args: calculate_fare(False))

        tk.Button(
            fare_card, text="🎁 APPLY PROMO CODE",
            command=calculate_fare, bg=BLUE, fg=WHITE,
            relief="flat", cursor="hand2",
            font=("Arial", 9, "bold"), pady=9
        ).pack(fill="x", padx=14, pady=(6, 13))

        def update_vehicle_summary(*args):
            summary_vehicle.config(text=f"Vehicle: {vehicle_var.get()}")
        vehicle_var.trace_add("write", update_vehicle_summary)

        def update_driver_summary(*args):
            selected_driver = driver_var.get()
            if selected_driver in driver_lookup:
                summary_driver.config(text=f"Driver: {selected_driver}")
            else:
                summary_driver.config(text="Driver: Not selected")

        driver_var.trace_add("write", update_driver_summary)

        def save_booking():
            pickup = pickup_var.get().strip()
            dropoff = dropoff_var.get().strip()
            travel_date = date_var.get().strip()
            travel_time = time_var.get().strip()

            if not all((pickup, dropoff, travel_date, travel_time)):
                messagebox.showwarning(
                    "Missing Details",
                    "Please enter pickup, drop-off, travel date and time."
                )
                return

            if pickup.casefold() == dropoff.casefold():
                messagebox.showwarning(
                    "Invalid Journey",
                    "Pickup and drop-off locations cannot be the same."
                )
                return

            try:
                chosen_date = datetime.strptime(travel_date, "%Y-%m-%d").date()
                chosen_time = datetime.strptime(travel_time, "%H:%M").time()
                fare = float(fare_var.get())

                if chosen_date < date.today():
                    raise ValueError("Travel date cannot be in the past.")
                if chosen_date == date.today() and chosen_time <= datetime.now().time():
                    raise ValueError("Please select a future travel time.")
                if fare <= 0:
                    raise ValueError("The selected vehicle fare must be greater than zero.")
            except ValueError as error:
                messagebox.showerror("Check Booking Details", str(error))
                return

            if not calculate_fare(False):
                return

            promo_code = promo_var.get().strip().upper()
            chosen_driver = driver_lookup.get(driver_var.get())

            # If registered drivers exist, require the customer to choose one.
            if driver_lookup and chosen_driver is None:
                messagebox.showwarning(
                    "Choose a Driver",
                    "Please select a registered driver before confirming your booking."
                )
                driver_box.focus_set()
                return

            discount = float(discount_var.get())

            result = self.run_query(
                """
                INSERT INTO booking
                (
                    customer_id, pickup_location, dropoff_location,
                    travel_date, travel_time, status, driver_id,
                    estimated_fare, discount_amount, promo_code,
                    vehicle_type, distance_km
                )
                VALUES (%s, %s, %s, %s, %s, 'Pending', %s, %s, %s, %s, %s, %s)
                """,
                (
                    self.user_id, pickup, dropoff, travel_date, travel_time,
                    chosen_driver, fare, discount,
                    promo_code if promo_code else None,
                    vehicle_var.get(), 0
                )
            )

            if result:
                messagebox.showinfo(
                    "Booking Successful",
                    "Your taxi booking has been saved successfully!\n\n"
                    f"Vehicle: {vehicle_var.get()}\n"
                    f"Estimated Fare: NPR {fare:.2f}\n"
                    f"Discount: NPR {discount:.2f}\n"
                    f"Final Fare: NPR {float(final_fare_var.get()):.2f}\n"
                    "Status: Pending"
                )
                self.my_bookings_page()

        tk.Label(
            right, text="Ready for your journey?",
            font=("Arial", 10, "bold"), bg=LIGHT_BLUE, fg=NAVY
        ).pack(anchor="w", pady=(1, 5))
        tk.Button(
            right, text="✓  CONFIRM TAXI BOOKING",
            command=save_booking, font=("Arial", 10, "bold"),
            bg=GREEN, fg=WHITE, activebackground="#087A56",
            activeforeground=WHITE, relief="flat",
            cursor="hand2", pady=13
        ).pack(fill="x")

        tk.Label(
            right, text="🔒 Online payment is not included.",
            font=("Arial", 8), bg=LIGHT_BLUE, fg=GREY
        ).pack(anchor="w", pady=8)

        self.refresh_theme()

    # ======================================================
    # MY BOOKINGS PAGE
    # ======================================================

    def my_bookings_page(self):

        self.clear_page()

        self.page_heading(
            "📋 My Bookings",
            "View all your taxi booking details and statuses."
        )

        card = self.create_card(
            self.page_area,
            "Booking History"
        )
        card.pack(fill="both", expand=True)

        columns = (
            "ID", "Pickup", "Drop-off", "Date",
            "Time", "Driver", "Fare", "Status"
        )

        table = ttk.Treeview(
            card,
            columns=columns,
            show="headings",
            height=15
        )

        for column in columns:

            table.heading(column, text=column)
            table.column(
                column,
                width=115,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            card,
            orient="vertical",
            command=table.yview
        )

        table.configure(
            yscrollcommand=scrollbar.set
        )

        table.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(15, 0),
            pady=15
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=15,
            padx=(0, 10)
        )

        bookings = self.get_bookings()

        for booking in bookings:

            fare = booking.get("estimated_fare") or 0

            table.insert(
                "",
                "end",
                values=(
                    booking["booking_id"],
                    booking["pickup_location"],
                    booking["dropoff_location"],
                    booking["travel_date"],
                    str(booking["travel_time"]),
                    booking.get("driver_name") or "Not assigned",
                    f"NPR {float(fare):.2f}",
                    booking["status"]
                )
            )

        if not bookings:

            tk.Label(
                card,
                text="You have not made any bookings yet.",
                font=("Arial", 10),
                bg=WHITE,
                fg=GREY
            ).pack(pady=15)

        self.refresh_theme()

    # ======================================================
    # UPDATE BOOKING PAGE
    # ======================================================

    def update_booking_page(self):

        self.clear_page()

        self.page_heading(
            "✏️ Update Booking",
            "Change the details of your pending taxi booking."
        )

        bookings = [
            item for item in self.get_bookings()
            if item["status"] == "Pending"
        ]

        if not bookings:

            card = self.create_card(self.page_area)
            card.pack(fill="x")

            tk.Label(
                card,
                text="No pending bookings are available to update.",
                font=("Arial", 11),
                bg=WHITE,
                fg=GREY
            ).pack(padx=20, pady=25)

            return

        card = self.create_card(
            self.page_area,
            "Select Your Booking"
        )
        card.pack(fill="x", pady=(0, 15))

        booking_options = {}
        names = []

        for item in bookings:

            name = (
                f'Booking #{item["booking_id"]} - '
                f'{item["pickup_location"]} to '
                f'{item["dropoff_location"]}'
            )

            booking_options[name] = item
            names.append(name)

        booking_var = tk.StringVar(value=names[0])

        self.make_label(card, "Choose a booking")

        booking_box = ttk.Combobox(
            card,
            textvariable=booking_var,
            values=names,
            state="readonly"
        )
        booking_box.pack(fill="x", padx=18, pady=(0, 15))

        form = self.create_card(
            self.page_area,
            "Update Journey Details"
        )
        form.pack(fill="x")

        pickup_var = tk.StringVar()
        dropoff_var = tk.StringVar()
        date_var = tk.StringVar()
        time_var = tk.StringVar()

        self.make_label(form, "Pickup Location")
        self.make_entry(form, pickup_var)

        self.make_label(form, "Drop-off Location")
        self.make_entry(form, dropoff_var)

        self.make_label(form, "Travel Date")

        date_row = tk.Frame(form, bg=WHITE)
        date_row.pack(fill="x", padx=18)

        tk.Entry(
            date_row,
            textvariable=date_var,
            font=("Arial", 11),
            state="readonly",
            readonlybackground="#F8FBFF"
        ).pack(side="left", fill="x", expand=True, ipady=8)

        tk.Button(
            date_row,
            text="📅 Calendar",
            command=lambda: self.open_calendar(date_var),
            bg=BLUE,
            fg=WHITE,
            relief="flat",
            padx=10,
            pady=8
        ).pack(side="right", padx=(5, 0))

        self.make_label(form, "Travel Time")

        time_row = tk.Frame(form, bg=WHITE)
        time_row.pack(fill="x", padx=18)

        tk.Entry(
            time_row,
            textvariable=time_var,
            font=("Arial", 11),
            state="readonly",
            readonlybackground="#F8FBFF"
        ).pack(side="left", fill="x", expand=True, ipady=8)

        tk.Button(
            time_row,
            text="🕒 Select Time",
            command=lambda: self.open_clock(time_var),
            bg=BLUE,
            fg=WHITE,
            relief="flat",
            padx=10,
            pady=8
        ).pack(side="right", padx=(5, 0))

        def load_booking(event=None):

            item = booking_options[booking_var.get()]

            pickup_var.set(item["pickup_location"])
            dropoff_var.set(item["dropoff_location"])
            date_var.set(str(item["travel_date"]))
            time_var.set(str(item["travel_time"])[:5])

        def save_update():

            item = booking_options[booking_var.get()]

            pickup = pickup_var.get().strip()
            dropoff = dropoff_var.get().strip()

            if not pickup or not dropoff or not date_var.get() or not time_var.get():

                messagebox.showwarning(
                    "Missing Details",
                    "Please complete all fields."
                )
                return

            if pickup.lower() == dropoff.lower():

                messagebox.showwarning(
                    "Invalid Journey",
                    "Pickup and drop-off cannot be the same."
                )
                return

            try:

                chosen_date = datetime.strptime(
                    date_var.get(),
                    "%Y-%m-%d"
                ).date()

                chosen_time = datetime.strptime(
                    time_var.get(),
                    "%H:%M"
                ).time()

                if chosen_date < date.today():

                    messagebox.showwarning(
                        "Invalid Date",
                        "Please choose today or a future date."
                    )
                    return

                if chosen_date == date.today():

                    if chosen_time <= datetime.now().time():

                        messagebox.showwarning(
                            "Invalid Time",
                            "Please choose a future time."
                        )
                        return

            except ValueError:

                messagebox.showerror(
                    "Invalid Details",
                    "Please select a valid date and time."
                )
                return

            result = self.run_query(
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
                    pickup,
                    dropoff,
                    date_var.get(),
                    time_var.get(),
                    item["booking_id"],
                    self.user_id
                )
            )

            if result:

                messagebox.showinfo(
                    "Updated",
                    "Your booking has been updated."
                )

                self.my_bookings_page()

        booking_box.bind(
            "<<ComboboxSelected>>",
            load_booking
        )

        load_booking()

        self.make_button(
            form,
            "✓ SAVE BOOKING CHANGES",
            save_update,
            GREEN
        ).pack(
            anchor="w",
            padx=18,
            pady=18
        )

        self.refresh_theme()

    # ======================================================
    # CANCEL BOOKING PAGE
    # ======================================================

    def cancel_booking_page(self):

        self.clear_page()

        self.page_heading(
            "❌ Cancel Booking",
            "Cancel a booking that has not yet been accepted."
        )

        bookings = [
            item for item in self.get_bookings()
            if item["status"] == "Pending"
        ]

        card = self.create_card(
            self.page_area,
            "Pending Bookings"
        )
        card.pack(fill="x")

        if not bookings:

            tk.Label(
                card,
                text="There are no pending bookings to cancel.",
                font=("Arial", 11),
                bg=WHITE,
                fg=GREY
            ).pack(padx=20, pady=25)

            return

        booking_options = {}
        names = []

        for item in bookings:

            name = (
                f'Booking #{item["booking_id"]} - '
                f'{item["pickup_location"]} to '
                f'{item["dropoff_location"]}'
            )

            booking_options[name] = item
            names.append(name)

        booking_var = tk.StringVar(value=names[0])

        self.make_label(card, "Choose a booking")

        ttk.Combobox(
            card,
            textvariable=booking_var,
            values=names,
            state="readonly"
        ).pack(fill="x", padx=18, pady=(0, 15))

        def cancel_booking():

            item = booking_options[booking_var.get()]

            answer = messagebox.askyesno(
                "Confirm Cancellation",
                f'Are you sure you want to cancel booking '
                f'#{item["booking_id"]}?'
            )

            if not answer:
                return

            result = self.run_query(
                """
                UPDATE booking
                SET status = 'Cancelled'
                WHERE booking_id = %s
                  AND customer_id = %s
                  AND status = 'Pending'
                """,
                (
                    item["booking_id"],
                    self.user_id
                )
            )

            if result:

                messagebox.showinfo(
                    "Booking Cancelled",
                    "Your booking has been cancelled."
                )

                self.my_bookings_page()

        self.make_button(
            card,
            "CANCEL SELECTED BOOKING",
            cancel_booking,
            RED
        ).pack(
            anchor="w",
            padx=18,
            pady=18
        )

        self.refresh_theme()

    # ======================================================
    # RATE DRIVER PAGE
    # ======================================================

    def rate_driver_page(self):

        self.clear_page()

        self.page_heading(
            "⭐ Rate Driver",
            "Share your experience after completing a journey."
        )

        bookings = [
            item for item in self.get_bookings()
            if item["status"] == "Completed"
            and item["driver_id"] is not None
        ]

        card = self.create_card(
            self.page_area,
            "Completed Trips"
        )
        card.pack(fill="x")

        if not bookings:

            tk.Label(
                card,
                text="No completed trips are available for rating.",
                font=("Arial", 11),
                bg=WHITE,
                fg=GREY
            ).pack(padx=20, pady=25)

            return

        booking_options = {}
        names = []

        for item in bookings:

            name = (
                f'Booking #{item["booking_id"]} - '
                f'{item["driver_name"] or "Driver"}'
            )

            booking_options[name] = item
            names.append(name)

        booking_var = tk.StringVar(value=names[0])
        rating_var = tk.StringVar(value="5")
        feedback_var = tk.StringVar()

        self.make_label(card, "Choose a completed trip")

        ttk.Combobox(
            card,
            textvariable=booking_var,
            values=names,
            state="readonly"
        ).pack(fill="x", padx=18, pady=(0, 15))

        self.make_label(card, "Your Rating")

        ttk.Combobox(
            card,
            textvariable=rating_var,
            values=["1", "2", "3", "4", "5"],
            state="readonly"
        ).pack(fill="x", padx=18, pady=(0, 15))

        self.make_label(card, "Feedback")

        feedback_entry = tk.Entry(
            card,
            textvariable=feedback_var,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        feedback_entry.pack(
            fill="x",
            padx=18,
            ipady=8
        )

        def submit_rating():

            item = booking_options[booking_var.get()]

            booking_id = item["booking_id"]
            driver_id = item["driver_id"]

            existing = self.run_query(
                """
                SELECT rating_id
                FROM driver_rating
                WHERE booking_id = %s
                """,
                (booking_id,),
                True
            )

            if existing:

                messagebox.showwarning(
                    "Already Rated",
                    "You have already rated this trip."
                )
                return

            rating = int(rating_var.get())
            feedback = feedback_var.get().strip()

            result = self.run_query(
                """
                INSERT INTO driver_rating
                (
                    booking_id,
                    customer_id,
                    driver_id,
                    rating,
                    feedback
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    booking_id,
                    self.user_id,
                    driver_id,
                    rating,
                    feedback if feedback else None
                )
            )

            if result:

                messagebox.showinfo(
                    "Thank You",
                    "Your driver rating has been submitted."
                )

                self.dashboard_page()

        self.make_button(
            card,
            "⭐ SUBMIT RATING",
            submit_rating,
            GREEN
        ).pack(
            anchor="w",
            padx=18,
            pady=18
        )

        self.refresh_theme()

    # ======================================================
    # CUSTOMER PROFILE PAGE
    # ======================================================

    def profile_page(self):

        self.clear_page()

        self.page_heading(
            "👤 My Profile",
            "View and update your personal information."
        )

        customer = self.get_customer()

        if not customer:
            messagebox.showerror(
                "Profile Error",
                "Could not load your profile."
            )
            return

        card = self.create_card(
            self.page_area,
            "Personal Information"
        )
        card.pack(fill="x")

        full_name_var = tk.StringVar(
            value=customer.get("full_name") or ""
        )

        address_var = tk.StringVar(
            value=customer.get("address") or ""
        )

        phone_var = tk.StringVar(
            value=customer.get("phone") or ""
        )

        email_var = tk.StringVar(
            value=customer.get("email") or ""
        )

        username_var = tk.StringVar(
            value=customer.get("username") or ""
        )

        self.make_label(card, "Full Name")
        self.make_entry(card, full_name_var)

        self.make_label(card, "Address")
        self.make_entry(card, address_var)

        self.make_label(card, "Phone Number")
        self.make_entry(card, phone_var)

        self.make_label(card, "Email")
        self.make_entry(card, email_var)

        self.make_label(card, "Username")

        username_entry = self.make_entry(
            card,
            username_var
        )
        username_entry.config(state="readonly")

        def save_profile():

            full_name = full_name_var.get().strip()
            address = address_var.get().strip()
            phone = phone_var.get().strip()
            email = email_var.get().strip()

            if not full_name or not address or not phone or not email:

                messagebox.showwarning(
                    "Missing Information",
                    "Please complete all profile fields."
                )
                return

            if "@" not in email or "." not in email:

                messagebox.showwarning(
                    "Invalid Email",
                    "Please enter a valid email address."
                )
                return

            result = self.run_query(
                """
                UPDATE user
                SET full_name = %s,
                    address = %s,
                    phone = %s,
                    email = %s
                WHERE id = %s
                """,
                (
                    full_name,
                    address,
                    phone,
                    email,
                    self.user_id
                )
            )

            if result:

                self.customer_name = full_name

                messagebox.showinfo(
                    "Profile Updated",
                    "Your profile has been updated successfully."
                )

                self.create_layout()
                self.profile_page()

        self.make_button(
            card,
            "✓ UPDATE PROFILE",
            save_profile,
            GREEN
        ).pack(
            anchor="w",
            padx=18,
            pady=20
        )

        self.refresh_theme()

    # ======================================================
    # LOGOUT
    # ======================================================

    def logout(self):

        answer = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if answer:

            self.window.destroy()
            self.root.deiconify()


# ==========================================================
# FUNCTION USED BY AUTH.PY
# ==========================================================

def open_customer_dashboard(root, user_id, username):

    CustomerDashboard(
        root,
        user_id,
        username
    )
