# """
# init_db.py — Green Mart database setup

# Run this ONCE (or whenever you want a fresh database) to create
# database.db with a products table and a few starter products.

#     python init_db.py

# Safe to re-run: it drops and recreates the tables each time, so don't
# run it after you've placed real orders you want to keep.
# """

# import sqlite3

# DB_PATH = "database.db"

# SCHEMA = """
# DROP TABLE IF EXISTS products;
# DROP TABLE IF EXISTS orders;
# DROP TABLE IF EXISTS order_items;

# CREATE TABLE products (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     name TEXT NOT NULL,
#     category TEXT NOT NULL,
#     price REAL NOT NULL,
#     unit TEXT NOT NULL DEFAULT 'unit',
#     stock INTEGER NOT NULL DEFAULT 0,
#     low_stock_threshold INTEGER NOT NULL DEFAULT 5,
#     image_url TEXT,
#     description TEXT,
#     sku TEXT
# );

# CREATE TABLE orders (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     full_name TEXT NOT NULL,
#     phone TEXT NOT NULL,
#     address TEXT NOT NULL,
#     city TEXT,
#     postal_code TEXT,
#     notes TEXT,
#     payment_method TEXT NOT NULL,
#     subtotal REAL NOT NULL,
#     delivery_fee REAL NOT NULL,
#     total REAL NOT NULL,
#     created_at TEXT DEFAULT CURRENT_TIMESTAMP
# );

# CREATE TABLE order_items (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     order_id INTEGER NOT NULL,
#     product_id INTEGER NOT NULL,
#     product_name TEXT NOT NULL,
#     price REAL NOT NULL,
#     quantity INTEGER NOT NULL,
#     FOREIGN KEY (order_id) REFERENCES orders (id),
#     FOREIGN KEY (product_id) REFERENCES products (id)
# );
# """

# SEED_PRODUCTS = [
#     # name, category, price, unit, stock, low_stock_threshold, image_url, description, sku
#     ("Fresh Red Apples", "Fruits & Vegetables", 280, "kg", 42, 5, None,
#      "Crisp, juicy apples picked fresh and stored cold to lock in flavour.", "GM-001"),
#     ("Bananas", "Fruits & Vegetables", 120, "dozen", 3, 5, None,
#      "Naturally ripened bananas, sweet and soft.", "GM-002"),
#     ("Tomatoes", "Fruits & Vegetables", 90, "kg", 60, 8, None,
#      "Farm-fresh tomatoes, perfect for curries and salads.", "GM-003"),
#     ("Potatoes", "Fruits & Vegetables", 70, "kg", 100, 10, None,
#      "Everyday staple potatoes, sourced locally.", "GM-004"),
#     ("Full Cream Milk", "Dairy & Bakery", 220, "litre", 25, 5, None,
#      "Pasteurized full-cream milk, delivered chilled.", "GM-005"),
#     ("Brown Bread", "Dairy & Bakery", 150, "loaf", 0, 5, None,
#      "Freshly baked whole-wheat bread, baked daily in-store.", "GM-006"),
#     ("Farm Eggs (Dozen)", "Dairy & Bakery", 340, "dozen", 18, 6, None,
#      "Free-range eggs, dozen pack.", "GM-007"),
#     ("Basmati Rice", "Pantry Staples", 450, "5kg bag", 30, 5, None,
#      "Aged basmati rice with long grains and a fragrant aroma.", "GM-008"),
#     ("Wheat Atta", "Pantry Staples", 380, "5kg bag", 4, 5, None,
#      "Stone-ground whole wheat flour for soft rotis.", "GM-009"),
#     ("Cooking Oil", "Pantry Staples", 620, "1L bottle", 22, 5, None,
#      "Light, refined cooking oil suitable for everyday use.", "GM-010"),
#     ("Chicken Breast", "Meat & Fish", 480, "kg", 15, 4, None,
#      "Fresh, boneless chicken breast — cleaned and ready to cook.", "GM-011"),
#     ("Rohu Fish", "Meat & Fish", 550, "kg", 8, 4, None,
#      "Freshwater fish, cleaned and descaled.", "GM-012"),
#     ("Orange Juice", "Beverages", 180, "1L carton", 26, 6, None,
#      "100% orange juice, no added sugar.", "GM-013"),
#     ("Green Tea", "Beverages", 260, "25 bags", 40, 6, None,
#      "Light, antioxidant-rich green tea bags.", "GM-014"),
#     ("Potato Chips", "Snacks", 90, "pack", 55, 8, None,
#      "Crunchy salted potato chips.", "GM-015"),
#     ("Assorted Biscuits", "Snacks", 140, "pack", 33, 8, None,
#      "A family pack of assorted sweet biscuits.", "GM-016"),
# ]


# def main():
#     conn = sqlite3.connect(DB_PATH)
#     cur = conn.cursor()
#     cur.executescript(SCHEMA)
#     cur.executemany(
#         """INSERT INTO products
#            (name, category, price, unit, stock, low_stock_threshold, image_url, description, sku)
#            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
#         SEED_PRODUCTS,
#     )
#     conn.commit()
#     conn.close()
#     print(f"Database ready at {DB_PATH} — {len(SEED_PRODUCTS)} products seeded.")


# if __name__ == "__main__":
#     main()
