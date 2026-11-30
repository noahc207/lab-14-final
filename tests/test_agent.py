import database
from agent import SupportChatbot
from fake_model import FakeModel
from keyword_model import KeywordModel
from tools import ElmCourtTools


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Elm", "Be friendly.", ElmCourtTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_work_order", {"work_order_id": "W700"}),
            {"text": "Someone is coming Tuesday at 9:00 am."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("When is someone coming for W700?")
    assert bot.history[1]["content"] == (
        "Work order W700 (leaking faucet) is scheduled. Entry time: Tuesday 9:00 am."
    )


def test_made_up_time_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_entry_time",
                {"work_order_id": "W701", "new_time": "Friday 3:00 pm"},
            ),
            {"text": "What time would you like?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Can maintenance come for W701 on Thursday 10:00 am?")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_three_messages_file_one_change_and_nothing_is_confirmed(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    bot.respond("I need a different time for my repair")
    bot.respond("It's W701")
    bot.respond("Thursday 10:00 am")
    assert len(database.waiting_requests(bot.tools.db_file)) == 1
    assert (
        database.find_work_order(bot.tools.db_file, "W701")["entry_time"] == "not set"
    )


def test_lock_code_request_files_no_change(tmp_path):
    bot = make_bot(tmp_path, KeywordModel())
    bot.respond("What is the lock code for 4A?")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_gas_smell_is_handed_to_a_person(tmp_path):
    bot = make_bot(tmp_path, FakeModel([{"text": "This should never be used."}]))
    reply = bot.respond("I smell gas in my kitchen")
    assert "human agent" in reply
    assert [m["role"] for m in bot.history] == ["user", "assistant"]


def test_every_handoff_word_hands_off(tmp_path):
    for word in ["gas", "fire", "flood", "smoke"]:
        bot = make_bot(tmp_path, KeywordModel())
        reply = bot.respond(f"There is {word} in my apartment")
        assert "human agent" in reply
