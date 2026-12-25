# 🍽️ The Komal 5Stars Fine Dining Restaurant & POS (CLI Edition)
> **Academic & Commercial Grade Point-of-Sale (POS) System for Python Instruction & Viva Exam**

---

## 📌 1. Overview & Pedagogical Purpose
This project is engineered as a **pedagogical benchmark** for teaching Core and Advanced Python concepts to computer science and software engineering students. It transforms a standard CLI program into a modular, production-ready Point-of-Sale (POS) application that simulates real-world fine-dining restaurant operations.

Students will learn how to build enterprise terminal software using clean **Object-Oriented Programming (OOP)**, crash-proof **Defensive Programming**, dynamic **JSON Data Persistence**, interactive **ASCII Terminal UI/UX**, and real-time **Financial Math & Billing Logic**.

---

## 🏗️ 2. Architectural Design & Class Hierarchy

```
                                 ┌────────────────┐
                                 │   Restaurant   │
                                 │   Data (JSON)  │
                                 └───────▲────────┘
                                         │ Loads & Persists
                                         ▼
                                ┌─────────────────┐
                                │  RestaurantPOS  │ (Controller / Front Desk)
                                └───────┬─────────┘
                                        │
           ┌────────────────────────────┼───────────────────────────┐
           ▼                            ▼                           ▼
   ┌───────────────┐            ┌───────────────┐           ┌───────────────┐
   │ DiningTable   │ (x8)       │   MenuItem    │ (Catalog) │ Sales Ledger  │
   └───────┬───────┘            └───────▲───────┘           │ (Financials)  │
           │                            │                   └───────────────┘
           ▼                            │
   ┌───────────────┐                    │
   │   OrderItem   │ ───────────────────┘
   └───────────────┘ (Links dish + quantity + subtotal)
```

