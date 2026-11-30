import database
from tools import ElmCourtTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return ElmCourtTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_the_id_inside_a_sentence(tmp_path):
    tools = make_tools(tmp_path)
    sentence = "When is someone coming for W700?"
    reply = tools.run(
        "look_up_work_order", {"work_order_id": sentence}, customer(sentence)
    )
    assert "Tuesday 9:00 am" in reply


def test_open_work_orders_lists_only_that_unit(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "open_work_orders",
        {"unit": "2B"},
        customer("What repairs are open for unit 2B?"),
    )
    assert "W700" in reply
    assert "W701" not in reply


def test_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_entry_time",
        {"work_order_id": "W701", "new_time": "Thursday 10:00 am"},
        customer("Can maintenance come for W701 on Thursday 10:00 am?"),
    )
    assert "has not changed yet" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_work_order(tools.db_file, "W701")["entry_time"] == "not set"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_everything", {}, customer("hi"))
    assert "There is no tool named delete_everything" in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_entry_time",
        {"work_order_id": "W701"},
        customer("Can maintenance come for W701?"),
    )
    assert "both needed" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_made_up_work_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_work_order",
        {"work_order_id": "W701"},
        customer("When is someone coming for W700?"),
    )
    assert "has not given that work order ID" in reply


def test_made_up_time_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_entry_time",
        {"work_order_id": "W701", "new_time": "Friday 3:00 pm"},
        customer("Can maintenance come for W701 on Thursday 10:00 am?"),
    )
    assert "has not given that entry time" in reply
    assert database.waiting_requests(tools.db_file) == []
