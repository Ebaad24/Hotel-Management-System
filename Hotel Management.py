import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3

import customtkinter as ctk


class HotelManagementApp:
    ROOM_TYPES = {
        "Standard": {"price": 1200.0, "icon": "🛏️"},
        "Deluxe": {"price": 2200.0, "icon": "🏨"},
        "Suite": {"price": 4000.0, "icon": "👑"},
    }

    def __init__(self, root: ctk.CTk):
        self.conn = sqlite3.connect("hotel.db")
        self.cursor = self.conn.cursor()
        
        self.root = root
        self.root.title("Hotel Management System")
        self.root.geometry("1240x760")
        self.root.minsize(1080, 680)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
            room_no TEXT PRIMARY KEY,
            room_type TEXT,
            price REAL,
            status TEXT)""")

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                room_no TEXT,
                customer TEXT,
                room_type TEXT,
                price REAL)""")

        self.conn.commit()

        self.room_no_var = tk.StringVar()
        self.room_type_var = tk.StringVar(value="Standard")
        self.price_var = tk.StringVar(value=f"₹{self.ROOM_TYPES['Standard']['price']:.2f}")
        self.customer_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        self.total_rooms_var = tk.StringVar(value="0")
        self.available_rooms_var = tk.StringVar(value="0")
        self.booked_rooms_var = tk.StringVar(value="0")
        self.revenue_var = tk.StringVar(value="₹0.00")

        self._setup_style()
        self._build_ui()
        self.refresh_all()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_style(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.colors = {
            "bg": "#0B1220",
            "surface": "#131C2E",
            "surface_soft": "#172338",
            "text": "#E5EAF5",
            "muted": "#95A3C0",
            "accent": "#3B82F6",
            "success": "#22C55E",
            "danger": "#EF4444",
            "border": "#24324A",
        }

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Modern.Treeview",
            background=self.colors["surface"],
            fieldbackground=self.colors["surface"],
            foreground=self.colors["text"],
            rowheight=30,
            borderwidth=0,
            relief="flat",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Modern.Treeview.Heading",
            background=self.colors["surface_soft"],
            foreground=self.colors["text"],
            borderwidth=0,
            relief="flat",
            font=("Segoe UI Semibold", 10),
        )
        style.map("Modern.Treeview", background=[("selected", self.colors["accent"])])

    def _build_ui(self):
        shell = ctk.CTkFrame(self.root, fg_color=self.colors["bg"], corner_radius=0)
        shell.pack(fill="both", expand=True)

        header = ctk.CTkFrame(shell, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(
            header,
            text="🏨 Hotel Management",
            text_color=self.colors["text"],
            font=ctk.CTkFont("Segoe UI", 30, "bold"),
        ).pack(side="left")
        ctk.CTkLabel(
            header,
            textvariable=self.status_var,
            text_color=self.colors["muted"],
            font=ctk.CTkFont("Segoe UI", 14),
        ).pack(side="right", pady=(6, 0))

        stats = ctk.CTkFrame(shell, fg_color="transparent")
        stats.pack(fill="x", padx=20, pady=(0, 10))
        self._create_stat_card(stats, "Total Rooms", self.total_rooms_var, 0)
        self._create_stat_card(stats, "Available", self.available_rooms_var, 1)
        self._create_stat_card(stats, "Booked", self.booked_rooms_var, 2)
        self._create_stat_card(stats, "Revenue", self.revenue_var, 3)

        body = ctk.CTkFrame(shell, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        self._build_left_panel(body)
        self._build_right_panel(body)

    def _create_stat_card(self, parent, title, value_var, column):
        card = ctk.CTkFrame(
            parent,
            fg_color=self.colors["surface"],
            corner_radius=16,
            border_width=1,
            border_color=self.colors["border"],
            height=92,
        )
        card.grid(row=0, column=column, sticky="ew", padx=(0, 10 if column < 3 else 0))
        parent.grid_columnconfigure(column, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            text_color=self.colors["muted"],
            font=ctk.CTkFont("Segoe UI", 13),
        ).pack(anchor="w", padx=14, pady=(10, 0))
        ctk.CTkLabel(
            card,
            textvariable=value_var,
            text_color=self.colors["text"],
            font=ctk.CTkFont("Segoe UI", 24, "bold"),
        ).pack(anchor="w", padx=14, pady=(0, 8))

    def _build_left_panel(self, parent):
        left_card = ctk.CTkFrame(
            parent,
            fg_color=self.colors["surface"],
            corner_radius=18,
            border_width=1,
            border_color=self.colors["border"],
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        ctk.CTkLabel(
            left_card,
            text="Operations",
            text_color=self.colors["text"],
            font=ctk.CTkFont("Segoe UI", 20, "bold"),
        ).pack(anchor="w", padx=16, pady=(14, 6))

        form = ctk.CTkScrollableFrame(
            left_card,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#2A3B59",
            scrollbar_button_hover_color="#345083",
        )
        form.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        form.grid_columnconfigure(0, weight=1)

        self._field_label(form, "Room Number", 0)
        self.room_no_entry = ctk.CTkEntry(
            form,
            textvariable=self.room_no_var,
            height=40,
            corner_radius=12,
            border_color=self.colors["border"],
            fg_color="#0E1729",
        )
        self.room_no_entry.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 12))

        self._field_label(form, "Room Type", 2)
        self.type_menu = ctk.CTkOptionMenu(
            form,
            values=list(self.ROOM_TYPES.keys()),
            variable=self.room_type_var,
            command=self._on_room_type_change,
            height=40,
            corner_radius=12,
            fg_color="#EEF2FF",
            text_color="#111827",
            button_color="#C7D2FE",
            button_hover_color="#A5B4FC",
            dropdown_fg_color="#EEF2FF",
            dropdown_text_color="#111827",
            dropdown_hover_color="#C7D2FE",
        )
        self.type_menu.grid(row=3, column=0, sticky="ew", padx=8, pady=(0, 12))

        self._field_label(form, "Price", 4)
        self.price_entry = ctk.CTkEntry(
            form,
            textvariable=self.price_var,
            state="disabled",
            height=40,
            corner_radius=12,
            border_color=self.colors["border"],
            fg_color="#0E1729",
            text_color="#D0D9EA",
        )
        self.price_entry.grid(row=5, column=0, sticky="ew", padx=8, pady=(0, 12))

        self._field_label(form, "Customer Name", 6)
        self.customer_entry = ctk.CTkEntry(
            form,
            textvariable=self.customer_var,
            height=40,
            corner_radius=12,
            border_color=self.colors["border"],
            fg_color="#0E1729",
        )
        self.customer_entry.grid(row=7, column=0, sticky="ew", padx=8, pady=(0, 14))

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.grid(row=8, column=0, sticky="ew", padx=8, pady=(0, 8))
        actions.grid_columnconfigure((0, 1), weight=1)

        self._action_button(actions, "➕  Add Room", self.add_room, 0, 0, self.colors["accent"], "#2563EB")
        self._action_button(actions, "📌  Book Room", self.book_room, 0, 1, "#334155", "#475569")
        self._action_button(actions, "❌  Cancel Booking", self.cancel_booking, 1, 0, self.colors["danger"], "#DC2626")
        self._action_button(actions, "✅  Availability", self.check_availability, 1, 1, self.colors["success"], "#16A34A")
        self._action_button(actions, "🧹  Clear", self.clear_fields, 2, 0, "#1F2937", "#374151")
        self._action_button(actions, "🚪  Exit", self._on_close, 2, 1, "#7C3AED", "#6D28D9")

    def _build_right_panel(self, parent):
        right_card = ctk.CTkFrame(
            parent,
            fg_color=self.colors["surface"],
            corner_radius=18,
            border_width=1,
            border_color=self.colors["border"],
        )
        right_card.grid(row=0, column=1, sticky="nsew")
        right_card.grid_rowconfigure(1, weight=1)
        right_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            right_card,
            text="Live Data",
            text_color=self.colors["text"],
            font=ctk.CTkFont("Segoe UI", 20, "bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        tabs = ctk.CTkTabview(
            right_card,
            corner_radius=14,
            fg_color="#101A2D",
            segmented_button_fg_color="#24324A",
            segmented_button_selected_color=self.colors["accent"],
            segmented_button_selected_hover_color="#2563EB",
            segmented_button_unselected_color="#24324A",
            segmented_button_unselected_hover_color="#304568",
            text_color=self.colors["text"],
        )
        tabs.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        tabs.add("Rooms")
        tabs.add("Reservations")

        self._build_rooms_table(tabs.tab("Rooms"))
        self._build_reservations_table(tabs.tab("Reservations"))

    def _build_rooms_table(self, container):
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        wrapper = ctk.CTkFrame(container, fg_color="transparent")
        wrapper.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        wrapper.grid_rowconfigure(0, weight=1)
        wrapper.grid_columnconfigure(0, weight=1)

        self.rooms_tree = ttk.Treeview(
            wrapper,
            columns=("room_no", "room_type", "price", "status"),
            show="headings",
            style="Modern.Treeview",
        )
        room_scroll = ttk.Scrollbar(wrapper, orient="vertical", command=self.rooms_tree.yview)
        self.rooms_tree.configure(yscrollcommand=room_scroll.set)

        for col, text, width in [
            ("room_no", "Room No", 120),
            ("room_type", "Type", 220),
            ("price", "Price", 140),
            ("status", "Status", 140),
        ]:
            self.rooms_tree.heading(col, text=text)
            self.rooms_tree.column(col, width=width, anchor="center")

        self.rooms_tree.grid(row=0, column=0, sticky="nsew")
        room_scroll.grid(row=0, column=1, sticky="ns")

    def _build_reservations_table(self, container):
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        wrapper = ctk.CTkFrame(container, fg_color="transparent")
        wrapper.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        wrapper.grid_rowconfigure(0, weight=1)
        wrapper.grid_columnconfigure(0, weight=1)

        self.res_tree = ttk.Treeview(
            wrapper,
            columns=("room_no", "customer", "room_type", "price"),
            show="headings",
            style="Modern.Treeview",
        )
        res_scroll = ttk.Scrollbar(wrapper, orient="vertical", command=self.res_tree.yview)
        self.res_tree.configure(yscrollcommand=res_scroll.set)

        for col, text, width in [
            ("room_no", "Room No", 120),
            ("customer", "Customer", 240),
            ("room_type", "Type", 220),
            ("price", "Price", 140),
        ]:
            self.res_tree.heading(col, text=text)
            self.res_tree.column(col, width=width, anchor="center")

        self.res_tree.grid(row=0, column=0, sticky="nsew")
        res_scroll.grid(row=0, column=1, sticky="ns")

    def _field_label(self, parent, text, row):
        ctk.CTkLabel(
            parent,
            text=text,
            text_color=self.colors["muted"],
            font=ctk.CTkFont("Segoe UI", 13),
        ).grid(row=row, column=0, sticky="w", padx=8, pady=(6, 4))

    def _action_button(self, parent, text, command, row, column, color, hover_color):
        button = ctk.CTkButton(
            parent,
            text=text,
            command=command,
            height=42,
            corner_radius=12,
            fg_color=color,
            hover_color=hover_color,
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
        )
        button.grid(row=row, column=column, sticky="ew", padx=4, pady=4)

    def _display_name(self, room_type):
        return f"{self.ROOM_TYPES[room_type]['icon']} {room_type}"

    def _on_close(self):
        self.conn.close()
        self.root.destroy()

    def _set_status(self, text):
        self.status_var.set(text)

    def _on_room_type_change(self, _choice=None):
        selected_type = self.room_type_var.get().strip()
        if selected_type in self.ROOM_TYPES:
            self.price_var.set(f"₹{self.ROOM_TYPES[selected_type]['price']:.2f}")

    def _get_room(self, room_no):
        self.cursor.execute(
            "SELECT room_no, room_type, price, status FROM rooms WHERE room_no = ?",
            (room_no,),
        )
        return self.cursor.fetchone()

    def _reservation_exists(self, room_no):
        self.cursor.execute("SELECT 1 FROM reservations WHERE room_no = ? LIMIT 1", (room_no,))
        return self.cursor.fetchone() is not None

    def add_room(self):
        room_no = self.room_no_var.get().strip()
        if not room_no:
            return messagebox.showerror("Input Error", "Room number is required.")
        if self._get_room(room_no):
            return messagebox.showerror("Duplicate", "Room already exists.")

        room_type = self.room_type_var.get().strip()
        if room_type not in self.ROOM_TYPES:
            return messagebox.showerror("Input Error", "Please select a valid room type.")

        self.cursor.execute(
            "INSERT INTO rooms (room_no, room_type, price, status) VALUES (?, ?, ?, ?)",
            (room_no, room_type, self.ROOM_TYPES[room_type]["price"], "Available"),
        )
        self.conn.commit()
        self.refresh_all()
        self._set_status(f"Added room {room_no}")

    def book_room(self):
        room_no = self.room_no_var.get().strip()
        customer = self.customer_var.get().strip()
        if not room_no or not customer:
            return messagebox.showerror("Input Error", "Room number and customer name are required.")

        room = self._get_room(room_no)
        if not room:
            return messagebox.showerror("Not Found", "Room does not exist.")
        room_no_db, room_type, price, status = room
        if status == "Booked":
            return messagebox.showerror("Unavailable", "Room is already booked.")
        if self._reservation_exists(room_no_db):
            return messagebox.showerror("Unavailable", "Reservation already exists for this room.")

        self.cursor.execute("UPDATE rooms SET status = 'Booked' WHERE room_no = ?", (room_no_db,))
        self.cursor.execute(
            "INSERT INTO reservations (room_no, customer, room_type, price) VALUES (?, ?, ?, ?)",
            (room_no_db, customer, room_type, price),
        )
        self.conn.commit()
        self.refresh_all()
        self._set_status(f"Booked room {room_no} for {customer}")

    def cancel_booking(self):
        room_no = self.room_no_var.get().strip()
        if not room_no:
            return messagebox.showerror("Input Error", "Room number is required.")

        room = self._get_room(room_no)
        if not room:
            return messagebox.showerror("Not Found", "Room does not exist.")
        if room[3] != "Booked":
            return messagebox.showinfo("Info", "Room is already available.")

        self.cursor.execute("UPDATE rooms SET status = 'Available' WHERE room_no = ?", (room_no,))
        self.cursor.execute("DELETE FROM reservations WHERE room_no = ?", (room_no,))
        self.conn.commit()
        self.refresh_all()
        self._set_status(f"Cancelled booking for room {room_no}")

    def check_availability(self):
        self.cursor.execute("SELECT COUNT(*) FROM rooms WHERE status = 'Available'")
        available = self.cursor.fetchone()[0]
        messagebox.showinfo("Availability", f"Available rooms: {available}")

    def clear_fields(self):
        self.room_no_var.set("")
        self.customer_var.set("")
        self.room_type_var.set("Standard")
        self.price_var.set(f"₹{self.ROOM_TYPES['Standard']['price']:.2f}")
        self._set_status("Ready")

    def refresh_all(self):
        self.cursor.execute("SELECT room_no, room_type, price, status FROM rooms ORDER BY room_no")
        rooms = self.cursor.fetchall()

        for item in self.rooms_tree.get_children():
            self.rooms_tree.delete(item)
        for room_no, room_type, price, status in rooms:
            self.rooms_tree.insert(
                "",
                "end",
                values=(
                    room_no,
                    self._display_name(room_type),
                    f"₹{price:.2f}",
                    status,
                ),
            )

        self.cursor.execute(
            "SELECT room_no, customer, room_type, price FROM reservations ORDER BY room_no"
        )
        reservations = self.cursor.fetchall()

        for item in self.res_tree.get_children():
            self.res_tree.delete(item)
        for room_no, customer, room_type, price in reservations:
            self.res_tree.insert(
                "",
                "end",
                values=(
                    room_no,
                    customer,
                    self._display_name(room_type),
                    f"₹{price:.2f}",
                ),
            )

        total_rooms = len(rooms)
        available_rooms = sum(1 for _room_no, _room_type, _price, status in rooms if status == "Available")
        booked_rooms = total_rooms - available_rooms
        revenue = sum(price for _room_no, _room_type, price, status in rooms if status == "Booked")

        self.total_rooms_var.set(str(total_rooms))
        self.available_rooms_var.set(str(available_rooms))
        self.booked_rooms_var.set(str(booked_rooms))
        self.revenue_var.set(f"₹{revenue:.2f}")


if __name__ == "__main__":
    app_root = ctk.CTk()
    app = HotelManagementApp(app_root)
    app_root.mainloop()