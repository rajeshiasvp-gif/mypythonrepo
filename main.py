"""
=============================================================================
PROJECT 1: THE KOMAL 5STARS RESTAURANT MANAGEMENT & POS SYSTEM (CONSOLE / CLI)
=============================================================================
Academic & Practical Programming Concepts Demonstrated:
  1. Object-Oriented Programming (OOP):
     - Encapsulation: MenuItem, OrderItem, DiningTable, and RestaurantPOS classes
     - Composition: RestaurantPOS contains Tables & MenuItems; DiningTable contains OrderItems
     - Properties & Computed Getters (@property for subtotal, dues, item counts)
  2. Data Structures & Collections:
     - Dictionaries with fast O(1) key lookups for dish codes and table numbers
     - Lists of structured objects for running orders and historical audit ledgers
  3. Defensive Programming & Exception Handling:
     - Robust, loop-based input validation functions (input_int, input_float)
     - Type-safe operations preventing crashes on invalid user input
  4. Business Accounting & POS Algorithms:
     - Kitchen Order Ticket (KOT) generation and running cart synchronization
     - Central & State GST (5%) and Staff Service Charge (5%) computations
     - Promotional discount coupon engine (WELCOME10, KOMAL20, FLAT50)
     - Cash register tender & change return calculator
  5. File I/O & JSON Serialization:
     - Automatic state persistence in restaurant_data.json
     - Official ASCII tax invoice archiving to receipts/ directory
=============================================================================
"""

import json
import os
import sys
import time
from datetime import datetime

# Windows Console UTF-8 & ANSI Color Configuration
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Colorama / ANSI Color Palette
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    GREEN = Fore.GREEN
    CYAN = Fore.CYAN
    YELLOW = Fore.YELLOW
    RED = Fore.RED
    MAGENTA = Fore.MAGENTA
    BLUE = Fore.BLUE
    WHITE = Fore.WHITE
    BOLD = Style.BRIGHT
    RESET = Style.RESET_ALL
