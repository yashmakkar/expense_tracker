CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS subcategories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    UNIQUE (name, category_id)
);

CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    type TEXT
);

CREATE TABLE IF NOT EXISTS payment_methods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    paid_by INTEGER NOT NULL REFERENCES users(id) ON UPDATE CASCADE,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON UPDATE CASCADE,
    subcategory_id INTEGER REFERENCES subcategories(id) ON UPDATE CASCADE,
    group_id INTEGER REFERENCES groups(id) ON UPDATE CASCADE,
    payment_method_id INTEGER NOT NULL REFERENCES payment_methods(id) ON UPDATE CASCADE,
    description TEXT,
    expense_type TEXT NOT NULL CHECK (expense_type IN ('expense', 'income')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(date);
CREATE INDEX IF NOT EXISTS idx_expenses_category_id ON expenses(category_id);
CREATE INDEX IF NOT EXISTS idx_expenses_subcategory_id ON expenses(subcategory_id);
CREATE INDEX IF NOT EXISTS idx_subcategories_category_id ON subcategories(category_id);
CREATE INDEX IF NOT EXISTS idx_expenses_paid_by ON expenses(paid_by);
CREATE INDEX IF NOT EXISTS idx_expenses_payment_method_id ON expenses(payment_method_id);

INSERT INTO users (name) VALUES
    ('Yash'),
    ('Simpi'),
    ('Rajender')
ON CONFLICT DO NOTHING;

INSERT INTO categories (name, is_active) VALUES
    ('Transport', 1),
    ('Shopping', 1),
    ('Bills', 1),
    ('Travel', 1),
    ('Salary', 1),
    ('Other', 1),
    ('Fuel', 1),
    ('Groceries', 1),
    ('Dining', 1),
    ('Medicine', 1),
    ('Play', 1),
    ('Online Shopping', 1),
    ('Loan', 1)
ON CONFLICT DO NOTHING;

INSERT INTO subcategories (name, category_id) VALUES
    ('Clothes', (SELECT id FROM categories WHERE name = 'Shopping')),
    ('Utilities', (SELECT id FROM categories WHERE name = 'Shopping')),
    ('Others', (SELECT id FROM categories WHERE name = 'Shopping')),
    ('Clothes', (SELECT id FROM categories WHERE name = 'Online Shopping')),
    ('Utilities', (SELECT id FROM categories WHERE name = 'Online Shopping')),
    ('Others', (SELECT id FROM categories WHERE name = 'Online Shopping'))
ON CONFLICT (name, category_id) DO NOTHING;

INSERT INTO payment_methods (name) VALUES
    ('UPI'),
    ('Credit Card'),
    ('Debit Card'),
    ('Cash'),
    ('Net Banking'),
    ('Auto Debit')
ON CONFLICT (name) DO NOTHING;
