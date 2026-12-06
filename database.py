# database.py
# Author: Noah Chavez

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_work_order(db_file, work_order_id):
    """Return one work order, or None if there is no work order with exactly this ID."""
    return query_one(
        db_file, "SELECT * FROM work_orders WHERE work_order_id = ?", (work_order_id,)
    )


def find_unit(db_file, unit):
    return query_one(db_file, "SELECT * FROM units WHERE unit = ?", (unit,))


def open_work_orders(db_file, unit):
    return query_all(
        db_file,
        "SELECT * FROM work_orders WHERE unit = ? AND status != 'fixed'",
        (unit,),
    )


def add_change_request(db_file, work_order_id, new_time):
    return change(
        db_file,
        "INSERT INTO change_requests (work_order_id, new_time) VALUES (?, ?)",
        (work_order_id, new_time),
    )


def find_request(db_file, number):
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    return query_all(db_file, "SELECT * FROM change_requests WHERE status = 'waiting'")


def approve_request(db_file, number):
    request = find_request(db_file, number)
    if request is None:
        return f"Request {number} not found."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE work_orders SET entry_time = ? WHERE work_order_id = ?",
        (request["new_time"], request["work_order_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    request = find_request(db_file, number)
    if request is None:
        return f"Request {number} not found."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_work_orders(db_file):
    return query_all(db_file, "SELECT * FROM work_orders")


def status_report(db_file):
    """Return how many work orders have each status."""
    sql = (
        "SELECT status, COUNT(*) AS work_orders "
        "FROM work_orders GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def set_entry_time(db_file, work_order_id, new_time):
    """Set the entry time on one work order."""
    change(
        db_file,
        "UPDATE work_orders SET entry_time = ? WHERE work_order_id = ?",
        (new_time, work_order_id),
    )


def work_order_ids(db_file):
    """Return the work order IDs for the dropdown."""
    sql = "SELECT work_order_id FROM work_orders ORDER BY work_order_id"
    return query_all(db_file, sql)


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS work_orders")
    conn.execute("DROP TABLE IF EXISTS units")
    conn.commit()
    conn.close()
    create_tables(db_file)
