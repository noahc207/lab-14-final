# tools.py
# Author: Noah Chavez

import database


class ElmCourtTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_work_order,
            self.open_work_orders,
            self.request_entry_time,
            self.check_request,
        ]

    def look_up_work_order(self, work_order_id):
        """Look up the issue, status, and entry time of one work order.

        Args:
            work_order_id: The work order ID, like W700.
        """
        for word in work_order_id.upper().split():
            order = database.find_work_order(self.db_file, word.strip("?.!,"))
            if order is not None:
                return (
                    f"Work order {order['work_order_id']} ({order['issue']}) is "
                    f"{order['status']}. Entry time: {order['entry_time']}."
                )
        return "No work order with that ID was found. Work order IDs look like W700."

    def open_work_orders(self, unit):
        """List the work orders for one unit that are not fixed.

        Args:
            unit: The unit, like 2B.
        """
        for word in unit.upper().split():
            found = database.find_unit(self.db_file, word.strip("?.!,"))
            if found is not None:
                rows = database.open_work_orders(self.db_file, found["unit"])
                if not rows:
                    return f"Unit {found['unit']} has no open work orders."
                lines = [
                    f"{row['work_order_id']}: {row['issue']} ({row['status']})"
                    for row in rows
                ]
                return (
                    f"Open work orders for unit {found['unit']}: "
                    + "; ".join(lines)
                    + "."
                )
        return "No unit with that name was found. Units look like 2B."

    def request_entry_time(self, work_order_id, new_time):
        """Ask staff to change the entry time on one work order. Staff must approve it.

        Args:
            work_order_id: The work order ID, like W701.
            new_time: The new entry time, like Thursday 10:00 am.
        """
        work_order_id = work_order_id.upper()
        if database.find_work_order(self.db_file, work_order_id) is None:
            return (
                "No work order with that ID was found. Work order IDs look like W700."
            )
        number = database.add_change_request(self.db_file, work_order_id, new_time)
        return (
            f"Request {number} was sent to staff. The entry time has not changed yet."
        )

    def check_request(self, number):
        """Check what staff decided about one entry time request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        work_order_id = request["work_order_id"]
        if request["status"] == "waiting":
            return (
                f"Request {number} for work order {work_order_id} is waiting for staff."
            )
        return (
            f"Request {number} for work order {work_order_id} was {request['status']}."
        )

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_work_order":
            work_order_id = self.clean(arguments, "work_order_id")
            if work_order_id == "":
                return "The work order ID is missing. Ask the tenant for it."
            if not self.customer_said(history, work_order_id):
                return "The customer has not given that work order ID. Ask them for it."
            return self.look_up_work_order(work_order_id)
        if name == "open_work_orders":
            unit = self.clean(arguments, "unit")
            if unit == "":
                return "The unit is missing. Ask the tenant which unit."
            if not self.customer_said(history, unit):
                return "The customer has not given that unit. Ask them for it."
            return self.open_work_orders(unit)
        if name == "request_entry_time":
            work_order_id = self.clean(arguments, "work_order_id")
            new_time = self.clean(arguments, "new_time")
            if work_order_id == "" or new_time == "":
                return "The work order ID and the new entry time are both needed."
            if not self.customer_said(history, work_order_id):
                return "The customer has not given that work order ID. Ask them for it."
            if not self.customer_said(history, new_time):
                return "The customer has not given that entry time. Ask them for it."
            return self.request_entry_time(work_order_id, new_time)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the tenant for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False

    def check_request(self, number):
        """Check what staff decided about an entry time request the tenant filed earlier.

        Args:
            number: The request number, a plain number like 3. Not a work order ID.
        """
