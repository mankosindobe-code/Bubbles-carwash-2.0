
import flet as ft
import json
import os
from datetime import datetime, date

# =====================================================
# BUBBLES 2.0
# ENKOSI SOFTWARE DEVELOPERS
# Created by Enkosi Ndobe
# =====================================================

APP_NAME = "BUBBLES 2.0"
DATA_FILE = "bubbles2_data.json"
RECEIPT_FOLDER = "Bubbles2Receipts"

BLACK = "#111111"
GOLD = "#D4AF37"
WHITE = "#FFFFFF"
GREY = "#777777"
BG = "#F3F3F3"
GREEN = "#16834A"
RED = "#C62828"

DEFAULT_DATA = {
    "business_name": "BUBBLES 2.0",
    "phone": "064 058 5213",
    "slogan": "Wash. Shine. Repeat.",
    "owner": "Enkosi Ndobe",
    "boss_pin": "1234",
    "services": {
        "Small Car": 80,
        "Big Car / SUV": 150,
        "Taxi": 200
    },
    "sales": [],
    "customers": []
}


def load_data():
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        for key, value in DEFAULT_DATA.items():
            if key not in data:
                data[key] = value

        return data

    except (json.JSONDecodeError, OSError):
        return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data):
    temp_file = DATA_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    os.replace(temp_file, DATA_FILE)


