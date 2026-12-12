import keyring
import json
from pathlib import Path
import customtkinter as ctk
from tkinter import messagebox, ttk

from Integration.smartpark_service import SmartParkService


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

NAVY = "#101D32"
TEAL = "#0D9488"
TEAL_HOVER = "#0F766E"
BACKGROUND = "#F1F5F9"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"
RED = "#DC2626"
BORDER = "#E2E8F0"

LOGIN_FILE = Path(__file__).resolve().parent / "login_preferences.json"


class SmartParkApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.service = SmartParkService()

        self.title("SmartPark | Parking Management System")
        self.geometry("1200x780")
        self.minsize(1000, 680)
        self.configure(fg_color=BACKGROUND)

        self.show_login()

    # =====================================
    # GENERAL UI COMPONENTS
    # =====================================

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def label(self, parent, text, size=14,
              color=TEXT, bold=False):

        return ctk.CTkLabel(
            parent,
            text=text,
            text_color=color,
            font=("Segoe UI", size,
                  "bold" if bold else "normal")
        )

    def button(self, parent, text, command,
               color=TEAL):

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            height=42,
            corner_radius=8,
            fg_color=color,
            hover_color=TEAL_HOVER if color == TEAL else "#334155",
            font=("Segoe UI", 14, "bold")
        )

    def entry(self, parent, placeholder, password=False):

        widget = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=44,
            corner_radius=8,
            border_color=BORDER,
            font=("Segoe UI", 14),
            show="*" if password else ""
        )

        widget.pack(fill="x", pady=8)

        return widget

    def dropdown(self, parent, values):

        widget = ctk.CTkComboBox(
            parent,
            values=values or ["No options available"],
            state="readonly",
            height=42,
            border_color=BORDER,
            button_color=TEAL,
            button_hover_color=TEAL_HOVER
        )

        widget.pack(fill="x", pady=8)

        widget.set(
            values[0] if values else "No options available"
        )

        return widget

    def perform(self, operation, success=None, refresh=None):

        try:
            result = operation()

            if success:
                messagebox.showinfo("SmartPark", success)

            if refresh:
                refresh()

            return result

        except Exception as error:
            messagebox.showerror("SmartPark", str(error))

    # =====================================
    # REMEMBER MY EMAIL
    # =====================================


    def saved_emails(self):

        try:
            data = json.loads(
                LOGIN_FILE.read_text(encoding="utf-8")
            )

            emails = data.get("emails", [])

            old_email = data.get("email", "")

            if old_email and old_email not in emails:
                emails.append(old_email)

            return emails

        except (OSError, ValueError, AttributeError):
            return []

    def save_email(self, email, remember):

        email = email.strip().lower()
        emails = self.saved_emails()

        if email in emails:
            emails.remove(email)

        if remember:
            emails.insert(0, email)

        try:
            LOGIN_FILE.write_text(
                json.dumps({"emails": emails}, indent=4),
                encoding="utf-8"
            )

        except OSError:
            messagebox.showwarning(
                "SmartPark",
                "Could not save login preferences."
            )

    def auth_layout(self, heading, subtitle):

        self.clear_window()

        left = ctk.CTkFrame(
            self,
            fg_color=NAVY,
            corner_radius=0,
            width=450
        )

        left.pack(
            side="left",
            fill="both",
            expand=True
        )

        branding = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )

        branding.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.label(
            branding, "P", 72, "#2DD4BF", True
        ).pack()

        self.label(
            branding, "SmartPark", 42, WHITE, True
        ).pack(pady=10)

        self.label(
            branding,
            "SMART PARKING MANAGEMENT",
            13, "#94A3B8", True
        ).pack()

        self.label(
            branding,
            "Find. Reserve. Park.",
            21, WHITE
        ).pack(pady=30)

        right = ctk.CTkFrame(
            self,
            fg_color=BACKGROUND,
            corner_radius=0
        )

        right.pack(
            side="right",
            fill="both",
            expand=True
        )

        card = ctk.CTkFrame(
            right,
            fg_color=WHITE,
            corner_radius=18
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        form = ctk.CTkFrame(
            card,
            fg_color="transparent",
            width=340
        )

        form.pack(
            padx=35,
            pady=35,
            fill="x"
        )

        self.label(
            form, heading, 28, TEXT, True
        ).pack(anchor="w", pady=(0, 8))

        self.label(
            form, subtitle, 14, MUTED
        ).pack(anchor="w", pady=(0, 20))

        return form

    # =====================================
    # LOGIN
    # =====================================


    def show_login(self):

        form = self.auth_layout(
            "Welcome back",
            "Sign in to your SmartPark account"
        )

        saved = self.saved_emails()

        self.label(
            form, "Email address"
        ).pack(anchor="w")

        email = ctk.CTkComboBox(
            form,
            values=saved,
            state="normal",
            height=44,
            corner_radius=8,
            border_color=BORDER,
            button_color=TEAL,
            button_hover_color=TEAL_HOVER,
            dropdown_fg_color=WHITE,
            dropdown_hover_color="#CCFBF1",
            dropdown_text_color=TEXT,
            font=("Segoe UI", 14)
        )

        email.pack(fill="x", pady=8)
        email.set("")

        password = self.entry(
            form, "Password", True
        )

        remember = ctk.BooleanVar(value=True)

        ctk.CTkCheckBox(
            form,
            text="Remember my email",
            variable=remember,
            fg_color=TEAL,
            hover_color=TEAL_HOVER,
            text_color=TEXT
        ).pack(anchor="w", pady=10)

        def select_account(value):

            password.delete(0, "end")

            try:
                saved_password = keyring.get_password(
                    "SmartPark",
                    value.strip().lower()
                )

                if saved_password:
                    password.insert(0, saved_password)

            except keyring.errors.KeyringError:
                pass

            password.focus_set()

        email.configure(command=select_account)

        def login():

            self.service.login(
                email.get(),
                password.get()
            )

            self.save_email(
                email.get(),
                remember.get()
            )

            try:
                account = email.get().strip().lower()

                if remember.get():
                    keyring.set_password(
                        "SmartPark",
                        account,
                        password.get()
                    )
                else:
                    if keyring.get_password("SmartPark", account):
                        keyring.delete_password(
                            "SmartPark", account
                        )

            except keyring.errors.KeyringError:
                messagebox.showwarning(
                    "SmartPark",
                    "Could not save password securely."
                )

            self.show_dashboard()

        self.button(
            form,
            "Sign In",
            lambda: self.perform(login)
        ).pack(fill="x", pady=18)

        ctk.CTkButton(
            form,
            text="Create a new account",
            fg_color="transparent",
            text_color=TEAL,
            hover_color=BACKGROUND,
            command=self.show_register
        ).pack(fill="x")

    def show_register(self):

        form = self.auth_layout(
            "Create account",
            "Start your SmartPark experience"
        )

        name = self.entry(form, "Full name")
        email = self.entry(form, "Email address")
        password = self.entry(form, "Password", True)

        confirm = self.entry(
            form, "Confirm password", True
        )

        remember = ctk.BooleanVar(value=True)

        ctk.CTkCheckBox(
            form,
            text="Remember my email",
            variable=remember,
            fg_color=TEAL,
            hover_color=TEAL_HOVER,
            text_color=TEXT
        ).pack(anchor="w", pady=10)

        def register():

            if password.get() != confirm.get():

                raise ValueError(
                    "Passwords do not match"
                )

            self.service.register(
                name.get(),
                email.get(),
                password.get()
            )

            self.save_email(
                email.get(),
                remember.get()
            )

            messagebox.showinfo(
                "SmartPark",
                "Account created successfully!"
            )

            self.show_login()

        self.button(
            form,
            "Create Account",
            lambda: self.perform(register)
        ).pack(fill="x", pady=18)

        ctk.CTkButton(
            form,
            text="Back to Sign In",
            fg_color="transparent",
            text_color=TEAL,
            hover_color=BACKGROUND,
            command=self.show_login
        ).pack(fill="x")

    # =====================================
    # MAIN DASHBOARD
    # =====================================

    def show_dashboard(self):

        self.clear_window()

        user = self.service.current_user
        self.is_admin = user["role"] == "Admin"

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            fg_color=NAVY,
            corner_radius=0
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        self.label(
            self.sidebar,
            "P  SmartPark",
            25, WHITE, True
        ).pack(pady=(35, 8))

        self.label(
            self.sidebar,
            user["role"].upper() + " PORTAL",
            12, "#2DD4BF", True
        ).pack(pady=(0, 35))

        if self.is_admin:

            navigation = [
                ("Overview", self.admin_overview),
                ("Parking Spaces", self.admin_spaces),
                ("Registered Vehicles", self.admin_vehicles),
                ("All Reservations", self.admin_reservations),
                ("Notifications", self.admin_notifications)
            ]

        else:

            navigation = [
                ("Overview", self.driver_overview),
                ("My Vehicles", self.driver_vehicles),
                ("Book Parking", self.driver_booking),
                ("My Reservations", self.driver_reservations)
            ]

        navigation.append(("Help Center", self.help_center))
        for text, command in navigation:

            ctk.CTkButton(
                self.sidebar,
                text=text,
                command=lambda fn=command: self.perform(fn),
                anchor="w",
                height=46,
                fg_color="transparent",
                hover_color="#24364F",
                text_color=WHITE,
                font=("Segoe UI", 14)
            ).pack(fill="x", padx=14, pady=4)

        self.button(
            self.sidebar,
            "Sign Out",
            self.logout,
            "#334155"
        ).pack(
            side="bottom",
            fill="x",
            padx=18,
            pady=25
        )

        self.main = ctk.CTkFrame(
            self,
            fg_color=BACKGROUND,
            corner_radius=0
        )

        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )

        if self.is_admin:
            self.admin_overview()

        else:
            self.driver_overview()

    def logout(self):

        self.service.logout()
        self.show_login()

    # =====================================
    # PAGE LAYOUT
    # =====================================

    def page(self, title, subtitle):

        for widget in self.main.winfo_children():
            widget.destroy()

        header = ctk.CTkFrame(
            self.main,
            fg_color=WHITE,
            corner_radius=0
        )

        header.pack(fill="x")

        self.label(
            header, title, 26, TEXT, True
        ).pack(
            anchor="w",
            padx=30,
            pady=(20, 3)
        )

        self.label(
            header, subtitle, 13, MUTED
        ).pack(
            anchor="w",
            padx=30,
            pady=(0, 20)
        )

        content = ctk.CTkScrollableFrame(
            self.main,
            fg_color=BACKGROUND,
            corner_radius=0
        )

        content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        return content

    def panel(self, parent, title):

        frame = ctk.CTkFrame(
            parent,
            fg_color=WHITE,
            corner_radius=12
        )

        frame.pack(fill="x", pady=10)

        self.label(
            frame, title, 18, TEXT, True
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 10)
        )

        body = ctk.CTkFrame(
            frame,
            fg_color="transparent"
        )

        body.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        return body

    def stats(self, parent, items):

        row = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        row.pack(fill="x", pady=10)
        value_labels = []

        for title, value, color in items:

            card = ctk.CTkFrame(
                row,
                fg_color=WHITE,
                corner_radius=12
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=5
            )

            self.label(
                card, title, 13, MUTED
            ).pack(
                anchor="w",
                padx=16,
                pady=(18, 4)
            )

            value_label = self.label(
                card, str(value), 34, color, True
            )
            value_label.pack(
                anchor="w",
                padx=16,
                pady=(0, 18)
            )
            value_labels.append(value_label)

        return value_labels

    # =====================================
    # TABLE COMPONENT
    # =====================================

    def table(self, parent, columns, rows):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=36,
            font=("Segoe UI", 11),
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background=NAVY,
            foreground=WHITE,
            font=("Segoe UI", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#CCFBF1")],
            foreground=[("selected", TEXT)]
        )

        wrapper = ctk.CTkFrame(
            parent,
            fg_color=WHITE
        )

        wrapper.pack(fill="x", pady=8)

        tree = ttk.Treeview(
            wrapper,
            columns=columns,
            show="headings",
            height=min(max(len(rows), 4), 10)
        )

        for column in columns:

            tree.heading(
                column,
                text=column.replace("_", " ").title()
            )

            tree.column(
                column,
                width=110,
                minwidth=195 if column in ("deadline","arrival","departure","from_date","to_date") else 105,
                anchor="center"
            )

        for index, row in enumerate(rows):

            tree.insert(
                "",
                "end",
                values=[
                    row.get(c, "") for c in columns
                ],
                tags=(
                    "even" if index % 2 == 0 else "odd",
                )
            )

        tree.tag_configure(
            "even",
            background="#F8FAFC"
        )

        tree.tag_configure(
            "odd",
            background=WHITE
        )

        scrollbar = ttk.Scrollbar(
            wrapper,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        tree.pack(
            fill="both",
            expand=True
        )

        horizontal = ttk.Scrollbar(
            parent,
            orient="horizontal",
            command=tree.xview
        )

        tree.configure(
            xscrollcommand=horizontal.set
        )

        horizontal.pack(fill="x")

        return tree

    def selected_value(self, tree):

        selection = tree.selection()

        if not selection:

            raise ValueError(
                "Please select a record first"
            )

        return tree.set(
            selection[0],
            tree["columns"][0]
        )

    # =====================================
    # PARKING MAP
    # =====================================




    def parking_map(self, parent, spaces, on_refresh=None):

        body = self.panel(
            parent, "Parking Availability"
        )

        legend = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        legend.pack(fill="x", pady=(0, 12))

        colors = {
            "Available": "#059669",
            "Reserved": "#D97706",
            "Occupied": RED
        }

        for status, color in colors.items():

            self.label(
                legend,
                "● " + status,
                13, color, True
            ).pack(side="left", padx=10)

        if not spaces:

            self.label(
                body,
                "No parking spaces have been added.",
                14, MUTED
            ).pack(pady=20)

            return

        parking_grid = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        parking_grid.pack(fill="x")

        for column in range(4):

            parking_grid.grid_columnconfigure(
                column, weight=1, uniform="parking"
            )

        cards = {}
        for index, space in enumerate(spaces):

            color = colors.get(
                space["status"], MUTED
            )

            tile = ctk.CTkFrame(
                parking_grid,
                fg_color=BACKGROUND,
                border_width=2,
                border_color=color,
                corner_radius=10
            )

            tile.grid(
                row=index // 4,
                column=index % 4,
                padx=7,
                pady=7,
                sticky="nsew"
            )

            self.label(
                tile,
                space["space_id"],
                21, TEXT, True
            ).pack(pady=(12, 3))

            self.label(
                tile,
                space["space_type"],
                12, MUTED
            ).pack()

            details = ctk.CTkFrame(tile, fg_color="transparent")
            details.pack(fill="x", padx=4, pady=(6, 12))
            cards[space["space_id"]] = (tile, details)

        previous = {}
        first_run = [True]

        def refresh_cards():
            if not body.winfo_exists():
                return
            schedule = self.service.parking_schedule()
            for sid, (tile, details) in cards.items():
                slots = schedule.get(sid, [])
                if previous.get(sid) == slots:
                    continue
                previous[sid] = slots
                for child in details.winfo_children():
                    child.destroy()
                tile.configure(border_color=colors[slots[0][0] if slots else "Available"])
                if not slots or slots[0][2]:
                    self.label(details, "Available now" if slots else "Available",
                               12, colors["Available"], True).pack()
                for state, period, upcoming in slots:
                    self.label(details, state, 13, colors[state], True).pack(pady=(4, 1))
                    line = self.label(details, period, 12, TEXT)
                    line.configure(justify="center", wraplength=170)
                    line.pack()
            if first_run[0]:
                first_run[0] = False
            elif on_refresh is not None:
                on_refresh()
            self.after(15000, refresh_cards)

        refresh_cards()

    # =====================================
    # DRIVER OVERVIEW
    # =====================================

    def driver_overview(self):

        user = self.service.current_user

        content = self.page(
            "Welcome, " + user["name"],
            "Manage your vehicles and parking reservations"
        )

        vehicles = self.service.get_my_vehicles()
        reservations = self.service.get_my_reservations()
        spaces = self.service.get_all_spaces()

        stat_labels = self.stats(content, [

            (
                "My Vehicles",
                len(vehicles),
                TEAL
            ),

            (
                "Current Bookings",
                sum(
                    r["status"] in ("Reserved", "Active")
                    for r in reservations
                ),
                "#2563EB"
            ),

            (
                "Available Spaces",
                sum(
                    s["status"] == "Available"
                    for s in spaces
                ),
                "#059669"
            )
        ])

        def update_stats():
            latest_vehicles = self.service.get_my_vehicles()
            latest_reservations = self.service.get_my_reservations()
            latest_spaces = self.service.get_all_spaces()
            values = [
                len(latest_vehicles),
                sum(r["status"] in ("Reserved", "Active") for r in latest_reservations),
                sum(s["status"] == "Available" for s in latest_spaces)
            ]
            for lbl, val in zip(stat_labels, values):
                lbl.configure(text=str(val))

        self.parking_map(content, spaces, on_refresh=update_stats)

        self.button(
            content,
            "Book a Parking Space",
            self.driver_booking
        ).pack(anchor="w", pady=15)

    # =====================================
    # DRIVER VEHICLES
    # =====================================

    def help_center(self):
        page = self.page("Help Center", "SmartPark support and booking tips")
        contact = self.panel(page, "For help, contact SmartPark")
        phone = (Path(__file__).with_name("support_phone.txt").read_text(encoding="utf-8-sig").strip()
                 if Path(__file__).with_name("support_phone.txt").exists() else "")
        self.label(contact, "Mobile   " + (phone or "010 1234 5678"),
                   19, TEAL, True).pack(anchor="w", pady=10)
        tips = self.panel(page, "Frequently asked questions")
        for title, answer in [
            ("How do I remove a vehicle?", "In My Vehicles, select a row and choose Remove Vehicle. Finish or cancel open bookings first."),
            ("When does my booking start?", "Hourly bookings use the times you select. Other plans start at check-in on the first date."),
            ("How much is late checkout?", "Each extra hour or part of an hour costs 20 EGP."),
            ("What do the parking cards show?", "Green means available now. Orange shows booked times. Red means a vehicle is checked in.")]:
            self.label(tips, title, 15, NAVY, True).pack(anchor="w", pady=(12, 3))
            line = self.label(tips, answer, 14, MUTED)
            line.configure(wraplength=600, justify="left")
            line.pack(anchor="w", pady=(0, 8))

    def driver_vehicles(self):

        content = self.page(
            "My Vehicles",
            "Register and view your vehicles"
        )

        form = self.panel(
            content, "Register New Vehicle"
        )

        plate = self.entry(
            form, "Plate number"
        )

        vehicle_type = self.dropdown(
            form,
            ["Car", "Motorcycle", "Electric Vehicle"]
        )

        self.button(
            form,
            "Register Vehicle",
            lambda: self.perform(
                lambda: self.service.register_vehicle(
                    plate.get(),
                    vehicle_type.get()
                ),
                "Vehicle registered successfully!",
                self.driver_vehicles
            )
        ).pack(fill="x", pady=10)

        body = self.panel(
            content, "Registered Vehicles"
        )

        tree = self.table(
            body,
            ["plate_number", "vehicle_type"],
            self.service.get_my_vehicles()
        )

        def remove():
            number = self.selected_value(tree)
            if messagebox.askyesno("Remove vehicle",
                    f"Remove {number} from My Vehicles? Your booking history will be kept."):
                self.service.remove_vehicle(number)
                self.driver_vehicles()

        self.button(body, "Remove Vehicle", lambda: self.perform(remove), RED).pack(anchor="e", pady=10)

    # =====================================
    # DRIVER BOOKING
    # =====================================

    def driver_booking(self):

        content = self.page(
            "Book Parking",
            "Choose a vehicle, parking space and pricing plan"
        )

        form = self.panel(
            content, "Reservation Details"
        )

        vehicles = self.service.get_my_vehicles()

        if not vehicles:

            self.label(
                form,
                "Register a vehicle before booking.",
                15, MUTED
            ).pack(pady=15)

            self.button(
                form,
                "Register Vehicle",
                self.driver_vehicles
            ).pack(fill="x")

            return

        self.label(
            form, "Select Vehicle"
        ).pack(anchor="w")

        vehicle = self.dropdown(
            form,
            [v["plate_number"] for v in vehicles]
        )

        from tkcalendar import DateEntry
        from datetime import datetime, timedelta
        from Integration.smartpark_service import DAYS, CAIRO

        self.label(form, "Pricing Strategy").pack(anchor="w")
        pricing = self.dropdown(form, ["Hourly", *DAYS])
        dates = ctk.CTkFrame(form, fg_color="transparent")
        dates.pack(fill="x", pady=6)
        today = datetime.now(CAIRO).date()

        def calendar_field(title):
            box = ctk.CTkFrame(dates, fg_color="transparent")
            box.pack(side="left", expand=True, fill="x", padx=5)
            label = self.label(box, title)
            label.pack(anchor="w")
            picker = DateEntry(box, date_pattern="dd/mm/yyyy", mindate=today,
                               state="readonly", font=("Segoe UI", 13),
                               background=TEAL, foreground=WHITE)
            picker.pack(fill="x", pady=7)
            return box, label, picker

        _, start_label, start = calendar_field("Reservation date")
        end_box, _, end = calendar_field("To date")
        times = ctk.CTkFrame(dates, fg_color="transparent")
        choices = [f"{h%12 or 12:02}:00 {'AM' if h<12 else 'PM'}" for h in range(24)]
        choices.append("12:00 AM (+1 day)")

        def time_field(title, values):
            box = ctk.CTkFrame(times, fg_color="transparent")
            box.pack(side="left", expand=True, fill="x", padx=5)
            self.label(box, title).pack(anchor="w")
            return self.dropdown(box, values)

        first = time_field("From", choices[:-1])
        last = time_field("To", choices[1:])
        first.set(choices[17])
        last.set(choices[18])
        hint = self.label(form, "", 13, MUTED)
        hint.pack(anchor="w", pady=6)
        self.label(form, "Available parking spaces").pack(anchor="w")
        space = self.dropdown(form, [])
        fee = self.label(form, "", 18, TEAL, True)
        fee.pack(pady=10)

        def inputs():
            return (vehicle.get(), pricing.get(), start.get_date(), end.get_date(),
                    choices.index(first.get()), choices.index(last.get()))

        def update(*args):
            try:
                available, cost, hours, *_ = self.service.quote(*inputs())
                fee.configure(text=f"{hours} hour{'s' if hours != 1 else ''}    |    {cost:,.2f} EGP", text_color=TEAL)
            except ValueError as exc:
                available = []
                fee.configure(text=str(exc), text_color=RED)
            space.configure(values=available or ["No available spaces"])
            space.set(available[0] if available else "No available spaces")

        def layout(*args):
            plan = pricing.get()
            times.pack_forget()
            end_box.pack_forget()
            if plan == "Hourly":
                start_label.configure(text="Reservation date")
                times.pack(side="left", fill="x", expand=True)
                hint.configure(text="Cairo time  •  20 EGP per hour  •  Each started extra hour costs 20 EGP")
            else:
                start_label.configure(text="From date")
                end_box.pack(side="left", fill="x", expand=True, padx=5)
                days = DAYS[plan]
                end.set_date(start.get_date()+timedelta(days=days))
                discount = {"Daily":10,"Weekly":20,"Monthly":30}[plan]
                hint.configure(text=f"{discount}% off  •  {days} day(s) per unit  •  Time starts at check-in on the first date")
            update()

        def change_start(value):
            last.set(choices[choices.index(value)+1])
            update()

        first.configure(command=change_start)
        last.configure(command=update)
        start.bind("<<DateEntrySelected>>", layout)
        end.bind("<<DateEntrySelected>>", update)
        pricing.configure(command=layout)
        vehicle.configure(command=update)
        if datetime.now(CAIRO).hour >= 17:
            start.set_date(today+timedelta(days=1))
        layout()

        def reserve():
            rid = self.service.reserve_space(space.get(), *inputs())
            messagebox.showinfo(
                "Reservation Confirmed",
                f"Reservation #{rid} created!"
            )
            self.driver_reservations()

        self.button(form, "Confirm Reservation", lambda: self.perform(reserve)).pack(fill="x", pady=6)

    def driver_reservations(self):

        content = self.page(
            "My Reservations",
            "Manage your current and previous bookings"
        )

        body = self.panel(
            content, "Reservation History"
        )

        tree = self.table(
            body,
            [
                "reservation_id",
                "plate_number",
                "space_id",
                "pricing_type",
                "status", "from_date", "to_date", "deadline",
                "hours", "extra_fee", "total_fee", "arrival", "departure"
            ],
            self.service.get_my_reservations()
        )

        actions = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        actions.pack(fill="x", pady=15)

        def confirm_checkout_dialog(base, due, now, extra):
            dialog = ctk.CTkToplevel(self)
            dialog.title("Confirm Checkout")
            dialog.geometry("430x380")
            dialog.resizable(False, False)
            dialog.configure(fg_color=BACKGROUND)
            dialog.transient(self)
            dialog.grab_set()

            card = ctk.CTkFrame(dialog, fg_color=WHITE, corner_radius=12)
            card.pack(fill="both", expand=True, padx=18, pady=18)

            self.label(card, "Checkout Summary", 20, TEXT, True).pack(anchor="w", padx=20, pady=(18, 10))

            from Integration.smartpark_service import display
            summary = (
                f"Booked fee:    {base:,.2f} EGP\n"
                f"Deadline:      {display(due)}\n"
                f"Checkout:      {display(now)}\n"
                f"Extra hours:   {int(extra / 20)}\n"
                f"Extra fee:     {extra:,.2f} EGP"
            )
            info = self.label(card, summary, 13, TEXT)
            info.configure(justify="left")
            info.pack(anchor="w", padx=20, pady=(0, 10))

            self.label(card, f"Total:  {base + extra:,.2f} EGP", 18, TEAL, True).pack(anchor="w", padx=20, pady=(0, 16))

            confirmed = [False]

            def confirm():
                confirmed[0] = True
                dialog.destroy()

            btns = ctk.CTkFrame(card, fg_color="transparent")
            btns.pack(fill="x", padx=20, pady=(0, 16))
            self.button(btns, "Confirm Checkout", confirm, TEAL).pack(side="left", expand=True, fill="x", padx=(0, 6))
            self.button(btns, "Cancel", dialog.destroy, "#334155").pack(side="left", expand=True, fill="x", padx=(6, 0))

            dialog.wait_window()
            return confirmed[0]

        def action(operation, message):

            reservation_id = int(
                self.selected_value(tree)
            )

            from Integration.smartpark_service import display
            if operation == self.service.check_out:
                base, due, now, extra = self.service.checkout_preview(reservation_id)
                if not confirm_checkout_dialog(base, due, now, extra):
                    return
                operation(reservation_id, extra)
                message += f"\nTotal fee   {base+extra:,.2f} EGP"
            elif operation == self.service.check_in:
                message += "\nCheck out by " + display(operation(reservation_id))
            else:
                operation(reservation_id)

            messagebox.showinfo(
                "SmartPark", message
            )

            self.driver_reservations()

        buttons = [
            (
                "Check In",
                self.service.check_in,
                "Check-in successful!",
                TEAL
            ),

            (
                "Check Out",
                self.service.check_out,
                "Check-out successful!",
                NAVY
            ),

            (
                "Cancel Booking",
                self.service.cancel_reservation,
                "Reservation cancelled!",
                RED
            )
        ]

        for title, operation, message, color in buttons:

            self.button(
                actions,
                title,
                lambda op=operation, msg=message:
                    self.perform(
                        lambda: action(op, msg)
                    ),
                color
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=5
            )

    # =====================================
    # ADMIN OVERVIEW
    # =====================================

    def admin_overview(self):

        content = self.page(
            "Admin Dashboard",
            "Monitor and manage the parking system"
        )

        data = self.service.get_dashboard()

        stat_labels = self.stats(content, [

            (
                "Total Spaces",
                data["total"],
                NAVY
            ),

            (
                "Available",
                data["available"],
                "#059669"
            ),

            (
                "Reserved",
                data["reserved"],
                "#D97706"
            ),

            (
                "Occupied",
                data["occupied"],
                RED
            )
        ])

        def update_stats():
            latest = self.service.get_dashboard()
            for lbl, key in zip(stat_labels, ("total", "available", "reserved", "occupied")):
                lbl.configure(text=str(latest[key]))

        self.parking_map(
            content,
            self.service.get_all_spaces(),
            on_refresh=update_stats
        )

        self.button(
            content,
            "Refresh Dashboard",
            self.admin_overview
        ).pack(anchor="w", pady=15)

    # =====================================
    # ADMIN PARKING MANAGEMENT
    # =====================================

    def admin_spaces(self):

        content = self.page(
            "Parking Spaces",
            "Add, remove and monitor parking spaces"
        )

        form = self.panel(
            content, "Add Parking Space"
        )

        space_id = self.entry(
            form, "Space ID e.g. A01"
        )

        space_type = self.dropdown(
            form,
            ["Standard", "Motorcycle", "EV Charging"]
        )

        self.button(
            form,
            "Add Space",
            lambda: self.perform(
                lambda: self.service.add_space(
                    space_id.get(),
                    space_type.get()
                ),
                "Parking space added!",
                self.admin_spaces
            )
        ).pack(fill="x", pady=10)

        body = self.panel(
            content, "All Parking Spaces"
        )

        tree = self.table(
            body,
            ["space_id", "space_type", "status"],
            self.service.get_all_spaces()
        )

        self.button(
            body,
            "Remove Selected Space",
            lambda: self.perform(
                lambda: self.service.remove_space(
                    str(self.selected_value(tree))
                ),
                "Parking space removed!",
                self.admin_spaces
            ),
            RED
        ).pack(anchor="w", pady=12)

    # =====================================
    # ADMIN VEHICLES
    # =====================================

    def admin_vehicles(self):

        content = self.page(
            "Registered Vehicles",
            "View all vehicles registered in SmartPark"
        )

        body = self.panel(
            content, "Vehicle Records"
        )

        self.table(
            body,
            [
                "plate_number",
                "user_id",
                "vehicle_type"
            ],
            self.service.get_all_vehicles()
        )

    # =====================================
    # ADMIN RESERVATIONS
    # =====================================

    def admin_reservations(self):

        content = self.page(
            "All Reservations",
            "Monitor all parking transactions"
        )

        body = self.panel(
            content, "Reservation Records"
        )

        self.table(
            body,
            [
                "reservation_id",
                "user_id",
                "plate_number",
                "space_id",
                "pricing_type",
                "status", "from_date", "to_date", "deadline",
                "hours", "extra_fee", "total_fee", "arrival", "departure"
            ],
            self.service.get_all_reservations()
        )

    # =====================================
    # ADMIN NOTIFICATIONS
    # =====================================

    def admin_notifications(self):

        content = self.page(
            "Notifications",
            "Parking status updates from Observer Pattern"
        )

        body = self.panel(
            content, "System Activity"
        )

        notifications = self.service.get_notifications()

        if not notifications:

            self.label(
                body,
                "No notifications yet.",
                14, MUTED
            ).pack(pady=15)

        for notification in reversed(notifications):

            item = ctk.CTkFrame(
                body,
                fg_color=BACKGROUND,
                corner_radius=8
            )

            item.pack(fill="x", pady=5)

            self.label(
                item,
                "●  " + notification,
                14, TEXT
            ).pack(
                anchor="w",
                padx=15,
                pady=14
            )

        self.button(
            content,
            "Refresh Notifications",
            self.admin_notifications
        ).pack(anchor="w", pady=10)


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    app = SmartParkApp()
    app.mainloop()