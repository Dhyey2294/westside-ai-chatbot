class ConversationMemory:
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self.messages = []
        # BUG 1 & 2: Track context attributes
        self.last_product_type = None
        self.last_count = 5
        self.last_color = None
        self.last_gender = None
        self.shown_product_ids = set()
        self.last_referenced_product = None

    def add_user_message(self, message: str):
        self.messages.append({"role": "User", "content": message})
        if len(self.messages) > self.max_history * 2:
            self.messages = self.messages[-(self.max_history * 2) :]

    def add_assistant_message(self, message: str):
        self.messages.append({"role": "Assistant", "content": message})

    def get_history(self) -> list:
        return self.messages

    def get_formatted_history(self) -> str:
        out = ""
        for m in self.messages:
            out += f"{m['role']}: {m['content']}\n"
        return out

    def get_last_n_messages(self, n: int) -> list:
        return self.messages[-n:] if n > 0 else []

    def clear(self):
        self.messages = []
        self.last_product_type = None
        self.last_count = 5
        self.last_color = None
        self.last_gender = None
        self.shown_product_ids = set()
        self.last_referenced_product = None

    def add_shown_ids(self, product_ids: list):
        for pid in product_ids:
            if pid:
                self.shown_product_ids.add(str(pid))

    def clear_shown_ids(self):
        self.shown_product_ids = set()

    def get_context_summary(self) -> str:
        if not self.messages:
            return "No previous context."
        user_msgs = [m["content"] for m in self.messages if m["role"] == "User"]
        return " | ".join(user_msgs[-3:])


import re


def is_followup_question(message: str) -> bool:
    # Simpler follow-up detection based on short query or keywords
    q = message.lower().strip()
    followup_keywords = [
        "more",
        "similar",
        "like this",
        "what about",
        "also",
        "another",
        "now for",
        "under",
        "above",
        "which has",
    ]
    if any(kw in q for kw in followup_keywords):
        return True
    if len(q.split()) <= 2:
        return True
    return False


def enhance_query_with_context(current_query: str, memory: ConversationMemory) -> str:
    # BUG 1 & 2: Carry forward product type, count, color and gender
    q = current_query.lower().strip()

    # 1. Extract context from current query
    product_types = [
        "shirt",
        "kurta",
        "kurti",
        "dress",
        "jeans",
        "trouser",
        "shorts",
        "top",
        "blouse",
        "tshirt",
        "t-shirt",
        "saree",
        "jacket",
        "shoe",
        "sandal",
        "palazzo",
        "skirt",
        "blazer",
        "lehenga",
    ]
    colors = [
        "black",
        "white",
        "red",
        "blue",
        "green",
        "pink",
        "yellow",
        "grey",
        "gray",
        "brown",
        "beige",
        "navy",
    ]
    genders = ["men", "women", "kids", "boys", "girls", "ladies", "gents"]

    # Extract Product Type
    for pt in product_types:
        if re.search(r"\b" + re.escape(pt), q):
            memory.last_product_type = pt
            if pt == "shirt" and "shirts" in q:
                memory.last_product_type = "shirts"
            if pt == "kurta" and "kurtas" in q:
                memory.last_product_type = "kurtas"
            if pt == "kurti" and "kurtis" in q:
                memory.last_product_type = "kurtis"
            break

    # Extract Count
    count_match = re.search(r"\b(\d+)\b", q)
    if count_match:
        val = int(count_match.group(1))
        if val > 0 and val < 20:
            memory.last_count = val

    # Extract Color
    for c in colors:
        if re.search(r"\b" + c, q):
            memory.last_color = c
            break

    # Extract Gender
    for g in genders:
        if re.search(r"\b" + g, q):
            memory.last_gender = g
            break

    if not is_followup_question(current_query):
        return current_query

    # 2. Build enhanced query
    parts = []
    if memory.last_color and memory.last_color not in q:
        parts.append(memory.last_color)
    if memory.last_product_type and memory.last_product_type not in q:
        parts.append(memory.last_product_type)
    if (
        memory.last_gender
        and memory.last_gender not in q
        and "women" not in q
        and "men" not in q
    ):
        parts.append(f"for {memory.last_gender}")

    if parts:
        prefix = " ".join(parts)
        enhanced = f"{prefix} {current_query}"
        print(
            f"--- MEMORY: Context Enhanced Query: {enhanced} (k={memory.last_count}) ---"
        )
        return enhanced

    return current_query
