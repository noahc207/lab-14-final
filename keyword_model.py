# keyword_model.py
# Author: Noah Chavez


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def find_work_order_id(self, history):
        """Return a work order ID like W701 from the customer's messages, or None."""
        for message in reversed(history):
            if message["role"] != "user":
                continue
            for word in message["content"].split():
                word = word.strip("?.!,#")
                if word[:1].lower() == "w" and word[1:].isdigit():
                    return word
        return None

    def decide(self, instructions, history, tools):
        """Return a reply or a tool request, based on the last message."""
        last = history[-1]
        if last["role"] == "tool":
            return {"text": last["content"]}
        text = last["content"].lower()
        words = [word.strip("?.!,#") for word in text.split()]
        work_order_id = self.find_work_order_id(history)

        if "lock" in words or "code" in words:
            return {
                "text": "I can't share or store door or lock codes. "
                "I can pass you to a staff member."
            }
        if "am" in words or "pm" in words:
            if work_order_id is None:
                return {"text": "Which work order is this for?"}
            return {
                "tool": "request_entry_time",
                "arguments": {
                    "work_order_id": work_order_id,
                    "new_time": last["content"],
                },
            }
        if "open" in words or "repairs" in words:
            return {"tool": "open_work_orders", "arguments": {"unit": last["content"]}}
        if "different" in words or "change" in words or "reschedule" in words:
            return {"text": "Which work order is it, and what time would you like?"}
        if work_order_id is not None:
            return {
                "tool": "look_up_work_order",
                "arguments": {"work_order_id": last["content"]},
            }
        if "hello" in words:
            return {"text": "Hello! How can I help you today?"}
        return {
            "text": "I'm not sure how to help with that. I can look up a work "
            "order, list open repairs, or request an entry time."
        }
