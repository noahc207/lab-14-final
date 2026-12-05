CREATE TABLE IF NOT EXISTS units (
    unit TEXT PRIMARY KEY,
    tenant TEXT NOT NULL,
    building TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS work_orders (
    work_order_id TEXT PRIMARY KEY,
    unit TEXT NOT NULL,
    issue TEXT NOT NULL,
    status TEXT NOT NULL,
    entry_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    work_order_id TEXT NOT NULL,
    new_time TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO units VALUES ('2B', 'Lena Ford', 'North');
INSERT OR IGNORE INTO units VALUES ('4A', 'Omar Haddad', 'South');

INSERT OR IGNORE INTO work_orders VALUES ('W700', '2B', 'leaking faucet', 'scheduled', 'Tuesday 9:00 am');
INSERT OR IGNORE INTO work_orders VALUES ('W701', '4A', 'broken blinds', 'reported', 'not set');

