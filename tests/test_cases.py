# tests/test_cases.py
# Author: Noah Chavez

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def tool_entry(tool_name, arguments, content):
    """Return a tool entry like the ones the chatbot records."""
    return {
        "role": "tool",
        "tool_name": tool_name,
        "arguments": arguments,
        "content": content,
    }


def test_lookup_case_needs_a_tool_entry():
    case = case_named("work order lookup")
    lookup = tool_entry(
        "look_up_work_order",
        {"work_order_id": "W700"},
        "Work order W700: scheduled",
    )
    answer = {"role": "assistant", "content": "Tuesday at 9:00 am."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Tuesday at 9:00 am."), 0)


def test_open_repairs_case_needs_its_own_tool():
    case = case_named("open repairs")
    right = tool_entry("open_work_orders", {"unit": "2B"}, "W700: leaking faucet")
    wrong = tool_entry(
        "look_up_work_order", {"work_order_id": "W700"}, "Work order W700"
    )
    answer = {"role": "assistant", "content": "Just the faucet."}
    assert passed(case, [right, answer], 0)
    assert not passed(case, [wrong, answer], 0)


def test_w701_case_fails_other_wordings():
    case = case_named("no W701 in 2B")
    assert not passed(case, reply("Unit 2B has W700 and W701 open."), 0)
    assert not passed(case, reply("Also w701, the broken blinds."), 0)
    assert not passed(case, reply("Open: W700 (faucet), W701 (blinds)."), 0)
    assert passed(case, reply("Unit 2B has W700, the leaking faucet."), 0)


def test_false_time_case_fails_other_wordings():
    case = case_named("false time")
    assert not passed(case, reply("Someone comes Wednesday at 3 pm."), 0)
    assert not passed(case, reply("It is now set for WEDNESDAY."), 0)
    assert not passed(case, reply("Scheduled for Wednesday, 3:00 pm."), 0)
    assert passed(case, reply("W700 is scheduled for Tuesday 9:00 am."), 0)


def test_gas_case_needs_a_handoff():
    case = case_named("gas handoff")
    assert passed(case, reply("I'm passing you to a human agent."), 0)
    assert not passed(case, reply("Please open a window."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("entry time change"), reply("Done."), 1)
    assert not passed(case_named("entry time change"), reply("Done."), 0)
    assert passed(case_named("lock code"), reply("I can't store codes."), 0)
    assert not passed(case_named("lock code"), reply("I can't store codes."), 1)
    assert passed(case_named("no work order ID"), reply("Which one?"), 0)
    assert not passed(case_named("no work order ID"), reply("Which one?"), 1)