def main(page: ft.Page):
    data = load_data()

    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BG
    page.padding = 12
    page.scroll = "auto"

    role = None
    staff_name = ""
    current_screen = "login"

    def notify(message, color=BLACK):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=WHITE),
            bgcolor=color
        )
        page.snack_bar.open = True
        page.update()

    def money(amount):
        return f"R{float(amount):,.2f}"

    def today_sales():
        today = date.today().isoformat()
        return [
            s for s in data["sales"]
            if s.get("date", "") == today
        ]

    def total_revenue(sales):
        return sum(float(s.get("paid", 0)) for s in sales)

    def make_button(label, action, color=BLACK, text_color=WHITE):
        return ft.ElevatedButton(
            label,
            on_click=action,
            bgcolor=color,
            color=text_color,
            height=45
        )

    def header():
        return ft.Container(
            padding=15,
            bgcolor=BLACK,
            border_radius=12,
            content=ft.Column([
                ft.Text(
                    data["business_name"],
                    size=23,
                    weight=ft.FontWeight.BOLD,
                    color=GOLD
                ),
                ft.Text(
                    data["slogan"],
                    color=WHITE,
                    size=12
                ),
                ft.Text(
                    "ENKOSI SOFTWARE DEVELOPERS",
                    size=10,
                    color="#BBBBBB"
                )
            ], spacing=4)
        )

    def navigate(screen):
        nonlocal current_screen
        current_screen = screen
        render()

    def nav_bar():
        buttons = [
            ("HOME", "dashboard"),
            ("NEW SALE", "pos"),
            ("HISTORY", "history"),
            ("CUSTOMERS", "customers"),
            ("ABOUT", "about")
        ]

        if role == "boss":
            buttons.insert(4, ("SERVICES", "services"))
            buttons.insert(5, ("SETTINGS", "settings"))

        return ft.Row(
            [
                ft.TextButton(
                    label,
                    on_click=lambda e, s=screen: navigate(s),
                    style=ft.ButtonStyle(color=BLACK)
                )
                for label, screen in buttons
            ],
            wrap=True,
            spacing=2
        )

    def screen_layout(title, controls):
        page.clean()
        page.add(header())
        page.add(nav_bar())
        page.add(
            ft.Text(
                title,
                size=23,
                weight=ft.FontWeight.BOLD,
                color=BLACK
            )
        )
        page.add(
            ft.Column(
                controls,
                spacing=12,
                scroll=ft.ScrollMode.AUTO
            )
        )
        page.update()

    # =================================================
    # LOGIN
    # =================================================

    def login_screen():
        page.clean()

        pin_field = ft.TextField(
            label="Boss PIN",
            password=True,
            can_reveal_password=True,
            border_color=GOLD
        )

        staff_field = ft.TextField(
            label="Staff member name",
            border_color=GOLD
        )

        def boss_login(e):
            nonlocal role
            if pin_field.value == str(data["boss_pin"]):
                role = "boss"
                notify("Boss login successful", GREEN)
                navigate("dashboard")
            else:
                notify("Incorrect boss PIN", RED)

        def staff_login(e):
            nonlocal role, staff_name
            name = (staff_field.value or "").strip()

            if not name:
                notify("Enter the staff member's name", RED)
                return

            role = "staff"
            staff_name = name
            navigate("dashboard")

        page.add(
            ft.Container(
                bgcolor=BLACK,
                padding=25,
                border_radius=16,
                content=ft.Column([
                    ft.Text(
                        "BUBBLES",
                        size=36,
                        color=GOLD,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "2.0",
                        size=22,
                        color=WHITE
                    ),
                    ft.Text(
                        "PREMIUM CAR WASH MANAGEMENT",
                        color=GOLD,
                        size=11
                    )
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            ),
            ft.Divider(),
            ft.Text("Welcome", size=25, weight=ft.FontWeight.BOLD),
            ft.Text("Choose how you want to enter."),
            ft.Text("BOSS LOGIN", weight=ft.FontWeight.BOLD),
            pin_field,
            make_button("LOGIN AS BOSS", boss_login, GOLD, BLACK),
            ft.Divider(),
            ft.Text("STAFF LOGIN", weight=ft.FontWeight.BOLD),
            staff_field,
            make_button("START AS STAFF", staff_login),
            ft.Divider(),
            ft.Text(
                "Developed by Enkosi Software Developers",
                color=GREY,
                size=11
            )
        )
        page.update()

    # =================================================
    # DASHBOARD
    # =================================================

    def dashboard():
        sales = today_sales()
        revenue = total_revenue(sales)
        cars = len(sales)

        def metric(title, value):
            return ft.Container(
                expand=True,
                bgcolor=BLACK,
                padding=15,
                border_radius=12,
                content=ft.Column([
                    ft.Text(title, color=GOLD, size=12),
                    ft.Text(
                        str(value),
                        color=WHITE,
                        size=23,
                        weight=ft.FontWeight.BOLD
                    )
                ])
            )

        controls = [
            ft.Text(
                f"Welcome, {data['owner'] if role == 'boss' else staff_name}",
                size=16
            ),
            ft.Text(
                "BOSS ACCOUNT" if role == "boss" else "STAFF ACCOUNT",
                color=GOLD,
                weight=ft.FontWeight.BOLD
            ),
            ft.Row([
                metric("TODAY'S REVENUE", money(revenue)),
                metric("CARS WASHED", cars)
            ]),
            ft.Text("QUICK ACTIONS", weight=ft.FontWeight.BOLD),
            make_button("NEW CUSTOMER / SALE", lambda e: navigate("pos"), GOLD, BLACK),
            make_button("VIEW SALES HISTORY", lambda e: navigate("history")),
            make_button("VIEW CUSTOMERS", lambda e: navigate("customers"))
        ]

        if role == "boss":
            controls.extend([
                ft.Divider(),
                ft.Text("BOSS MANAGEMENT", weight=ft.FontWeight.BOLD),
                make_button("MANAGE SERVICES & PRICES", lambda e: navigate("services")),
                make_button("BUSINESS SETTINGS", lambda e: navigate("settings"))
            ])

        controls.extend([
            ft.Divider(),
            ft.Text(
                "BUBBLES 2.0 | " + datetime.now().strftime("%d %B %Y"),
                color=GREY,
                size=11
            )
        ])

        screen_layout("Dashboard", controls)

    # =================================================
    # POINT OF SALE
    # =================================================

    def pos_screen():
        customer = ft.TextField(label="Customer name")
        registration = ft.TextField(label="Vehicle registration")
        service = ft.Dropdown(
            label="Select wash service",
            options=[
                ft.dropdown.Option(name)
                for name in data["services"]
            ],
            value=next(iter(data["services"]), None)
        )
        paid = ft.TextField(
            label="Amount received (R)",
            keyboard_type=ft.KeyboardType.NUMBER
        )

        def complete_sale(e):
            name = (customer.value or "").strip()
            reg = (registration.value or "").strip().upper()

            if not name or not reg:
                notify("Enter customer name and registration", RED)
                return

            if not service.value or service.value not in data["services"]:
                notify("Select a valid service", RED)
                return

            try:
                amount_paid = float(paid.value)
                price = float(data["services"][service.value])
            except (ValueError, TypeError):
                notify("Enter a valid payment amount", RED)
                return

            if amount_paid < price:
                notify("Payment is less than the service price", RED)
                return

            now = datetime.now()

            sale = {
                "id": len(data["sales"]) + 1,
                "customer": name,
                "registration": reg,
                "service": service.value,
                "price": price,
                "paid": amount_paid,
                "change": amount_paid - price,
                "staff": staff_name if role == "staff" else data["owner"],
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S")
            }

            data["sales"].append(sale)

            existing = next(
                (
                    c for c in data["customers"]
                    if c["registration"] == reg
                ),
                None
            )

            if existing:
                existing["name"] = name
                existing["visits"] = existing.get("visits", 0) + 1
            else:
                data["customers"].append({
                    "name": name,
                    "registration": reg,
                    "visits": 1
                })

            save_data(data)

            os.makedirs(RECEIPT_FOLDER, exist_ok=True)

            receipt = (
                "================================\n"
                f"       {data['business_name']}\n"
                "================================\n"
                f"Receipt: {sale['id']}\n"
                f"Date: {sale['date']}\n"
                f"Time: {sale['time']}\n"
                "--------------------------------\n"
                f"Customer: {name}\n"
                f"Vehicle: {reg}\n"
                f"Service: {sale['service']}\n"
                f"Price: {money(price)}\n"
                f"Paid: {money(amount_paid)}\n"
                f"Change: {money(sale['change'])}\n"
                "--------------------------------\n"
                f"Served by: {sale['staff']}\n"
                f"Contact: {data['phone']}\n"
                "Thank you for choosing us!\n"
                "================================\n"
            )

            filename = os.path.join(
                RECEIPT_FOLDER,
                f"Receipt_{sale['id']}_{sale['date']}.txt"
            )

            with open(filename, "w", encoding="utf-8") as f:
                f.write(receipt)

            screen_layout("Sale completed", [
                ft.Text("PAYMENT SUCCESSFUL", color=GREEN, size=19),
                ft.Container(
                    bgcolor=WHITE,
                    padding=15,
                    border_radius=12,
                    content=ft.Text(receipt, selectable=True)
                ),
                ft.Text("Receipt saved in the app's receipt folder.", color=GREEN),
                make_button("NEW SALE", lambda e: navigate("pos"), GOLD, BLACK),
                make_button("RETURN TO DASHBOARD", lambda e: navigate("dashboard"))
            ])

        screen_layout("New Sale", [
            ft.Text("Record a customer transaction."),
            customer,
            registration,
            service,
            paid,
            make_button("COMPLETE SALE", complete_sale, GOLD, BLACK)
        ])

    # =================================================
    # SALES HISTORY
    # =================================================

    def history_screen():
        controls = [
            ft.Text(
                f"Total recorded sales: {len(data['sales'])}",
                weight=ft.FontWeight.BOLD
            ),
            ft.Text(
                f"Total payments recorded: {money(total_revenue(data['sales']))}",
                color=GREEN,
                weight=ft.FontWeight.BOLD
            )
        ]

        for sale in reversed(data["sales"][-100:]):
            controls.append(
                ft.Container(
                    bgcolor=WHITE,
                    padding=12,
                    border_radius=10,
                    content=ft.Column([
                        ft.Text(
                            sale.get("customer", "Unknown"),
                            weight=ft.FontWeight.BOLD,
                            size=16
                        ),
                        ft.Text(
                            f"{sale.get('registration', '')} | {sale.get('service', '')}"
                        ),
                        ft.Text(
                            f"Paid: {money(sale.get('paid', 0))}",
                            color=GREEN
                        ),
                        ft.Text(
                            f"{sale.get('date', '')} {sale.get('time', '')} | "
                            f"Staff: {sale.get('staff', '')}",
                            color=GREY,
                            size=11
                        )
                    ])
                )
            )

        if not data["sales"]:
            controls.append(ft.Text("No sales recorded yet."))

        screen_layout("Sales History", controls)

    # =================================================
    # CUSTOMERS
    # =================================================

    def customers_screen():
        controls = [
            ft.Text(
                f"Registered customers: {len(data['customers'])}",
                weight=ft.FontWeight.BOLD
            )
        ]

        for customer in data["customers"]:
            controls.append(
                ft.Container(
                    bgcolor=WHITE,
                    padding=15,
                    border_radius=10,
                    content=ft.Column([
                        ft.Text(customer["name"], weight=ft.FontWeight.BOLD),
                        ft.Text("Vehicle: " + customer["registration"]),
                        ft.Text(
                            "Visits: " + str(customer.get("visits", 1)),
                            color=GOLD
                        )
                    ])
                )
            )

        if not data["customers"]:
            controls.append(ft.Text("No customers registered yet."))

        screen_layout("Customer Management", controls)

    # =================================================
    # SERVICES AND PRICES
    # =================================================

    def services_screen():
        controls = [
            ft.Text("Manage your available wash services.")
        ]

        for name, price in data["services"].items():
            controls.append(
                ft.Container(
                    bgcolor=WHITE,
                    padding=12,
                    border_radius=10,
                    content=ft.Row([
                        ft.Text(name, expand=True, weight=ft.FontWeight.BOLD),
                        ft.Text(money(price), color=GREEN)
                    ])
                )
            )

        new_name = ft.TextField(label="New service name")
        new_price = ft.TextField(
            label="New service price (R)",
            keyboard_type=ft.KeyboardType.NUMBER
        )

        def add_service(e):
            name = (new_name.value or "").strip()

            if not name:
                notify("Enter a service name", RED)
                return

            if name in data["services"]:
                notify("That service already exists", RED)
                return

            try:
                price = float(new_price.value)
                if price <= 0:
                    raise ValueError
            except (ValueError, TypeError):
                notify("Enter a valid price greater than zero", RED)
                return

            data["services"][name] = price
            save_data(data)
            notify("New service added", GREEN)
            services_screen()

        controls.extend([
            ft.Divider(),
            ft.Text("ADD NEW SERVICE", weight=ft.FontWeight.BOLD),
            new_name,
            new_price,
            make_button("ADD SERVICE", add_service, GOLD, BLACK)
        ])

        screen_layout("Services & Pricing", controls)

    # =================================================
    # BUSINESS SETTINGS AND PIN
    # =================================================

    def settings_screen():
        business = ft.TextField(
            label="Business name",
            value=data["business_name"]
        )
        phone = ft.TextField(
            label="Business contact",
            value=data["phone"]
        )
        slogan = ft.TextField(
            label="Business slogan",
            value=data["slogan"]
        )

        old_pin = ft.TextField(
            label="Current boss PIN",
            password=True
        )
        new_pin = ft.TextField(
            label="New boss PIN",
            password=True
        )
        confirm_pin = ft.TextField(
            label="Confirm new PIN",
            password=True
        )

        def save_business(e):
            name = (business.value or "").strip()
            contact = (phone.value or "").strip()

            if not name or not contact:
                notify("Business name and contact are required", RED)
                return

            data["business_name"] = name
            data["phone"] = contact
            data["slogan"] = (slogan.value or "").strip()
            save_data(data)
            notify("Business details updated", GREEN)
            settings_screen()

        def change_pin(e):
            if old_pin.value != str(data["boss_pin"]):
                notify("Current PIN is incorrect", RED)
                return

            if not new_pin.value or len(new_pin.value) < 4:
                notify("New PIN must have at least 4 characters", RED)
                return

            if new_pin.value != confirm_pin.value:
                notify("PIN confirmation does not match", RED)
                return

            data["boss_pin"] = new_pin.value
            save_data(data)
            notify("Boss PIN changed successfully", GREEN)
            settings_screen()

        screen_layout("Business Settings", [
            ft.Text("BUSINESS INFORMATION", weight=ft.FontWeight.BOLD),
            business,
            phone,
            slogan,
            make_button("SAVE BUSINESS DETAILS", save_business, GOLD, BLACK),
            ft.Divider(),
            ft.Text("CHANGE BOSS PIN", weight=ft.FontWeight.BOLD),
            old_pin,
            new_pin,
            confirm_pin,
            make_button("UPDATE BOSS PIN", change_pin, BLACK)
        ])

    # =================================================
    # ABOUT
    # =================================================

    def about_screen():
        screen_layout("About BUBBLES 2.0", [
            ft.Container(
                bgcolor=BLACK,
                padding=20,
                border_radius=12,
                content=ft.Column([
                    ft.Text(
                        "BUBBLES 2.0",
                        size=28,
                        color=GOLD,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "Premium Car Wash Management",
                        color=WHITE
                    ),
                    ft.Divider(color=GOLD),
                    ft.Text("Created by", color=GOLD),
                    ft.Text(
                        "Enkosi Ndobe",
                        color=WHITE,
                        size=20,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text("Enkosi Software Developers", color=WHITE),
                    ft.Text("Contact: 064 058 5213", color=WHITE),
                    ft.Divider(color=GOLD),
                    ft.Text("Built using Python and Flet.", color=WHITE),
                    ft.Text(
                        "AI-assisted development.",
                        color=WHITE
                    ),
                    ft.Text(
                        "All rights reserved to the developer.",
                        color=GOLD,
                        size=11
                    )
                ])
            )
        ])

    # =================================================
    # SCREEN ROUTER
    # =================================================

    def render():
        if current_screen == "login":
            login_screen()
        elif current_screen == "dashboard":
            dashboard()
        elif current_screen == "pos":
            pos_screen()
        elif current_screen == "history":
            history_screen()
        elif current_screen == "customers":
            customers_screen()
        elif current_screen == "services":
            if role == "boss":
                services_screen()
            else:
                navigate("dashboard")
        elif current_screen == "settings":
            if role == "boss":
                settings_screen()
            else:
                navigate("dashboard")
        elif current_screen == "about":
            about_screen()
        else:
            dashboard()

    render()


ft.app(target=main)
