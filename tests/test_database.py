import database


def make_db(tmp_path):
    db_file = str(tmp_path / "test.db")
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_work_orders(db_file)) == 2


def test_find_work_order_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_work_order(db_file, "W700")["unit"] == "2B"
    assert database.find_work_order(db_file, "w700") is None
    assert database.find_work_order(db_file, "W70") is None


def test_sql_in_a_work_order_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_work_order(db_file, "W700' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "W701", "Thursday 10:00 am")
    second = database.add_change_request(db_file, "W700", "Friday 1:00 pm")
    assert (first, second) == (1, 2)
    waiting = database.waiting_requests(db_file)
    assert [r["number"] for r in waiting] == [1, 2]
    assert database.find_work_order(db_file, "W701")["entry_time"] == "not set"


def test_approve_changes_the_entry_time_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "W701", "Thursday 10:00 am")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert (
        database.find_work_order(db_file, "W701")["entry_time"] == "Thursday 10:00 am"
    )
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "W701", "Thursday 10:00 am")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_work_order(db_file, "W701")["entry_time"] == "not set"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.find_work_order(db_file, "W701")["entry_time"] == "not set"


def test_status_report_counts_work_orders(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "reported", "work_orders": 1},
        {"status": "scheduled", "work_orders": 1},
    ]


def test_set_entry_time(tmp_path):
    db_file = make_db(tmp_path)
    database.set_entry_time(db_file, "W701", "Friday 1:00 pm")
    assert database.find_work_order(db_file, "W701")["entry_time"] == "Friday 1:00 pm"


def test_set_entry_time_leaves_other_rows_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.set_entry_time(db_file, "W701", "Friday 1:00 pm")
    other = database.find_work_order(db_file, "W700")
    assert other["entry_time"] == "Tuesday 9:00 am"
    assert other["status"] == "scheduled"