### 🧩 Core Classes Explained for Students
| Class | File Location | Responsibility & CS Concepts Taught |
| :--- | :--- | :--- |
| `MenuItem` | [`main.py`](file:///E:/KOMAL%20PROJECTS/PYTHON/01_CONSOLE_APP_PROJECTS/Project_1_Restaurant_Management_System/main.py#L30-L75) | **Data Encapsulation & Serialization**: Represents an individual dish (code, title, category, price, veg/non-veg flag). Features `@property` badge generator and `to_dict()` / `from_dict()` serialization. |
| `OrderItem` | [`main.py`](file:///E:/KOMAL%20PROJECTS/PYTHON/01_CONSOLE_APP_PROJECTS/Project_1_Restaurant_Management_System/main.py#L77-L115) | **Composition & Computed Properties**: Wraps a `MenuItem` with ordered quantity. Dynamically calculates line-item subtotal (`quantity * item.price`). |
| `DiningTable` | [`main.py`](file:///E:/KOMAL%20PROJECTS/PYTHON/01_CONSOLE_APP_PROJECTS/Project_1_Restaurant_Management_System/main.py#L117-L215) | **State Management & Aggregate Methods**: Tracks capacity (2 to 8 guests), current status (`Vacant` vs `Occupied`), guest name, check-in time, and collection of `OrderItem` objects. Implements `add_item()`, `update_item_quantity()`, `remove_item()`, and `vacate()`. |
| `RestaurantPOS` | [`main.py`](file:///E:/KOMAL%20PROJECTS/PYTHON/01_CONSOLE_APP_PROJECTS/Project_1_Restaurant_Management_System/main.py#L283-L1215) | **Master Controller (Facade Pattern)**: Coordinates floor plan rendering, guest allocation, order entry loop, coupon discount engine, GST & service charge math, cash tender calculator, menu catalog CRUD, and revenue analytics. |

---

## 🌟 3. Complete Feature Set

### 1. 🪑 Live Visual Dining Floor Plan Grid
- Renders a multi-column visual grid of **8 tables** with seat capacity badges:
  - Table 1 & 2: 2 Guests
  - Table 3, 4, 5: 4 Guests
  - Table 6 & 7: 6 Guests
  - Table 8: 8 Guests
- Dynamic color-coded status badges: `[VACANT]` (Green) vs `[OCCUPIED]` (Red).
- Live guest party name, dish count, and running cart subtotal shown directly in the floor map.

### 2. 📝 Guest Allocation Desk
- Displays vacant tables filtered by capacity.
- Seats guests with check-in timestamp.
- Crash-proof table number validation with `0 to cancel`.

### 3. 🍳 Interactive Kitchen Order Ticket (KOT) Desk
- Displays running order cart table with line numbers, dish code, name, dietary badge, quantity, unit rate, and line total.
- **Cart Actions:**
  - `[1]` Add Dish to Order (by code, e.g., `101`, `201`, `MC-01`).
  - `[2]` Browse Full Categorized Restaurant Menu.
  - `[3]` Search Dishes by Keyword or Category.
  - `[4]` Modify Item Quantity in Cart (entering `0` removes item).
  - `[5]` Remove Dish from Cart.
  - `[6]` Dispatch KOT to Kitchen & Save.

### 4. 📖 Categorized Menu Catalog & Keyword Search
- Dishes organized cleanly into: **Starters**, **Main Course**, **Breads**, **Rice**, **Desserts**, and **Beverages**.
- Vegetarian and Non-Vegetarian indicators: `[VEG]` (Green) and `[NON-VEG]` (Red).
- Real-time keyword filter across names, categories, and item codes.

### 5. 🧾 Complete Billing Counter & Cash Tender Engine
- **Itemized Dining Invoice Review** showing gross food subtotal.
- **Promotional Coupon Code Engine:**
  - `WELCOME10`: 10% Discount on subtotal
  - `KOMAL20`: 20% Discount on subtotal
  - `FLAT50`: Flat $50.00 Off
- **Statutory Taxation & Service Charge:**
  - 5% Central & State GST (computed on post-discount taxable amount)
  - 5% Staff Service Pool
- **Multi-Mode Payment Gateway:**
  - Cash (with **Tender Calculator & Change Return** calculation)
  - Credit / Debit Card
  - UPI / QR Code Digital Transfer
- **Official Print-Ready Tax Invoice:**
  - Formatted ASCII invoice printed in terminal.
  - Auto-saved to disk in `receipts/BILL-YYYYMMDDHHMMSS.txt`.
  - Automatically resets table back to clean `Vacant` state.

### 6. 🔀 Table Floor Management Desk
- Table-to-table transfer workflow (moves guest and active order safely).
- Manual table clear/vacate capability with confirmation.

### 7. 🛠️ Full Menu CRUD Desk (Create, Read, Update, Delete)
- **CREATE**: Add new culinary dish with custom code, title, category, price, and dietary flag.
- **READ**: View structured categorized menu catalog.
- **UPDATE**: Edit dish name, price, or dietary flag with fallback to current value on Enter.
- **DELETE**: Remove discontinued dishes with confirmation.
- **SEARCH**: Search catalog by name or code.

### 8. 📊 Restaurant Revenue Audit & Sales Performance Analytics
- Financial KPI Summary:
  - Total Invoices Settled
  - Net Restaurant Revenue
  - Total GST Pooled
  - Staff Service Pool Collected
  - Total Promotional Discounts Granted
  - Average Dining Check per Table
- **ASCII Popularity Bar Chart**: Visualizes Top 5 Best-Selling dishes using Unicode blocks (`████████`).
- Audit log of recent settled transactions.

---

## 🎓 4. Pedagogical & Teaching Guide (For Lab Instructors)

### Core Computer Science Concepts Illustrated
1. **Defensive Programming & Input Sanitization (`input_int`, `input_float`, `input_string`):**
   - Demonstrates how to prevent runtime errors (e.g. `ValueError` on empty string or non-numeric input) using `while True:` and `try...except` loops.
2. **Object Composition vs Inheritance:**
   - Demonstrates that `OrderItem` *has a* `MenuItem` rather than *is a* `MenuItem`.
   - `DiningTable` contains a list of `OrderItem` instances.
3. **Data Serialization & Deserialization:**
   - Shows how custom class instances are converted into JSON dictionaries (`to_dict()`) and reconstituted (`from_dict()`).
4. **Clean Code & ANSI Color Formatting:**
   - Elegant terminal UI using standard ANSI escape sequences with cross-platform fallback.
5. **Algorithmic Aggregation:**
   - Using Python dictionary frequency counting and `sorted(..., key=lambda x: x[1], reverse=True)` to generate horizontal bar charts without external chart libraries.

---

## 🧪 5. Viva Voce Questions & Model Answers

**Q1: How does the system prevent crashes when a user types letters instead of numbers?**  
> *Answer:* It routes all user prompts through centralized defensive validators (`input_int` and `input_float`). These use a `while True` loop with a `try...except ValueError` block that re-prompts the user until valid numeric data is entered.

**Q2: What is the relationship between `MenuItem`, `OrderItem`, and `DiningTable`?**  
> *Answer:* This demonstrates **Composition**. A `MenuItem` stores static catalog data. An `OrderItem` encapsulates a `MenuItem` reference plus an ordered `quantity`. A `DiningTable` holds a list of `OrderItem` objects (`self.orders`), dynamically computing the table subtotal via `@property`.

**Q3: How are discounts and taxes calculated mathematically in the billing engine?**  
> *Answer:*
> 1. $\text{Gross Subtotal} = \sum (\text{item.price} \times \text{quantity})$
> 2. $\text{Taxable Amount} = \max(0, \text{Gross Subtotal} - \text{Discount})$
> 3. $\text{GST (5\%)} = \text{Taxable Amount} \times 0.05$
> 4. $\text{Service Charge (5\%)} = \text{Taxable Amount} \times 0.05$
> 5. $\text{Net Payable} = \text{round}(\text{Taxable Amount} + \text{GST} + \text{Service Charge}, 2)$

**Q4: Where are receipts saved and how are they named?**  
> *Answer:* In the `receipts/` directory. Each receipt is named with a unique timestamp: `BILL-YYYYMMDDHHMMSS.txt`.

---

## 🚀 6. How to Run & Test
Run directly from terminal using standard Python 3.8+:

```bash
cd "E:\KOMAL PROJECTS\PYTHON\01_CONSOLE_APP_PROJECTS\Project_1_Restaurant_Management_System"
python main.py
```

### Quick Student Lab Practical Walkthrough:
1. Choose `[1]` to inspect the **Floor Plan** (notice Table 1-8 status).
2. Choose `[2]` to **Seat a Guest** on Table 2 (e.g. "Komal").
3. Choose `[3]` to **Take Food Order** for Table 2:
   - Add Dish `101` (Paneer Tikka, qty: 2).
   - Add Dish `201` (Paneer Butter Masala, qty: 1).
   - Add Dish `301` (Butter Garlic Naan, qty: 4).
   - Dispatch KOT `[6]`.
4. Choose `[5]` to **Settle Bill**:
   - Select Table 2.
   - Enter Coupon: `KOMAL20` (20% Off).
   - Choose Payment Mode: `[1] Cash`.
   - Enter tendered cash amount and observe the change return calculation.
   - Inspect the generated text invoice in `receipts/`.
5. Choose `[8]` to view **Sales Revenue Analytics** and the live dish popularity bar chart!
