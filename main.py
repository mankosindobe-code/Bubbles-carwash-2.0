import flet as ft
import flet_camera as fc
import flet_permission_handler as fph
import base64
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

BLACK = "#202326"
DARK = "#30363B"
WHITE = "#FFFFFF"
GREY = "#737B82"
LIGHT_GREY = "#E8EAED"
BG = "#F4F6F7"
GREEN = "#16834A"
RED = "#C62828"
BLUE = "#247BA0"

DEFAULT_DATA = {
    "business_name": "BUBBLES 2.0",
    "phone": "064 058 5213",
    "slogan": "Wash. Shine. Repeat.",
    "owner": "Enkosi Ndobe",
    "boss_pin": "bubbles123",
    "services": {
        "Small Car": 80,
        "Big Car / SUV": 150,
        "Taxi": 200
    },
    "sales": [],
    "customers": []
}


def copy_defaults():
    return json.loads(json.dumps(DEFAULT_DATA))


def load_data():
    if not os.path.exists(DATA_FILE):
        data = copy_defaults()
        save_data(data)
        return data

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            data = copy_defaults()

        for key, value in DEFAULT_DATA.items():
            if key not in data:
                data[key] = json.loads(json.dumps(value))

        if data.get("boss_pin") == "1234":
            data["boss_pin"] = "bubbles123"

        if not isinstance(data.get("services"), dict):
            data["services"] = copy_defaults()["services"]

        if not isinstance(data.get("sales"), list):
            data["sales"] = []

        if not isinstance(data.get("customers"), list):
            data["customers"] = []

        save_data(data)
        return data

    except (json.JSONDecodeError, OSError, TypeError):
        return copy_defaults()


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
    page.scroll = ft.ScrollMode.AUTO

    role = None
    staff_name = ""
    current_screen = "login"

    # Camera permission service
    permission_handler = fph.PermissionHandler()
    page.services.append(permission_handler)

    # Captured photo stays in memory for now.
    last_licence_photo = None

    # =================================================
    # GENERAL HELPERS
    # =================================================

    def notify(message, color=BLACK):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=WHITE),
            bgcolor=color,
            duration=5000
        )
        page.snack_bar.open = True
        page.update()

    def money(amount):
        try:
            return f"R{float(amount):,.2f}"
        except (ValueError, TypeError):
            return "R0.00"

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
            height=46
        )

    def make_field(label, password=False, number=False):
        return ft.TextField(
            label=label,
            password=password,
            can_reveal_password=password,
            keyboard_type=(
                ft.KeyboardType.NUMBER if number
                else ft.KeyboardType.TEXT
            ),
            border_color=LIGHT_GREY,
            focused_border_color=BLUE
        )

    def header():
        return ft.Container(
            padding=16,
            bgcolor=BLACK,
            border_radius=14,
            content=ft.Column([
                ft.Row([
                    ft.Icon(
                        ft.Icons.LOCAL_CAR_WASH,
                        color=WHITE,
                        size=30
                    ),
                    ft.Column([
                        ft.Text(
                            data["business_name"],
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=WHITE
                        ),
                        ft.Text(
                            data["slogan"],
                            color="#D8DEE2",
                            size=12
                        )
                    ], spacing=2)
                ], spacing=10),
                ft.Text(
                    "ENKOSI SOFTWARE DEVELOPERS",
                    size=10,
                    color="#C5CCD1"
                )
            ], spacing=8)
        )

    def navigate(screen):
        nonlocal current_screen
        current_screen = screen
        render()

    def logout(e=None):
        nonlocal role, staff_name
        role = None
        staff_name = ""
        navigate("login")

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

        controls = [
            ft.TextButton(
                label,
                on_click=lambda e, s=screen: navigate(s),
                style=ft.ButtonStyle(color=BLACK)
            )
            for label, screen in buttons
        ]

        controls.append(
            ft.TextButton(
                "LOG OUT",
                on_click=logout,
                style=ft.ButtonStyle(color=RED)
            )
        )

        return ft.Row(
            controls,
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

        pin_field = make_field("Boss PIN", password=True)
        staff_field = make_field("Staff member name")

        def boss_login(e):
            nonlocal role

            if pin_field.value == str(data["boss_pin"]):
                role = "boss"
                notify("Boss login successful", GREEN)
                navigate("dashboard")
            else:
                notify("Incorrect boss PIN. Try again.", RED)

        def staff_login(e):
            nonlocal role, staff_name

            name = (staff_field.value or "").strip()

            if not name:
                notify("Enter the staff member's name", RED)
                return

            role = "staff"
            staff_name = name
            notify("Staff login successful", GREEN)
            navigate("dashboard")

        page.add(
            ft.Container(
                bgcolor=BLACK,
                padding=26,
                border_radius=18,
                content=ft.Column([
                    ft.Icon(
                        ft.Icons.LOCAL_CAR_WASH,
                        color=WHITE,
                        size=52
                    ),
                    ft.Text(
                        "BUBBLES",
                        size=36,
                        color=WHITE,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "2.0",
                        size=24,
                        color="#D5DADD"
                    ),
                    ft.Text(
                        "PREMIUM CAR WASH MANAGEMENT",
                        color="#D5DADD",
                        size=11
                    ),
                    ft.Text(
                        "WASH. SHINE. REPEAT.",
                        color=WHITE,
                        size=12
                    )
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            ),
            ft.Divider(),
            ft.Text(
                "Welcome",
                size=25,
                weight=ft.FontWeight.BOLD
            ),
            ft.Text("Choose how you want to enter."),
            ft.Text("BOSS LOGIN", weight=ft.FontWeight.BOLD),
            pin_field,
            make_button("LOGIN AS BOSS", boss_login, BLACK),
            ft.Divider(),
            ft.Text("STAFF LOGIN", weight=ft.FontWeight.BOLD),
            staff_field,
            make_button("START AS STAFF", staff_login, DARK),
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
                    ft.Text(title, color="#D5DADD", size=11),
                    ft.Text(
                        str(value),
                        color=WHITE,
                        size=21,
                        weight=ft.FontWeight.BOLD
                    )
                ], spacing=5)
            )

        controls = [
            ft.Text(
                f"Welcome, {data['owner'] if role == 'boss' else staff_name}",
                size=16
            ),
            ft.Text(
                "BOSS ACCOUNT" if role == "boss" else "STAFF ACCOUNT",
                color=BLUE,
                weight=ft.FontWeight.BOLD
            ),
            ft.Row([
                metric("TODAY'S REVENUE", money(revenue)),
                metric("CARS WASHED", cars)
            ]),
            ft.Text("QUICK ACTIONS", weight=ft.FontWeight.BOLD),
            make_button(
                "NEW CUSTOMER / SALE",
                lambda e: navigate("pos"),
                BLACK
            ),
            make_button(
                "VIEW SALES HISTORY",
                lambda e: navigate("history"),
                DARK
            ),
            make_button(
                "VIEW CUSTOMERS",
                lambda e: navigate("customers"),
                DARK
            )
        ]

        if role == "boss":
            controls.extend([
                ft.Divider(),
                ft.Text("BOSS MANAGEMENT", weight=ft.FontWeight.BOLD),
                make_button(
                    "MANAGE SERVICES & PRICES",
                    lambda e: navigate("services"),
                    DARK
                ),
                make_button(
                    "BUSINESS SETTINGS",
                    lambda e: navigate("settings"),
                    DARK
                )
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
    # VEHICLE ENTRY + CAMERA
    # =================================================

    def pos_screen():
        nonlocal last_licence_photo

        customer = make_field("Customer name")
        registration = make_field("Vehicle registration")
        vehicle_name = make_field("Vehicle make and model")

        vehicle_type = ft.Dropdown(
            label="Vehicle category",
            options=[
                ft.dropdown.Option("Car"),
                ft.dropdown.Option("SUV"),
                ft.dropdown.Option("Bakkie"),
                ft.dropdown.Option("Taxi / Quantum"),
                ft.dropdown.Option("Truck"),
                ft.dropdown.Option("Other")
            ],
            value="Car",
            border_color=LIGHT_GREY
        )

        service = ft.Dropdown(
            label="Select wash service",
            options=[
                ft.dropdown.Option(name)
                for name in data["services"]
            ],
            value=next(iter(data["services"]), None),
            border_color=LIGHT_GREY
        )

        paid = make_field("Amount received (R)", number=True)

        # Camera controls
        camera_preview = fc.Camera(
            preview_enabled=True
        )

        camera_status = ft.Text(
            "Camera is closed.",
            color=GREY,
            size=12
        )

        photo_preview = ft.Image(
            width=300,
            height=220,
            fit=ft.ImageFit.CONTAIN,
            visible=False
        )

        camera_panel = ft.Container(
            visible=False,
            bgcolor=WHITE,
            padding=12,
            border_radius=12,
            content=ft.Column([
                ft.Text(
                    "LICENCE-DISC CAMERA",
                    weight=ft.FontWeight.BOLD,
                    color=BLACK
                ),
                ft.Text(
                    "Position the licence disc clearly inside the camera view.",
                    color=GREY,
                    size=12
                ),
                ft.Container(
                    content=camera_preview,
                    height=350,
                    width=320,
                    bgcolor="#111111",
                    border_radius=10,
                    clip_behavior=ft.ClipBehavior.HARD_EDGE
                ),
                camera_status,
                make_button(
                    "CAPTURE PHOTO",
                    None,
                    BLACK
                ),
                photo_preview
            ], spacing=10)
        )

        capture_button = camera_panel.content.controls[4]

        async def capture_photo(e):
            nonlocal last_licence_photo

            try:
                photo_bytes = await camera_preview.take_picture()

                last_licence_photo = photo_bytes

                photo_preview.src_base64 = base64.b64encode(
                    photo_bytes
                ).decode("utf-8")

                photo_preview.visible = True
                camera_status.value = (
                    "Photo captured. OCR is the next development step."
                )

                page.update()

            except Exception as error:
                camera_status.value = f"Photo capture failed: {error}"
                page.update()

        capture_button.on_click = capture_photo

        async def scanner_info(e):
            camera_panel.visible = True
            camera_status.value = "Requesting camera permission..."
            photo_preview.visible = False
            page.update()

            try:
                permission = await permission_handler.request(
                    fph.Permission.CAMERA
                )

                if permission != fph.PermissionStatus.GRANTED:
                    camera_status.value = (
                        "Camera permission was not granted. "
                        "Please allow camera access in app settings."
                    )
                    page.update()
                    return

                camera_status.value = "Looking for phone cameras..."
                page.update()

                cameras = await camera_preview.get_available_cameras()

                if not cameras:
                    camera_status.value = "No camera was found on this device."
                    page.update()
                    return

                camera_status.value = "Starting camera..."
                page.update()

                await camera_preview.initialize(
                    description=cameras[0],
                    resolution_preset=fc.ResolutionPreset.MEDIUM,
                    enable_audio=False,
                    image_format_group=fc.ImageFormatGroup.JPEG
                )

                camera_status.value = (
                    "Camera ready. You can capture the licence disc."
                )
                page.update()

            except Exception as error:
                camera_status.value = f"Camera error: {error}"
                page.update()

        def close_camera(e):
            camera_panel.visible = False
            page.update()

        def complete_sale(e):
            name = (customer.value or "").strip()
            reg = (registration.value or "").strip().upper()
            model = (vehicle_name.value or "").strip()
            category = vehicle_type.value or "Car"

            if not name or not reg:
                notify(
                    "Enter customer name and registration",
                    RED
                )
                return

            if not model:
                notify(
                    "Enter the vehicle make and model",
                    RED
                )
                return

            if not service.value or service.value not in data["services"]:
                notify("Select a valid service", RED)
                return

            try:
                amount_paid = float(paid.value)
                price = float(data["services"][service.value])

                if amount_paid < 0:
                    raise ValueError

            except (ValueError, TypeError):
                notify("Enter a valid payment amount", RED)
                return

            if amount_paid < price:
                notify(
                    "Payment is less than the service price",
                    RED
                )
                return

            now = datetime.now()

            next_id = max(
                [int(s.get("id", 0)) for s in data["sales"]] + [0]
            ) + 1

            sale = {
                "id": next_id,
                "customer": name,
                "registration": reg,
                "vehicle_name": model,
                "vehicle_type": category,
                "service": service.value,
                "price": price,
                "paid": amount_paid,
                "change": amount_paid - price,
                "staff": (
                    staff_name if role == "staff"
                    else data["owner"]
                ),
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S")
            }

            data["sales"].append(sale)

            existing = next(
                (
                    c for c in data["customers"]
                    if c.get("registration", "").upper() == reg
                ),
                None
            )

            if existing:
                existing["name"] = name
                existing["vehicle_name"] = model
                existing["vehicle_type"] = category
                existing["visits"] = existing.get("visits", 0) + 1
            else:
                data["customers"].append({
                    "name": name,
                    "registration": reg,
                    "vehicle_name": model,
                    "vehicle_type": category,
                    "visits": 1
                })

            try:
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
                    f"Registration: {reg}\n"
                    f"Vehicle: {model}\n"
                    f"Category: {category}\n"
                    f"Service: {sale['service']}\n"
                    f"Price: {money(price)}\n"
                    f"Paid: {money(amount_paid)}\n"
                    f"Change: {money(sale['change'])}\n"
                    "--------------------------------\n"
                    f"Served by: {sale['staff']}\n"
                    "Thank you for choosing us!\n"
                    "================================\n"
                )

                filename = os.path.join(
                    RECEIPT_FOLDER,
                    f"Receipt_{sale['id']}_{sale['date']}.txt"
                )

                with open(filename, "w", encoding="utf-8") as f:
                    f.write(receipt)

            except OSError as error:
                notify(
                    f"Sale saved, but receipt could not be written: {error}",
                    RED
                )
                navigate("dashboard")
                return

            screen_layout("Sale completed", [
                ft.Text(
                    "PAYMENT SUCCESSFUL",
                    color=GREEN,
                    size=19,
                    weight=ft.FontWeight.BOLD
                ),
                ft.Container(
                    bgcolor=WHITE,
                    padding=15,
                    border_radius=12,
                    content=ft.Text(receipt, selectable=True)
                ),
                ft.Text(
                    "Receipt saved in the app's receipt folder.",
                    color=GREEN
                ),
                make_button(
                    "NEW SALE",
                    lambda e: navigate("pos"),
                    BLACK
                ),
                make_button(
                    "RETURN TO DASHBOARD",
                    lambda e: navigate("dashboard"),
                    DARK
                )
            ])

        screen_layout("New Sale", [
            ft.Text("Record a customer transaction."),
            customer,
            registration,
            ft.Divider(),
            ft.Text(
                "VEHICLE DETAILS",
                weight=ft.FontWeight.BOLD
            ),
            ft.Container(
                bgcolor=WHITE,
                padding=12,
                border_radius=12,
                content=ft.Column([
                    ft.Icon(
                        ft.Icons.DIRECTIONS_CAR,
                        size=35,
                        color=BLACK
                    ),
                    ft.Text(
                        "Licence-disc scanner",
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "Open the camera to photograph a licence disc. "
                        "Automatic text reading is not connected yet.",
                        color=GREY,
                        size=12
                    ),
                    make_button(
                        "OPEN CAMERA",
                        scanner_info,
                        DARK
                    )
                ])
            ),
            camera_panel,
            make_button(
                "CLOSE CAMERA PANEL",
                close_camera,
                DARK
            ),
            vehicle_name,
            vehicle_type,
            ft.Divider(),
            service,
            paid,
            make_button(
                "COMPLETE SALE",
                complete_sale,
                BLACK
            )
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
                f"Total payments recorded: "
                f"{money(total_revenue(data['sales']))}",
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
                            f"{sale.get('registration', '')} | "
                            f"{sale.get('vehicle_name', '')}"
                        ),
                        ft.Text(
                            f"Category: {sale.get('vehicle_type', 'Car')} "
                            f"| {sale.get('service', '')}"
                        ),
                        ft.Text(
                            f"Paid: {money(sale.get('paid', 0))}",
                            color=GREEN
                        ),
                        ft.Text(
                            f"{sale.get('date', '')} "
                            f"{sale.get('time', '')} | "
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
                        ft.Text(
                            customer.get("name", "Unknown"),
                            weight=ft.FontWeight.BOLD
                        ),
                        ft.Text(
                            "Registration: "
                            + customer.get("registration", "")
                        ),
                        ft.Text(
                            "Vehicle: "
                            + customer.get("vehicle_name", "Not recorded")
                        ),
                        ft.Text(
                            "Category: "
                            + customer.get("vehicle_type", "Car")
                        ),
                        ft.Text(
                            "Visits: "
                            + str(customer.get("visits", 1)),
                            color=BLUE
                        )
                    ])
                )
            )

        if not data["customers"]:
            controls.append(
                ft.Text("No customers registered yet.")
            )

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
                        ft.Text(
                            name,
                            expand=True,
                            weight=ft.FontWeight.BOLD
                        ),
                        ft.Text(money(price), color=GREEN)
                    ])
                )
            )

        new_name = make_field("New service name")
        new_price = make_field("New service price (R)", number=True)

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
                notify(
                    "Enter a valid price greater than zero",
                    RED
                )
                return

            data["services"][name] = price
            save_data(data)
            notify("New service added", GREEN)
            services_screen()

        controls.extend([
            ft.Divider(),
            ft.Text(
                "ADD NEW SERVICE",
                weight=ft.FontWeight.BOLD
            ),
            new_name,
            new_price,
            make_button(
                "ADD SERVICE",
                add_service,
                BLACK
            )
        ])

        screen_layout("Services & Pricing", controls)

    # =================================================
    # BUSINESS SETTINGS AND PIN
    # =================================================

    def settings_screen():
        business = ft.TextField(
            label="Business name",
            value=data["business_name"],
            border_color=LIGHT_GREY
        )

        phone = ft.TextField(
            label="Business contact (for settings only)",
            value=data["phone"],
            border_color=LIGHT_GREY
        )

        slogan = ft.TextField(
            label="Business slogan",
            value=data["slogan"],
            border_color=LIGHT_GREY
        )

        old_pin = make_field("Current boss PIN", password=True)
        new_pin = make_field("New boss PIN", password=True)
        confirm_pin = make_field("Confirm new PIN", password=True)

        def save_business(e):
            name = (business.value or "").strip()
            contact = (phone.value or "").strip()

            if not name or not contact:
                notify(
                    "Business name and contact are required",
                    RED
                )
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
                notify(
                    "New PIN must have at least 4 characters",
                    RED
                )
                return

            if new_pin.value != confirm_pin.value:
                notify(
                    "PIN confirmation does not match",
                    RED
                )
                return

            data["boss_pin"] = new_pin.value
            save_data(data)
            notify("Boss PIN changed successfully", GREEN)
            settings_screen()

        screen_layout("Business Settings", [
            ft.Text(
                "BUSINESS INFORMATION",
                weight=ft.FontWeight.BOLD
            ),
            business,
            phone,
            slogan,
            make_button(
                "SAVE BUSINESS DETAILS",
                save_business,
                BLACK
            ),
            ft.Divider(),
            ft.Text(
                "CHANGE BOSS PIN",
                weight=ft.FontWeight.BOLD
            ),
            old_pin,
            new_pin,
            confirm_pin,
            make_button(
                "UPDATE BOSS PIN",
                change_pin,
                DARK
            )
        ])

    # =================================================
    # ABOUT
    # =================================================

    def about_screen():
        screen_layout("About BUBBLES 2.0", [
            ft.Container(
                bgcolor=BLACK,
                padding=20,
                border_radius=14,
                content=ft.Column([
                    ft.Icon(
                        ft.Icons.LOCAL_CAR_WASH,
                        size=45,
                        color=WHITE
                    ),
                    ft.Text(
                        "BUBBLES 2.0",
                        size=28,
                        color=WHITE,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "Premium Car Wash Management",
                        color="#D5DADD"
                    ),
                    ft.Divider(color="#777777"),
                    ft.Text("Created by", color="#D5DADD"),
                    ft.Text(
                        "Enkosi Ndobe",
                        color=WHITE,
                        size=20,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "Enkosi Software Developers",
                        color=WHITE
                    ),
                    ft.Divider(color="#777777"),
                    ft.Text(
                        "Built using Python and Flet.",
                        color=WHITE
                    ),
                    ft.Text(
                        "AI-assisted development.",
                        color=WHITE
                    ),
                    ft.Text(
                        "All rights reserved to the developer.",
                        color="#D5DADD",
                        size=11
                    )
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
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


# =====================================================
# APPLICATION ENTRY POINT
# =====================================================

ft.run(main)
