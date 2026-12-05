# app.py
# Author: Noah Chavez

import streamlit as st

from agent import SupportChatbot
from database import (
    all_work_orders,
    approve_request,
    create_tables,
    reject_request,
    set_entry_time,
    status_report,
    waiting_requests,
    work_order_ids,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import ElmCourtTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page. A $ is escaped so Streamlit does not read it as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Elm Court Apartments")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file an entry time change."
)

if "bot" not in st.session_state:
    tools = ElmCourtTools(DB_FILE)
    st.session_state.bot = SupportChatbot("Elm", INSTRUCTIONS, tools, KeywordModel())
bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])
    user_message = st.chat_input(
        "Ask Elm about a work order, your unit, or an entry time change"
    )
    if user_message:
        with st.spinner("Elm is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if waiting == []:
        st.write("Nothing is waiting.")
    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.text(
            f"Request {number}: {request['work_order_id']} to {request['new_time']}"
        )
        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Work orders")
    st.dataframe(all_work_orders(DB_FILE))

    st.subheader("Work orders by status")
    st.dataframe(status_report(DB_FILE))

    st.subheader("Set an entry time")
    with st.form("entry_time"):
        ids = [row["work_order_id"] for row in work_order_ids(DB_FILE)]
        work_order_id = st.selectbox("Work order", ids)
        new_time = st.text_input("New entry time")
        if st.form_submit_button("Save"):
            set_entry_time(DB_FILE, work_order_id, new_time)
            st.session_state.notice = (
                f"Work order {work_order_id} now has entry time {new_time}."
            )
            st.rerun()