except ImportError:
    # Standard ANSI escape codes fallback
    GREEN = "\033[92m"
    CYAN = "\033[96m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    RESET = "\033[0m"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "restaurant_data.json")
RECEIPTS_DIR = os.path.join(BASE_DIR, "receipts")
os.makedirs(RECEIPTS_DIR, exist_ok=True)


# =============================================================================
# SECTION 1: DATA MODELS (OBJECT-ORIENTED PROGRAMMING)
# =============================================================================

class MenuItem:
    """
    Represents a culinary dish or beverage on the restaurant menu catalog.
    Demonstrates OOP Encapsulation: attributes are grouped with serializing methods.
    """
    def __init__(self, code, name, category, price, is_veg=True):
        self.code = str(code).strip().upper()
        self.name = str(name).strip()
        self.category = str(category).strip()
        self.price = float(price)
        self.is_veg = bool(is_veg)

    @property
    def veg_badge(self):
        """Returns visual colored badge for dietary classification."""
        return f"{GREEN}🟢 VEG{RESET}" if self.is_veg else f"{RED}🔴 NON-VEG{RESET}"

    def to_dict(self):
        """Serializes object to JSON-compatible dictionary."""
        return {
            "code": self.code,
            "name": self.name,
            "category": self.category,
            "price": self.price,
            "is_veg": self.is_veg
        }

    @classmethod
    def from_dict(cls, data):
        """Factory method to instantiate a MenuItem from dictionary data."""
        return cls(
            code=data.get("code", "000"),
            name=data.get("name", "Unknown Dish"),
            category=data.get("category", "General"),
            price=float(data.get("price", 0.0)),
            is_veg=bool(data.get("is_veg", True))
        )


class OrderItem:
    """
    Represents an active line-item in a dining table's running order.
    Demonstrates Composition: OrderItem wraps a MenuItem reference with a quantity.
    """
    def __init__(self, menu_item, quantity=1):
        self.item = menu_item
        self.quantity = int(quantity)

    @property
    def subtotal(self):
        """Computed property: rate multiplied by quantity."""
        return self.item.price * self.quantity

    def to_dict(self):
        return {
            "code": self.item.code,
            "quantity": self.quantity
        }


class DiningTable:
    """
    Represents a physical dining table on the restaurant floor.
    Demonstrates State Management: tracks occupancy, party name, and running cart.
    """
    def __init__(self, table_no, capacity=4):
        self.table_no = int(table_no)
        self.capacity = int(capacity)
        self.status = "Vacant"  # "Vacant" or "Occupied"
        self.customer_name = ""
        self.checkin_time = ""
        self.orders = []  # List of OrderItem instances

    @property
    def is_occupied(self):
        return self.status == "Occupied"

    @property
    def subtotal(self):
        """Total gross amount of current running orders."""
        return sum(order.subtotal for order in self.orders)

    @property
    def total_dishes_count(self):
        """Sum of all item quantities ordered."""
        return sum(order.quantity for order in self.orders)

    def seat_guests(self, customer_name):
        """Seats a party at this table and marks it Occupied."""
        self.status = "Occupied"
        self.customer_name = customer_name.strip() or "Walk-in Guest"
        self.checkin_time = datetime.now().strftime("%I:%M %p")
        self.orders = []

    def add_item(self, menu_item, quantity=1):
        """Adds a dish to the order or increments quantity if already present."""
        if not self.is_occupied:
            self.seat_guests("Walk-in Guest")

        existing = next((ord_it for ord_it in self.orders if ord_it.item.code == menu_item.code), None)
        if existing:
            existing.quantity += quantity
        else:
            self.orders.append(OrderItem(menu_item, quantity))

    def remove_item(self, dish_code):
        """Removes a dish completely from running order by its code."""
        self.orders = [ord_it for ord_it in self.orders if ord_it.item.code != dish_code]

    def update_item_quantity(self, dish_code, new_qty):
        """Updates quantity of a specific dish. If 0, removes the item."""
        if new_qty <= 0:
            self.remove_item(dish_code)
            return
        for ord_it in self.orders:
            if ord_it.item.code == dish_code:
                ord_it.quantity = new_qty
                break

    def vacate(self):
        """Resets the table back to clean Vacant state."""
        self.status = "Vacant"
        self.customer_name = ""
        self.checkin_time = ""
        self.orders = []

    def to_dict(self):
        return {
            "table_no": self.table_no,
            "capacity": self.capacity,
            "status": self.status,
            "customer_name": self.customer_name,
            "checkin_time": self.checkin_time,
            "orders": [o.to_dict() for o in self.orders]
        }


# =============================================================================
# SECTION 2: UTILITY & DEFENSIVE INPUT VALIDATORS (TEACHING ASSISTANTS)
# =============================================================================

def clear_screen():
    """Clears the terminal screen cross-platform."""
    os.system("cls" if os.name == "nt" else "clear")


def pause_prompt():
    """Pauses console execution until user presses Enter."""
    input(f"\n{CYAN}Press Enter to return to menu...{RESET}")


def input_int(prompt, min_val=None, max_val=None, default=None):
    """
    Robust integer input validator.
    Prevents program crashes by handling ValueError inside an input loop.
    """
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            val = int(raw)
            if min_val is not None and val < min_val:
                print(f"  {RED}[!] Value must be at least {min_val}.{RESET}")
                continue
            if max_val is not None and val > max_val:
                print(f"  {RED}[!] Value cannot exceed {max_val}.{RESET}")
                continue
            return val
        except ValueError:
            print(f"  {RED}[!] Invalid input. Please enter an integer number.{RESET}")


def input_float(prompt, min_val=0.0, default=None):
    """
    Robust floating-point price / fee validator.
    Ensures positive numeric amounts are entered.
    """
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            val = float(raw)
            if min_val is not None and val < min_val:
                print(f"  {RED}[!] Amount must be at least ${min_val:.2f}.{RESET}")
                continue
            return val
        except ValueError:
            print(f"  {RED}[!] Invalid numeric amount. Example: 250.00{RESET}")


def input_string(prompt, required=True, default=""):
    """Validates non-empty string input."""
    while True:
        val = input(prompt).strip()
        if not val:
            if not required:
                return default
            print(f"  {RED}[!] This field cannot be left blank.{RESET}")
            continue
        return val


# =============================================================================
# SECTION 3: RESTAURANT POS CONTROLLER (MAIN ENGINE)
# =============================================================================

class RestaurantPOS:
    """
    Master Controller orchestrating dining tables, culinary menu catalog,
    billing computations, tax invoices, and sales analytics.
    """
    def __init__(self):
        self.menu = {}             # Code -> MenuItem
        self.tables = {}           # Table No -> DiningTable
        self.sales_history = []    # List of settled bill dictionaries
        self.tax_rate = 5.0        # 5% Central + State GST
        self.service_rate = 5.0    # 5% Staff Service Pool
        self.coupons = {
            "WELCOME10": {"discount_pct": 10.0, "desc": "10% Welcome Guest Discount"},
            "KOMAL20": {"discount_pct": 20.0, "desc": "20% VIP Dining Discount"},
            "FLAT50": {"flat_amount": 50.0, "desc": "$50 Off Special Dinner Coupon"}
        }

        self.load_data()

    def load_data(self):
        """Loads persistent database from JSON or seeds pedagogical defaults."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)

                # 1. Load Menu
                for m_data in data.get("menu", []):
                    code = str(m_data.get("code", "")).strip().upper()
                    if code:
                        item = MenuItem.from_dict(m_data)
                        self.menu[item.code] = item

                # If menu was empty or corrupt, seed defaults
                if not self.menu:
                    self._seed_default_menu()

                # 2. Load Tables
                tables_data = data.get("tables", [])
                if tables_data:
                    for t_data in tables_data:
                        t_no = int(t_data.get("table_no", 1))
                        tbl = DiningTable(t_no, t_data.get("capacity", 4))
                        tbl.status = t_data.get("status", "Vacant")
                        tbl.customer_name = t_data.get("customer_name", "")
                        tbl.checkin_time = t_data.get("checkin_time", "")

                        # Support both "orders" and legacy "current_order"
                        orders_raw = t_data.get("orders") or t_data.get("current_order") or []
                        for ord_raw in orders_raw:
                            c = str(ord_raw.get("code", "")).strip().upper()
                            q = int(ord_raw.get("quantity") or ord_raw.get("qty", 1))
                            if c in self.menu:
                                tbl.orders.append(OrderItem(self.menu[c], q))
                        self.tables[tbl.table_no] = tbl
                else:
                    self._seed_default_tables()

                # 3. Load Sales History
                self.sales_history = data.get("sales", [])

                # Ensure minimum 8 tables exist
                if len(self.tables) < 8:
                    for i in range(1, 9):
                        if i not in self.tables:
                            cap = 2 if i <= 2 else (4 if i <= 5 else (6 if i <= 7 else 8))
                            self.tables[i] = DiningTable(i, cap)

            except Exception as e:
                print(f"{RED}[!] Database load warning: {e}. Seeding fresh defaults...{RESET}")
                self._seed_all_defaults()
        else:
            self._seed_all_defaults()

    def _seed_default_menu(self):
        """Seeds default multi-category menu catalog."""
        default_dishes = [
            MenuItem("ST-01", "Paneer Tikka Angara", "Starters", 260.00, True),
            MenuItem("ST-02", "Crispy Corn Salt & Pepper", "Starters", 210.00, True),
            MenuItem("ST-03", "Veg Spring Rolls (6 pcs)", "Starters", 190.00, True),
            MenuItem("ST-04", "Tandoori Chicken Tikka", "Starters", 320.00, False),
            MenuItem("ST-05", "Chilli Garlic Chicken Wings", "Starters", 290.00, False),

            MenuItem("MC-01", "Paneer Butter Masala", "Main Course", 340.00, True),
            MenuItem("MC-02", "Dal Makhani Handi", "Main Course", 280.00, True),
            MenuItem("MC-03", "Shahi Kadhai Paneer", "Main Course", 350.00, True),
            MenuItem("MC-04", "Butter Chicken Delicacy", "Main Course", 420.00, False),
            MenuItem("MC-05", "Dum Handi Chicken Biryani", "Main Course", 380.00, False),
            MenuItem("MC-06", "Creamy Alfredo Pasta", "Main Course", 310.00, True),

            MenuItem("BR-01", "Butter Garlic Naan", "Breads", 65.00, True),
            MenuItem("BR-02", "Tandoori Roti (Wheat)", "Breads", 35.00, True),
            MenuItem("BR-03", "Jeera Rice Bowl", "Rice", 160.00, True),
            MenuItem("BR-04", "Steamed Basmati Rice", "Rice", 130.00, True),

            MenuItem("DS-01", "Warm Gulab Jamun (2 pcs)", "Desserts", 110.00, True),
            MenuItem("DS-02", "Sizzling Chocolate Brownie", "Desserts", 180.00, True),
            MenuItem("BV-01", "Cold Coffee with Ice Cream", "Beverages", 140.00, True),
            MenuItem("BV-02", "Fresh Mint Mojito / Soda", "Beverages", 120.00, True),
        ]
        self.menu = {dish.code: dish for dish in default_dishes}

    def _seed_default_tables(self):
        """Creates 8 dining tables with varied seating capacities."""
        self.tables = {
            1: DiningTable(1, 2),
            2: DiningTable(2, 2),
            3: DiningTable(3, 4),
            4: DiningTable(4, 4),
            5: DiningTable(5, 4),
            6: DiningTable(6, 6),
            7: DiningTable(7, 6),
            8: DiningTable(8, 8)
        }
        # Pre-seed Table 1 with a sample order for immediate demonstration
        self.tables[1].seat_guests("Rohan Sharma")
        if "ST-01" in self.menu:
            self.tables[1].add_item(self.menu["ST-01"], 1)
        if "MC-01" in self.menu:
            self.tables[1].add_item(self.menu["MC-01"], 1)
        if "BR-01" in self.menu:
            self.tables[1].add_item(self.menu["BR-01"], 2)

    def _seed_all_defaults(self):
        """Seeds complete default multi-cuisine menu and 8 floor tables."""
        self._seed_default_menu()
        self._seed_default_tables()
        self.sales_history = []
        self.save_data()

    def save_data(self):
        """Persists catalog, tables, and sales ledger to restaurant_data.json."""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                data = {
                    "menu": [item.to_dict() for item in self.menu.values()],
                    "tables": [tbl.to_dict() for tbl in self.tables.values()],
                    "sales": self.sales_history
                }
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"{RED}[!] Error saving database: {e}{RESET}")

    def print_header(self, title):
        """Prints academic header with restaurant branding and active metrics."""
        occupied = sum(1 for t in self.tables.values() if t.is_occupied)
        total_tables = len(self.tables)
        now_str = datetime.now().strftime("%d-%b-%Y | %I:%M %p")

        print(f"{CYAN}+{'='*74}+{RESET}")
        print(f"{CYAN}|{BOLD}{YELLOW}        THE KOMAL 5STARS FINE DINING RESTAURANT & POS (CLI)        {RESET}{CYAN}|{RESET}")
        print(f"{CYAN}|{BOLD}{WHITE}             Academic Point-of-Sale (POS) Teaching System             {RESET}{CYAN}|{RESET}")
        print(f"{CYAN}+{'='*74}+{RESET}")
        print(f"  {BOLD}MODULE:{RESET} {title}")
        print(f"  {BOLD}SYSTEM:{RESET} {now_str}  |  Tables: {GREEN if occupied < total_tables else RED}{occupied} Occupied / {total_tables} Total{RESET}")
        print(f"{CYAN}+--------------------------------------------------------------------------+{RESET}")

    # -------------------------------------------------------------------------
    # FEATURE 1: VISUAL DINING FLOOR PLAN
    # -------------------------------------------------------------------------
    def show_floor_plan(self):
        """
        Renders a 2-column graphical floor plan grid of dining tables.
        Visualizes table occupancy, party name, item count, and running bill.
        """
        clear_screen()
        self.print_header("LIVE DINING FLOOR PLAN & TABLE OCCUPANCY")

        print(f"\n  {BOLD}{WHITE}RESTAURANT SEATING FLOOR GRID:{RESET}\n")

        table_keys = sorted(self.tables.keys())
        # Print 2 tables per row
        for i in range(0, len(table_keys), 2):
            t1 = self.tables[table_keys[i]]
            t2 = self.tables[table_keys[i+1]] if (i + 1) < len(table_keys) else None

            # Table 1 Card
            if t1.is_occupied:
                s1_badge = f"{RED}[OCCUPIED]{RESET}"
                g1 = f"{t1.customer_name[:14]:<14}"
                sub1 = f"${t1.subtotal:,.2f} ({t1.total_dishes_count} items)"
            else:
                s1_badge = f"{GREEN}[VACANT]  {RESET}"
                g1 = f"{'Available':<14}"
                sub1 = f"{t1.capacity} Seats Available"

            card1 = f"Table {t1.table_no:<2} ({t1.capacity}p) {s1_badge} : {g1} | {sub1}"

            # Table 2 Card
            if t2:
                if t2.is_occupied:
                    s2_badge = f"{RED}[OCCUPIED]{RESET}"
                    g2 = f"{t2.customer_name[:14]:<14}"
                    sub2 = f"${t2.subtotal:,.2f} ({t2.total_dishes_count} items)"
                else:
                    s2_badge = f"{GREEN}[VACANT]  {RESET}"
                    g2 = f"{'Available':<14}"
                    sub2 = f"{t2.capacity} Seats Available"
                card2 = f"Table {t2.table_no:<2} ({t2.capacity}p) {s2_badge} : {g2} | {sub2}"
                print(f"  ┌─ {card1}")
                print(f"  └─ {card2}")
            else:
                print(f"  ┌─ {card1}")
            print()

        print(f"{CYAN}+--------------------------------------------------------------------------+{RESET}")
        print("  Quick Actions: [1] Seat Guest  [2] View Running Order  [3] Return to Main Menu")
        sub_act = input(f"  {YELLOW}Select Action [1-3]: {RESET}").strip()

        if sub_act == "1":
            self.seat_guest_flow()
        elif sub_act == "2":
            self.view_table_order_flow()

    # -------------------------------------------------------------------------
    # FEATURE 2: GUEST CHECK-IN / TABLE ALLOCATION
    # -------------------------------------------------------------------------
    def seat_guest_flow(self):
        """Allocates an available table to a new dining party."""
        clear_screen()
        self.print_header("SEAT GUEST / TABLE ALLOCATION DESK")

        vacant_tables = [t for t in self.tables.values() if not t.is_occupied]
        if not vacant_tables:
            print(f"\n  {RED}[HOUSE FULL] All dining tables are currently occupied!{RESET}")
            pause_prompt()
            return

        print(f"\n  {BOLD}Currently Available Vacant Tables:{RESET}")
        for t in vacant_tables:
            print(f"    • Table {t.table_no} (Max Capacity: {t.capacity} Guests)")

        print()
        tbl_no = input_int("  Enter Table Number to Allocate (0 to return): ", min_val=0, max_val=len(self.tables))
        if tbl_no == 0:
            return

        tbl = self.tables.get(tbl_no)
        if not tbl:
            print(f"  {RED}[!] Invalid table number.{RESET}")
            pause_prompt()
            return

        if tbl.is_occupied:
            print(f"  {RED}[!] Table {tbl_no} is already occupied by {tbl.customer_name}!{RESET}")
            pause_prompt()
            return

        guest_name = input_string("  Enter Primary Guest / Party Name (or '0' to cancel): ")
        if guest_name == "0":
            return
        tbl.seat_guests(guest_name)
        self.save_data()

        print(f"\n  {GREEN}[SUCCESS] Table {tbl_no} has been allocated to '{guest_name}'!{RESET}")
        print(f"  {CYAN}You can now take food orders under Option [3] in Main Menu.{RESET}")
        pause_prompt()

    # -------------------------------------------------------------------------
    # FEATURE 3: KITCHEN ORDER TICKET (KOT) & ORDER TAKING
    # -------------------------------------------------------------------------
    def take_order_flow(self):
        """
        Interactive order taking workflow.
        Displays table running cart, categorized menu search, and KOT dispatch.
        """
        clear_screen()
        self.print_header("TAKE ORDER & GENERATE KITCHEN TICKET (KOT)")

        occupied_tables = [t for t in self.tables.values() if t.is_occupied]
        if not occupied_tables:
            print(f"\n  {YELLOW}[!] No tables are currently occupied.{RESET}")
            print("  Would you like to seat a guest first?")
            if input("  Allocate a table now? (y/n): ").strip().lower() == "y":
                self.seat_guest_flow()
            return

        print(f"\n  {BOLD}Select Occupied Table to Take Order:{RESET}")
        for t in occupied_tables:
            print(f"    • Table {t.table_no}: {t.customer_name} ({t.total_dishes_count} items | Subtotal: ${t.subtotal:,.2f})")

        print()
        tbl_no = input_int("  Select Table Number (0 to return): ", min_val=0, max_val=len(self.tables))
        if tbl_no == 0:
            return
        tbl = self.tables.get(tbl_no)

        if not tbl or not tbl.is_occupied:
            print(f"  {RED}[!] Table {tbl_no} is not currently seated.{RESET}")
            pause_prompt()
            return

        # Order Loop for this Table
        while True:
            clear_screen()
            self.print_header(f"ORDER DESK: TABLE {tbl.table_no} - GUEST: {tbl.customer_name.upper()}")

            # Display Running Cart
            if tbl.orders:
                print(f"  {BOLD}Current Running Order Cart:{RESET}")
                print(f"  {'#':<3} | {'CODE':<7} | {'DISH NAME':<30} | {'DIET':<8} | {'QTY':<4} | {'RATE':<8} | {'TOTAL'}")
                print(f"  {'-'*72}")
                for idx, ord_it in enumerate(tbl.orders, 1):
                    d = ord_it.item
                    diet_str = "Veg" if d.is_veg else "Non-Veg"
                    print(f"  {idx:<3} | {d.code:<7} | {d.name:<30} | {diet_str:<8} | {ord_it.quantity:<4} | ${d.price:<7.2f} | ${ord_it.subtotal:,.2f}")

                print(f"  {'-'*72}")
                print(f"  {BOLD}Running Food Subtotal: {GREEN}${tbl.subtotal:,.2f}{RESET}  |  Dishes Count: {tbl.total_dishes_count}\n")
            else:
                print(f"  {YELLOW}[Order Cart is Empty - Add Dishes Below]{RESET}\n")

            print(f"  {BOLD}[1]{RESET} Add Dish to Order (by Menu Code)")
            print(f"  {BOLD}[2]{RESET} Browse Restaurant Menu Catalog")
            print(f"  {BOLD}[3]{RESET} Search Dish by Keyword")
            print(f"  {BOLD}[4]{RESET} Modify Dish Quantity in Cart")
            print(f"  {BOLD}[5]{RESET} Remove Dish from Cart")
            print(f"  {BOLD}[6]{RESET} Dispatch KOT to Kitchen & Return")
            print(f"{CYAN}+--------------------------------------------------------------------------+{RESET}")

            action = input(f"  {YELLOW}Select Action [1-6]: {RESET}").strip()

            if action == "1":
                code = input_string("  Enter Dish Code (e.g. 101, 201, MC-01, or '0' to back): ").upper()
                if code in ("0", "BACK", "CANCEL", "EXIT"):
                    continue
                if code not in self.menu:
                    print(f"  {RED}[!] Code '{code}' not found in menu catalog.{RESET}")
                    time.sleep(1.2)
                    continue

                dish = self.menu[code]
                qty = input_int(f"  Enter Quantity for '{dish.name}' (0 to cancel): ", min_val=0, default=1)
                if qty <= 0:
                    continue
                tbl.add_item(dish, qty)
                self.save_data()
                print(f"  {GREEN}[+] Added {qty}x {dish.name} (${dish.price * qty:,.2f}) to Table {tbl.table_no}!{RESET}")
                time.sleep(0.8)

            elif action == "2":
                self.browse_menu_catalog(pause_after=True)

            elif action == "3":
                self.search_dish_flow()

            elif action == "4":
                if not tbl.orders:
                    print(f"  {RED}[!] Cart is empty.{RESET}")
                    time.sleep(1)
                    continue
                code = input_string("  Enter Dish Code to update quantity (or '0' to back): ").upper()
                if code in ("0", "BACK", "CANCEL"):
                    continue
                existing = next((o for o in tbl.orders if o.item.code == code), None)
                if not existing:
                    print(f"  {RED}[!] Dish '{code}' is not in current order.{RESET}")
                    time.sleep(1)
                    continue
                new_qty = input_int(f"  Enter new quantity for '{existing.item.name}' (0 to remove): ", min_val=0)
                tbl.update_item_quantity(code, new_qty)
                self.save_data()
                print(f"  {GREEN}[✓] Quantity updated successfully!{RESET}")
                time.sleep(0.8)

            elif action == "5":
                if not tbl.orders:
                    print(f"  {RED}[!] Cart is empty.{RESET}")
                    time.sleep(1)
                    continue
                code = input_string("  Enter Dish Code to remove from order (or '0' to back): ").upper()
                if code in ("0", "BACK", "CANCEL"):
                    continue
                tbl.remove_item(code)
                self.save_data()
                print(f"  {GREEN}[✓] Dish removed from cart.{RESET}")
                time.sleep(0.8)

            elif action == "6":
                self.save_data()
                print(f"\n  {GREEN}✓ [KOT DISPATCHED] Kitchen Order Ticket sent to Executive Chef!{RESET}")
                time.sleep(1.2)
                break
            else:
                print(f"  {RED}[!] Invalid choice. Please choose [1-6].{RESET}")
                time.sleep(0.8)

    # -------------------------------------------------------------------------
    # FEATURE 4: BROWSE & SEARCH MENU CATALOG
    # -------------------------------------------------------------------------
    def browse_menu_catalog(self, pause_after=True):
        """Displays categorized menu catalog with dietary indicators."""
        clear_screen()
        self.print_header("CULINARY FOOD & BEVERAGE MENU")

        categories = ["Starters", "Main Course", "Breads", "Rice", "Desserts", "Beverages"]

        # Group items by category
        for cat in categories:
            items = [item for item in self.menu.values() if item.category.lower() == cat.lower()]
            if items:
                print(f"\n  {BOLD}{MAGENTA}--- {cat.upper()} ---{RESET}")
                print(f"  {'CODE':<8} | {'DISH TITLE':<34} | {'DIET TYPE':<12} | {'PRICE ($)':<10}")
                print(f"  {'-'*70}")
                for it in sorted(items, key=lambda x: x.code):
                    print(f"  {it.code:<8} | {it.name:<34} | {it.veg_badge:<21} | ${it.price:<9.2f}")

        # Items in other categories if any
        other_items = [item for item in self.menu.values() if item.category.capitalize() not in categories]
        if other_items:
            print(f"\n  {BOLD}{MAGENTA}--- CHEF'S SPECIALS ---{RESET}")
            print(f"  {'CODE':<8} | {'DISH TITLE':<34} | {'DIET TYPE':<12} | {'PRICE ($)':<10}")
            print(f"  {'-'*70}")
            for it in sorted(other_items, key=lambda x: x.code):
                print(f"  {it.code:<8} | {it.name:<34} | {it.veg_badge:<21} | ${it.price:<9.2f}")

        print(f"\n{CYAN}+--------------------------------------------------------------------------+{RESET}")
        if pause_after:
            pause_prompt()

    def search_dish_flow(self):
        """Allows keyword search across dish names, categories, and codes."""
        query = input("  Search dish by keyword or code: ").strip().lower()
        if not query:
            return

        matches = [
            it for it in self.menu.values()
            if query in it.name.lower() or query in it.category.lower() or query == it.code.lower()
        ]

        if not matches:
            print(f"  {YELLOW}No matching dishes found for '{query}'.{RESET}")
        else:
            print(f"\n  {BOLD}Search Results for '{query}':{RESET}")
            print(f"  {'CODE':<8} | {'DISH TITLE':<30} | {'CATEGORY':<14} | {'PRICE ($)':<10}")
            print(f"  {'-'*68}")
            for m in matches:
                print(f"  {m.code:<8} | {m.name:<30} | {m.category:<14} | ${m.price:<9.2f}")
        time.sleep(1.8)

    # -------------------------------------------------------------------------
    # FEATURE 5: BILLING, TAX INVOICING & CASH TENDER DESK
    # -------------------------------------------------------------------------
    def settle_bill_flow(self):
        """
        Comprehensive POS Settlement workflow.
        Computes subtotal, discounts, GST, service charge, tenders cash change,
        prints ASCII tax invoice, saves invoice file, and vacates table.
        """
        clear_screen()
        self.print_header("SETTLE BILL & PRINT OFFICIAL TAX INVOICE")

        occupied_with_orders = [t for t in self.tables.values() if t.is_occupied and t.orders]
        if not occupied_with_orders:
            print(f"\n  {YELLOW}[!] No dining tables have active food orders ready for billing.{RESET}")
            pause_prompt()
            return

        print(f"\n  {BOLD}Select Dining Table Ready for Settlement:{RESET}")
        for t in occupied_with_orders:
            print(f"    • Table {t.table_no} : {t.customer_name} ({t.total_dishes_count} items | Subtotal: ${t.subtotal:,.2f})")

        print()
        tbl_no = input_int("  Enter Table Number to Settle (0 to return): ", min_val=0, max_val=len(self.tables))
        if tbl_no == 0:
            return
        tbl = self.tables.get(tbl_no)

        if not tbl or not tbl.is_occupied or not tbl.orders:
            print(f"  {RED}[!] Invalid table selection or no running order found.{RESET}")
            pause_prompt()
            return

        # 1. Compute Subtotal
        subtotal = tbl.subtotal

        clear_screen()
        self.print_header(f"BILLING DESK - TABLE {tbl.table_no} ({tbl.customer_name.upper()})")

        print(f"\n  {BOLD}Itemized Dining Order Review:{RESET}")
        print(f"  {'#':<3} | {'DISH NAME':<32} | {'QTY':<4} | {'RATE':<8} | {'AMOUNT'}")
        print(f"  {'-'*66}")
        for idx, ord_it in enumerate(tbl.orders, 1):
            d = ord_it.item
            print(f"  {idx:<3} | {d.name:<32} | {ord_it.quantity:<4} | ${d.price:<7.2f} | ${ord_it.subtotal:,.2f}")
        print(f"  {'-'*66}")
        print(f"  Food & Beverage Gross Subtotal        : {BOLD}${subtotal:,.2f}{RESET}\n")

        # 2. Coupon Discount Processing
        print(f"  {CYAN}Available Coupons: WELCOME10 (10% Off) | KOMAL20 (20% Off) | FLAT50 ($50 Off){RESET}")
        coupon_input = input("  Apply Discount Coupon Code (or press Enter to skip): ").strip().upper()

        discount = 0.0
        coupon_applied = None

        if coupon_input in self.coupons:
            cp_data = self.coupons[coupon_input]
            if "discount_pct" in cp_data:
                discount = subtotal * (cp_data["discount_pct"] / 100.0)
            elif "flat_amount" in cp_data:
                discount = min(subtotal, cp_data["flat_amount"])
            coupon_applied = coupon_input
            print(f"  {GREEN}[✓] Coupon '{coupon_input}' Applied! Discount: -${discount:,.2f}{RESET}")
        elif coupon_input:
            print(f"  {YELLOW}[!] Invalid or expired coupon. Proceeding without discount.{RESET}")

        # 3. Tax & Service Charge Calculations
        taxable_amount = max(0.0, subtotal - discount)
        gst = taxable_amount * (self.tax_rate / 100.0)
        service_charge = taxable_amount * (self.service_rate / 100.0)
        net_payable = round(taxable_amount + gst + service_charge, 2)

        print(f"  Central & State GST ({self.tax_rate}%)               : +${gst:,.2f}")
        print(f"  Staff Service Pool ({self.service_rate}%)            : +${service_charge:,.2f}")
        print(f"  {CYAN}+--------------------------------------------------------------------------+{RESET}")
        print(f"  {BOLD}TOTAL PAYABLE AMOUNT                   : {GREEN}${net_payable:,.2f}{RESET}")
        print(f"{CYAN}+--------------------------------------------------------------------------+{RESET}")

        # 4. Payment Method Selection & Tender Calculator
        print(f"\n  {BOLD}Select Payment Method:{RESET}")
        print("    [1] Cash Currency")
        print("    [2] Credit / Debit Card (Swipe / Chip)")
        print("    [3] UPI / QR Code Digital Transfer")
        pay_choice = input_int("  Select Payment Mode [1-3]: ", min_val=1, max_val=3, default=1)
        pay_mode = {1: "Cash", 2: "Credit/Debit Card", 3: "UPI / QR Code"}[pay_choice]

        change_return = 0.0
        tendered = net_payable

        # Cash Tender Calculator (Classic POS concept taught in computer science)
        if pay_mode == "Cash":
            print()
            tendered = input_float(f"  Enter Cash Amount Tendered by Customer (>= ${net_payable:,.2f}): ", min_val=net_payable, default=net_payable)
            change_return = round(tendered - net_payable, 2)
            if change_return > 0:
                print(f"  {BOLD}{YELLOW}>> RETURN CHANGE TO GUEST: ${change_return:,.2f}{RESET}")

        # 5. Generate Official Invoice
        bill_id = f"BILL-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        invoice_lines = [
            "+======================================================================+",
            "|                  THE KOMAL 5STARS RESTAURANT & BAR                   |",
            "|                     OFFICIAL DINING TAX INVOICE                      |",
            "+======================================================================+",
            f"  Invoice ID  : {bill_id:<27} Table   : Table {tbl.table_no}",
            f"  Date & Time : {datetime.now().strftime('%d-%b-%Y %I:%M %p'):<27} Guest   : {tbl.customer_name}",
            f"  Payment Mode: {pay_mode:<27} Status  : PAID & SETTLED",
            "+----------------------------------------------------------------------+",
            f"  {'#':<3} | {'DISH DESCRIPTION':<30} | {'QTY':<4} | {'RATE':<8} | {'TOTAL ($)'}",
            "  " + "-"*68
        ]

        for idx, itm in enumerate(tbl.orders, 1):
            dish = itm.item
            invoice_lines.append(f"  {idx:<3} | {dish.name:<30} | {itm.quantity:<4} | ${dish.price:<7.2f} | ${itm.subtotal:>8.2f}")

        invoice_lines.extend([
            "  " + "-"*68,
            f"  Gross Food & Beverage Subtotal                     : ${subtotal:>10.2f}"
        ])

        if discount > 0:
            invoice_lines.append(f"  Promotional Discount ({coupon_applied})                   : -${discount:>9.2f}")

        invoice_lines.extend([
            f"  Central & State GST ({self.tax_rate}%)                             : +${gst:>9.2f}",
            f"  Staff Service Pool ({self.service_rate}%)                          : +${service_charge:>9.2f}",
            "+----------------------------------------------------------------------+",
            f"  NET PAYABLE AMOUNT                                 : ${net_payable:>10.2f}",
            f"  Amount Tendered ({pay_mode})                       : ${tendered:>10.2f}",
            f"  Balance Change Returned                            : ${change_return:>10.2f}",
            "+======================================================================+",
            "|            THANK YOU FOR DINING WITH US! VISIT AGAIN SOON!           |",
            "+======================================================================+"
        ])

        invoice_text = "\n".join(invoice_lines)

        # 6. Save Invoice to Disk
        receipt_filename = f"{bill_id}.txt"
        receipt_path = os.path.join(RECEIPTS_DIR, receipt_filename)
        try:
            with open(receipt_path, "w", encoding="utf-8") as f:
                f.write(invoice_text)
        except Exception as e:
            print(f"  {RED}[!] Could not save receipt file: {e}{RESET}")

        # 7. Record Transaction into Historical Audit Ledger
        sale_entry = {
            "bill_id": bill_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "table_no": tbl.table_no,
            "customer": tbl.customer_name,
            "subtotal": subtotal,
            "discount": discount,
            "coupon": coupon_applied or "",
            "gst": gst,
            "service_charge": service_charge,
            "net_total": net_payable,
            "payment_mode": pay_mode,
            "items": [
                {"code": ord_it.item.code, "name": ord_it.item.name, "quantity": ord_it.quantity, "rate": ord_it.item.price}
                for ord_it in tbl.orders
            ]
        }
        self.sales_history.append(sale_entry)

        # 8. Vacate Table
        guest_name = tbl.customer_name
        tbl.vacate()
        self.save_data()

        # Display Completed Invoice
        clear_screen()
        print(f"\n{YELLOW}{invoice_text}{RESET}\n")
        print(f"  {GREEN}[✓] Bill settled successfully for Table {tbl_no} ({guest_name})!{RESET}")
        print(f"  {GREEN}[✓] Table {tbl_no} is now cleaned, sanitized, and marked VACANT.{RESET}")
        print(f"  {CYAN}[✓] Tax memo written to disk: {receipt_filename}{RESET}")
        pause_prompt()

    # -------------------------------------------------------------------------
    # FEATURE 6: TABLE MANAGEMENT DESK (TRANSFER, VIEW, CLEAR)
    # -------------------------------------------------------------------------
    def view_table_order_flow(self):
        """Displays current running order of any selected table."""
        tbl_no = input_int("  Enter Table Number to inspect (1-8, 0 to return): ", min_val=0, max_val=len(self.tables))
        if tbl_no == 0:
            return
        tbl = self.tables.get(tbl_no)
        if not tbl:
            return

        clear_screen()
        self.print_header(f"ACTIVE ORDERS AUDIT - TABLE {tbl.table_no}")

        print(f"  Table Status : {RED if tbl.is_occupied else GREEN}{tbl.status.upper()}{RESET}")
        print(f"  Guest Name   : {tbl.customer_name or 'N/A'}")
        print(f"  Seated Time  : {tbl.checkin_time or 'N/A'}")
        print(f"  Capacity     : {tbl.capacity} Guests\n")

        if tbl.orders:
            print(f"  {'#':<3} | {'CODE':<7} | {'DISH NAME':<32} | {'QTY':<4} | {'RATE':<8} | {'TOTAL ($)'}")
            print(f"  {'-'*68}")
            for idx, ord_it in enumerate(tbl.orders, 1):
                d = ord_it.item
                print(f"  {idx:<3} | {d.code:<7} | {d.name:<32} | {ord_it.quantity:<4} | ${d.price:<7.2f} | ${ord_it.subtotal:,.2f}")
            print(f"  {'-'*68}")
            print(f"  Running Subtotal: {GREEN}${tbl.subtotal:,.2f}{RESET}")
        else:
            print(f"  {YELLOW}No active dishes currently ordered on this table.{RESET}")

        print(f"\n  {BOLD}Options:{RESET} [1] Vacate/Clear Table  [2] Transfer Table  [3] Return")
        opt = input("  Select [1-3]: ").strip()

        if opt == "1":
            if input(f"  Clear Table {tbl.table_no} and vacate? (y/n): ").strip().lower() == "y":
                tbl.vacate()
                self.save_data()
                print(f"  {GREEN}[✓] Table {tbl.table_no} has been vacated.{RESET}")
                time.sleep(1)
        elif opt == "2":
            self.transfer_table_flow(from_table_no=tbl.table_no)

    def transfer_table_flow(self, from_table_no=None):
        """Transfers guest and running order from one table to another."""
        if from_table_no is None:
            from_table_no = input_int("  Enter Source Table Number (to move from, 0 to return): ", min_val=0, max_val=len(self.tables))
            if from_table_no == 0:
                return

        src = self.tables.get(from_table_no)
        if not src or not src.is_occupied:
            print(f"  {RED}[!] Source table {from_table_no} is not occupied.{RESET}")
            pause_prompt()
            return

        to_table_no = input_int("  Enter Target Table Number (to move into, 0 to return): ", min_val=0, max_val=len(self.tables))
        if to_table_no == 0:
            return
        dst = self.tables.get(to_table_no)

        if not dst:
            print(f"  {RED}[!] Target table does not exist.{RESET}")
            pause_prompt()
            return

        if dst.is_occupied:
            print(f"  {RED}[!] Target Table {to_table_no} is already occupied by {dst.customer_name}!{RESET}")
            pause_prompt()
            return

        # Perform Transfer
        dst.seat_guests(src.customer_name)
        dst.orders = src.orders
        dst.checkin_time = src.checkin_time
        src.vacate()
        self.save_data()

        print(f"\n  {GREEN}[✓] Table transfer successful! Party moved from Table {from_table_no} to Table {to_table_no}.{RESET}")
        pause_prompt()

    # -------------------------------------------------------------------------
    # FEATURE 7: FULL MENU CRUD (CREATE, READ, UPDATE, DELETE)
    # -------------------------------------------------------------------------
    def menu_crud_desk(self):
        """Full CRUD management desk for the culinary menu catalog."""
        while True:
            clear_screen()
            self.print_header("CULINARY MENU CATALOG - CRUD MANAGEMENT DESK")

            print(f"  Total Menu Items: {BOLD}{len(self.menu)}{RESET} Dishes Registered\n")
            print(f"  {BOLD}[1]{RESET} View Complete Categorized Menu (READ)")
            print(f"  {BOLD}[2]{RESET} Add New Culinary Dish (CREATE)")
            print(f"  {BOLD}[3]{RESET} Update Existing Dish Price or Title (UPDATE)")
            print(f"  {BOLD}[4]{RESET} Delete Dish from Menu (DELETE)")
            print(f"  {BOLD}[5]{RESET} Search Dish by Name / Category (SEARCH)")
            print(f"  {BOLD}[6]{RESET} Return to Main POS Menu")
            print(f"{CYAN}+--------------------------------------------------------------------------+{RESET}")

            choice = input(f"  {YELLOW}Select Action [1-6]: {RESET}").strip()

            if choice == "1":
                self.browse_menu_catalog(pause_after=True)

            elif choice == "2":
                # CREATE
                clear_screen()
                self.print_header("ADD NEW DISH (MENU CRUD CREATE)")

                code = input_string("  Enter Unique Dish Code (e.g. MC-07, 601, or '0' to cancel): ").upper()
                if code in ("0", "BACK", "CANCEL"):
                    continue
                if code in self.menu:
                    print(f"  {RED}[!] A dish with code '{code}' already exists!{RESET}")
                    pause_prompt()
                    continue

                name = input_string("  Enter Dish Title / Description: ")
                print("\n  Select Category:")
                print("    [1] Starters  [2] Main Course  [3] Breads  [4] Rice  [5] Desserts  [6] Beverages")
                cat_choice = input_int("  Select [1-6]: ", min_val=1, max_val=6, default=2)
                cat_map = {1: "Starters", 2: "Main Course", 3: "Breads", 4: "Rice", 5: "Desserts", 6: "Beverages"}
                category = cat_map[cat_choice]

                price = input_float("  Enter Selling Price ($): ", min_val=1.0)
                is_veg_ans = input("  Is this dish Vegetarian? (y/n) [default: y]: ").strip().lower()
                is_veg = (is_veg_ans != "n")

                new_dish = MenuItem(code, name, category, price, is_veg)
                self.menu[code] = new_dish
                self.save_data()

                print(f"\n  {GREEN}[✓] Dish '{name}' ({code}) added to menu catalog successfully!{RESET}")
                pause_prompt()

            elif choice == "3":
                # UPDATE
                clear_screen()
                self.print_header("UPDATE DISH DETAILS (MENU CRUD UPDATE)")

                code = input_string("  Enter Dish Code to modify (or '0' to cancel): ").upper()
                if code in ("0", "BACK", "CANCEL"):
                    continue
                if code not in self.menu:
                    print(f"  {RED}[!] Dish code '{code}' not found.{RESET}")
                    pause_prompt()
                    continue

                dish = self.menu[code]
                print(f"\n  Current Dish Details: {dish.name} | Category: {dish.category} | Price: ${dish.price:.2f} | {dish.veg_badge}")
                print("  (Press Enter on any field to keep current value)\n")

                new_name = input(f"  Enter new name [{dish.name}]: ").strip()
                if new_name:
                    dish.name = new_name

                new_price_str = input(f"  Enter new price [${dish.price:.2f}]: ").strip()
                if new_price_str:
                    try:
                        dish.price = float(new_price_str)
                    except ValueError:
                        print(f"  {YELLOW}[!] Invalid price input. Retaining original price.{RESET}")

                new_veg_str = input(f"  Vegetarian? (y/n) [{'y' if dish.is_veg else 'n'}]: ").strip().lower()
                if new_veg_str in ["y", "n"]:
                    dish.is_veg = (new_veg_str == "y")

                self.save_data()
                print(f"\n  {GREEN}[✓] Dish '{dish.code}' updated successfully!{RESET}")
                pause_prompt()

            elif choice == "4":
                # DELETE
                clear_screen()
                self.print_header("DELETE DISH FROM MENU (MENU CRUD DELETE)")

                code = input_string("  Enter Dish Code to delete (or '0' to cancel): ").upper()
                if code in ("0", "BACK", "CANCEL"):
                    continue
                if code not in self.menu:
                    print(f"  {RED}[!] Dish code '{code}' not found.{RESET}")
                    pause_prompt()
                    continue

                dish = self.menu[code]
                confirm = input(f"  {RED}Are you sure you want to delete '{dish.name}' ({code})? (y/n): {RESET}").strip().lower()
                if confirm == "y":
                    del self.menu[code]
                    self.save_data()
                    print(f"\n  {GREEN}[✓] Dish '{dish.name}' has been deleted from the catalog.{RESET}")
                else:
                    print("  Deletion canceled.")
                pause_prompt()

            elif choice == "5":
                self.search_dish_flow()

            elif choice == "6":
                break

    # -------------------------------------------------------------------------
    # FEATURE 8: RESTAURANT REVENUE AUDIT & SALES ANALYTICS
    # -------------------------------------------------------------------------
    def sales_analytics_desk(self):
        """Displays revenue stats, tax breakdown, and top-selling dishes bar chart."""
        clear_screen()
        self.print_header("REVENUE AUDIT & SALES PERFORMANCE ANALYTICS")

        if not self.sales_history:
            print(f"\n  {YELLOW}No settled transactions recorded yet. Settle dining bills to view analytics!{RESET}")
            pause_prompt()
            return

        total_bills = len(self.sales_history)
        gross_rev = sum(s["net_total"] for s in self.sales_history)
        total_gst = sum(s["gst"] for s in self.sales_history)
        total_service = sum(s["service_charge"] for s in self.sales_history)
        total_discount = sum(s.get("discount", 0.0) for s in self.sales_history)
        avg_check = gross_rev / total_bills if total_bills else 0.0

        print(f"\n  {BOLD}{WHITE}FINANCIAL SUMMARY:{RESET}")
        print(f"    • Total Invoices Settled       : {BOLD}{total_bills}{RESET}")
        print(f"    • Net Restaurant Revenue       : {BOLD}{GREEN}${gross_rev:,.2f}{RESET}")
        print(f"    • Central & State GST Pooled   : ${total_gst:,.2f}")
        print(f"    • Staff Service Pool (5%)      : ${total_service:,.2f}")
        print(f"    • Customer Discounts Granted   : ${total_discount:,.2f}")
        print(f"    • Average Dining Check / Table : ${avg_check:,.2f}")

        # Top 5 Best-Selling Dishes with ASCII Bar Chart
        dish_sales = {}
        for sale in self.sales_history:
            for itm in sale.get("items", []):
                name = itm.get("name", "Unknown")
                q = itm.get("quantity", 1)
                dish_sales[name] = dish_sales.get(name, 0) + q

        if dish_sales:
            print(f"\n  {BOLD}{WHITE}TOP-SELLING CULINARY DISHES (POPULARITY CHART):{RESET}")
            top_dishes = sorted(dish_sales.items(), key=lambda x: x[1], reverse=True)[:5]
            max_qty = top_dishes[0][1] if top_dishes else 1

            for name, qty in top_dishes:
                bar_len = int((qty / max_qty) * 20)
                bar_str = f"{CYAN}{'█' * bar_len}{' ' * (20 - bar_len)}{RESET}"
                print(f"    {name:<28} |{bar_str}| {qty:>3} orders")

        # Historical Invoices Table
        print(f"\n  {BOLD}{WHITE}RECENT SETTLED INVOICES AUDIT:{RESET}")
        print(f"  {'INVOICE ID':<22} | {'TABLE':<8} | {'GUEST':<16} | {'PAYMENT':<12} | {'AMOUNT ($)'}")
        print(f"  {'-'*72}")
        for s in self.sales_history[-6:]:
            t_str = f"Table {s.get('table_no', '?')}"
            print(f"  {s['bill_id']:<22} | {t_str:<8} | {s['customer'][:16]:<16} | {s['payment_mode']:<12} | ${s['net_total']:<10.2f}")

        print(f"\n{CYAN}+--------------------------------------------------------------------------+{RESET}")
        pause_prompt()

    # -------------------------------------------------------------------------
    # MAIN APPLICATION RUNNER LOOP
    # -------------------------------------------------------------------------
    def run(self):
        """Main application lifecycle controller."""
        while True:
            clear_screen()
            self.print_header("FRONT DESK & POS COMMAND CENTER")

            print(f"  {BOLD}[1]{RESET} View Live Dining Floor Plan (Seating Grid)")
            print(f"  {BOLD}[2]{RESET} Seat Guests & Allocate Table")
            print(f"  {BOLD}[3]{RESET} Place / Add Food Order (Kitchen KOT Dispatch)")
            print(f"  {BOLD}[4]{RESET} Browse Restaurant Food & Beverage Menu")
            print(f"  {BOLD}[5]{RESET} Settle Dining Bill & Print Official Tax Invoice")
            print(f"  {BOLD}[6]{RESET} Table Floor Management Desk (Transfer / Clear)")
            print(f"  {BOLD}[7]{RESET} Culinary Menu Catalog - CRUD Management Desk")
            print(f"  {BOLD}[8]{RESET} Sales Revenue & Popular Dishes Analytics")
            print(f"  {BOLD}[9]{RESET} Exit Application")
            print(f"{CYAN}+--------------------------------------------------------------------------+{RESET}")

            choice = input(f"  {YELLOW}Select Option [1-9]: {RESET}").strip()

            if choice == "1":
                self.show_floor_plan()
            elif choice == "2":
                self.seat_guest_flow()
            elif choice == "3":
                self.take_order_flow()
            elif choice == "4":
                self.browse_menu_catalog(pause_after=True)
            elif choice == "5":
                self.settle_bill_flow()
            elif choice == "6":
                clear_screen()
                self.print_header("TABLE FLOOR MANAGEMENT DESK")
                print("  [1] View Table Running Order  [2] Transfer Table  [3] Return")
                sub = input("  Select [1-3]: ").strip()
                if sub == "1":
                    self.view_table_order_flow()
                elif sub == "2":
                    self.transfer_table_flow()
            elif choice == "7":
                self.menu_crud_desk()
            elif choice == "8":
                self.sales_analytics_desk()
            elif choice == "9":
                print(f"\n  {GREEN}Thank you for using The Komal 5Stars Restaurant POS.{RESET}")
                print(f"  {CYAN}All records securely synchronized to database. Goodbye!{RESET}\n")
                sys.exit(0)
            else:
                print(f"  {RED}[!] Invalid selection! Please enter a number between 1 and 9.{RESET}")
                time.sleep(1)


if __name__ == "__main__":
    pos = RestaurantPOS()
    pos.run()
