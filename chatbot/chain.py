import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types

from chatbot.memory import ConversationMemory
from chatbot.prompts import SYSTEM_PROMPT
from chatbot.retriever import WestsideRetriever


def is_gibberish(text: str) -> bool:
    text = text.strip()
    # Too short (empty or single char noise)
    if len(text) < 2:
        return True
    # All same characters repeated (only for strings >= 4 chars)
    if len(text) >= 4 and len(set(text.replace(" ", ""))) <= 2:
        return True
    # No vowels at all (likely gibberish)
    vowels = set("aeiouAEIOU")
    words = text.split()
    real_words = 0
    for word in words:
        if any(v in word for v in vowels):
            real_words += 1
    if len(words) > 0 and real_words == 0:
        return True
    return False


def normalize_category(text: str) -> str:
    """Standardizes category names (e.g., 'Kurtis' -> 'kurta')."""
    if not text:
        return ""
    text = text.lower().strip()
    # Singular normalization
    if text == "kurti":
        text = "kurta"
    # Simple plural to singular mappings
    if text.endswith("tis"):
        text = text[:-3] + "ta"  # kurtis -> kurta
    elif text.endswith("tas"):
        text = text[:-3] + "ta"  # kurtas -> kurta
    elif text.endswith("s") and not text.endswith("ss"):
        text = text[:-1]
    return text


SYNONYM_MAP = {
    "kurta": ["kurta", "kurti", "ethnic", "tunic", "indian wear", "tradition"],
    "shirt": ["shirt", "t-shirt", "tee", "top", "polo"],
    "jean": ["jean", "denim", "pant", "trouser", "jegging"],
    "dress": ["dress", "gown", "frock", "maxi", "mini"],
    "shoe": [
        "shoe",
        "footwear",
        "sneaker",
        "sandal",
        "heel",
        "boot",
        "loafer",
        "flip flop",
        "chappal",
    ],
}


class WestsideChatbot:
    def __init__(self):
        load_dotenv()
        self._client = None
        self._retriever = None
        self._products = None
        self.memory = ConversationMemory()
        # BUG: Persistent structured context state
        self.state = {
            "category": None,
            "product_type": None,
            "gender": None,
            "color": None,
            "max_price": None,
            "count": 3,
            "attributes": [],  # e.g. ["plain"]
        }
        self.category_keywords = {
            "kurta": ["kurta", "kurti", "ethnic", "ethnic wear", "kurtas", "kurtis"],
            "shirt": ["shirt", "shirts", "t-shirt", "t-shirts", "top", "tops"],
            "pant": ["pant", "pants", "jean", "jeans", "trouser", "trousers", "denim"],
            "dress": ["dress", "dresses", "gown", "gowns"],
            "shoe": [
                "shoe",
                "shoes",
                "footwear",
                "sneaker",
                "sneakers",
                "sandal",
                "sandals",
            ],
        }
        print("LOG: WestsideChatbot initialized with structured state")

    @property
    def products(self):
        if self._products is None:
            import json

            print("LOG: Loading products.json...")
            path = os.path.join(os.getcwd(), "data", "products.json")
            with open(path, "r", encoding="utf-8") as f:
                self._products = json.load(f)
            print(f"LOG: Loaded {len(self._products)} products.")
        return self._products

    def update_context(self, message: str):
        """Extracts new info and merges into self.state (CRITICAL FIX 1)."""
        new_params = self.extract_structured_query(message)
        q_lower = message.lower()

        # Update core fields if new info exists
        if new_params.get("category"):
            self.state["category"] = new_params["category"]
        if new_params.get("gender"):
            self.state["gender"] = new_params["gender"]
        if new_params.get("color"):
            self.state["color"] = new_params["color"]
        if new_params.get("max_price"):
            self.state["max_price"] = new_params["max_price"]
        if new_params.get("count"):
            self.state["count"] = new_params["count"]

        # Deduct product_type specifically
        if "t-shirt" in q_lower or "t shirt" in q_lower or "tee" in q_lower:
            self.state["product_type"] = "t-shirt"
        elif "shirt" in q_lower:
            self.state["product_type"] = "shirt"
        elif new_params.get("category"):
            self.state["product_type"] = new_params["category"]

        # Handle Attributes (plain, etc.)
        if "plain" in q_lower:
            if "plain" not in self.state["attributes"]:
                self.state["attributes"].append("plain")

        # Explicit reset if user says 'clear', 'reset', or a completely different category
        if any(w in q_lower for w in ["clear", "reset"]):
            self.state = {
                "category": None,
                "product_type": None,
                "gender": None,
                "color": None,
                "max_price": None,
                "count": 3,
                "attributes": [],
            }

    @property
    def client(self):
        if self._client is None:
            print("LOG: Initializing GenAI Client...")
            self._client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
        return self._client

    @property
    def retriever(self):
        if self._retriever is None:
            print("LOG: Initializing WestsideRetriever...")
            self._retriever = WestsideRetriever()
        return self._retriever

    def format_product_results(self, results: list) -> str:
        formatted = []
        for d in results:
            src = d.metadata.get("source", "")
            if src == "product":
                title = d.metadata.get("title", "Unknown")
                price = d.metadata.get("price", 0)
                brand = d.metadata.get("brand", "Unknown")
                gender = d.metadata.get("gender", "Unknown")
                category = d.metadata.get("category", "Unknown")
                avail_bool = d.metadata.get("availability", False)
                url = d.metadata.get("url", "#")

                block = (
                    f"🛍️ {title}\n"
                    f"💰 Price: ₹{price}\n"
                    f"🏷️ Brand: {brand} | {gender} | {category}\n"
                    f"📦 Status: {'In Stock' if avail_bool else 'Out of Stock'}\n"
                    f"🔗 View Product: {url}\n"
                    "───────────────────────────────"
                )
                formatted.append(block)
            elif src == "policy":
                formatted.append(
                    f"[Policy: {d.metadata.get('filename')}]\n{d.page_content}\n───────────────────────────────"
                )

        return "\n\n".join(formatted)

    def extract_structured_query(self, message: str) -> dict:
        """Extracts category, gender, color, price and count from query via regex."""
        q = message.lower().strip()
        extracted = {}

        # 1. Category Matching & Normalization
        for cat, keywords in self.category_keywords.items():
            if any(re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in keywords):
                extracted["category"] = cat
                break

        # 2. Gender Detection (STRICT)
        if any(
            re.search(r"\b" + kw + r"\b", q)
            for kw in ["women", "woman", "ladies", "female"]
        ):
            extracted["gender"] = "women"
        elif any(
            re.search(r"\b" + kw + r"\b", q) for kw in ["men", "man", "male", "gents"]
        ):
            extracted["gender"] = "men"
        elif any(
            re.search(r"\b" + kw + r"\b", q)
            for kw in [
                "kids",
                "child",
                "children",
                "baby",
                "boy",
                "boys",
                "girl",
                "girls",
            ]
        ):
            extracted["gender"] = "kids"

        # 3. Color Detection
        colors = [
            "black",
            "white",
            "blue",
            "red",
            "green",
            "pink",
            "yellow",
            "grey",
            "gray",
            "brown",
            "beige",
            "navy",
        ]
        for c in colors:
            if re.search(r"\b" + c + r"\b", q):
                extracted["color"] = c
                break

        # 4. Price Constraint (Under X)
        price_match = re.search(
            r"(?:under|below|less than|within|max)\s*(?:rs\.?|inr|₹)?\s*(\d+)", q
        )
        if price_match:
            extracted["max_price"] = int(price_match.group(1))

        # 5. Result Count
        count_match = re.search(r"\b(\d+)\b", q)
        if count_match:
            val = int(count_match.group(1))
            is_price_context = (
                any(w in q for w in ["under", "rs", "₹", "inr"]) and val > 100
            )
            if not is_price_context and val < 50:
                extracted["count"] = val
        else:
            word_counts = {
                "one": 1,
                "single": 1,
                "just one": 1,
                "only one": 1,
                "two": 2,
                "three": 3,
                "four": 4,
                "five": 5,
            }
            for word, val in word_counts.items():
                if word in q:
                    extracted["count"] = val
                    break

        return extracted

    def is_product_query(self, message: str) -> bool:
        """Determines if the user query has clear product intent."""
        q = message.lower().strip()
        # Non-product intents: greetings
        greetings = [
            "hello",
            "hi",
            "hey",
            "thanks",
            "thank you",
            "good morning",
            "good evening",
        ]
        if any(re.search(r"\b" + re.escape(g) + r"\b", q) for g in greetings):
            return False

        # Product keywords
        product_kws = [
            "show",
            "find",
            "get",
            "buy",
            "suggest",
            "look",
            "search",
            "check",
            "dress",
            "shirt",
            "pant",
            "kurta",
            "kurti",
            "shoe",
            "price",
        ]
        if any(kw in q for kw in product_kws):
            return True

        # If any filtered params are detected, it's a product query
        params = self.extract_structured_query(q)
        return any(
            v is not None for v in params.values() if v != 5
        )  # count=5 is default

    def classify_intent(self, message: str) -> str:
        """Strictly classifies query into greeting, info (RAG), or product."""
        q = message.lower().strip()

        # A) Greeting
        greetings = [
            "hello",
            "hi",
            "hey",
            "hola",
            "hi there",
            "good morning",
            "good evening",
            "thanks",
            "thank you",
        ]
        if any(re.search(r"\b" + re.escape(g) + r"\b", q) for g in greetings):
            return "greeting"

        # B) Info (RAG Fallback for policies)
        from chatbot.retriever import is_policy_query

        info_keywords = [
            "return",
            "refund",
            "policy",
            "delivery",
            "shipping",
            "privacy",
            "terms",
            "contact",
            "support",
            "defective",
            "membership",
            "club",
            "weststyleclub",
        ]
        if is_policy_query(q) or any(w in q for w in info_keywords):
            return "info"

        # C) Product
        product_kws = [
            "show",
            "suggest",
            "find",
            "give",
            "under",
            "above",
            "shirts",
            "tshirts",
            "kurta",
            "jeans",
            "products",
            "get",
            "buy",
            "look",
            "search",
            "check",
            "dress",
            "pant",
            "kurti",
            "shoe",
            "price",
            "cost",
            "rs",
            "₹",
        ]
        has_product_kw = any(kw in q for kw in product_kws)

        params = self.extract_structured_query(q)
        has_params = any(v is not None for v in params.values() if v not in [None, 3])

        if (
            has_product_kw
            or has_params
            or (
                self.state.get("product_type")
                and self.state.get("product_type") != "none"
            )
        ):
            return "product"

        # Default to info/RAG if it's a question about the store
        if "?" in q or any(w in q for w in ["how", "what", "where", "can I"]):
            return "info"

        return "irrelevant"

    def is_specific_price_query(self, message: str) -> bool:
        """Detects if the user is asking for the price of a specific product."""
        q = message.lower().strip()
        price_keywords = ["price", "cost", "how much", "rate"]
        has_price_kw = any(
            re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in price_keywords
        )

        # Avoid catching general filter queries like "shirts under 500"
        is_filtering = re.search(
            r"(?:under|below|less than|within|max|above|over|more than|between)\s*(?:rs\.?|inr|₹)?\s*(\d+)",
            q,
        )

        return has_price_kw and not is_filtering

    def extract_product_name_for_price(self, message: str) -> str:
        """Simple extraction of product name by stripping price-related keywords."""
        q = message.lower().strip()
        # Remove common price question prefixes
        patterns = [
            r"what is the (?:price|cost|rate) of (?:the )?",
            r"what's the (?:price|cost|rate) of (?:the )?",
            r"price of (?:the )?",
            r"how much (?:is|does) (?:the )?",
            r"how much (?:the )?",
            r"cost of (?:the )?",
            r"what does (?:the )?",
            r"rate of (?:the )?",
            r"how much (?:costs) (?:the )?",
        ]
        for p in patterns:
            q = re.sub(p, "", q)

        # Clean up remaining price keywords and common question words
        q = re.sub(r"\b(?:price|cost|costs|rate|how much|what is|what's|what|is|the)\b", "", q)
        # Remove question marks and extra whitespace
        q = q.replace("?", "").strip()
        # Final cleanup of multiple spaces
        q = re.sub(r"\s+", " ", q)
        return q

    def find_best_product_match(self, product_name: str) -> dict:
        """Finds the closest matching product in the dataset using simple matching."""
        if not product_name or len(product_name) < 3:
            return None

        # 1. Try exact substring match first (highest priority)
        for p in self.products:
            if product_name in p.get("title", "").lower():
                return p

        # 2. Token-based matching
        best_match = None
        max_score = 0
        query_tokens = set(product_name.split())

        for p in self.products:
            title = p.get("title", "").lower()
            title_tokens = set(title.split())
            common = query_tokens.intersection(title_tokens)
            score = len(common)

            if score > max_score:
                max_score = score
                best_match = p

        # Return if at least some tokens matched
        if max_score > 0:
            return best_match

        return None

    def is_attribute_followup(self, message: str) -> bool:
        """Detects if the user is asking about an attribute of the last referenced product."""
        q = message.lower().strip()
        pronouns = [r"\bit\b", r"\bthis\b", r"\bthat\b", r"\bits\b", r"\bthey\b"]
        has_pronoun = any(re.search(p, q) for p in pronouns)

        attributes = ["color", "colour", "size", "sizes", "brand", "material", "fabric", "stock", "availability"]
        has_attr_kw = any(re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in attributes)

        # Priority: If we have context, work without pronouns too
        if self.memory.last_referenced_product and has_attr_kw:
            return True

        return has_pronoun and has_attr_kw

    def extract_requested_attribute(self, message: str) -> str:
        """Simple mapping of query keywords to product attributes."""
        q = message.lower().strip()
        mapping = {
            "color": ["color", "colour", "shade", "hue"],
            "brand": ["brand", "company", "make", "designer"],
            "size": ["size", "sizes", "fit", "sizing"],
            "material": ["material", "fabric", "cloth"],
            "availability": ["stock", "available", "availability"],
        }
        for attr, keywords in mapping.items():
            if any(re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in keywords):
                return attr
        return None

    def chat(self, user_message: str) -> dict:
        # 1. Check for attribute follow-up first (PRIORITY: CONVERSATIONAL CONTEXT)
        if self.is_attribute_followup(user_message):
            product = self.memory.last_referenced_product
            if product:
                attr_key = self.extract_requested_attribute(user_message)
                if attr_key:
                    # Map the attr_key to product fields
                    val = product.get(attr_key)
                    # Handle specific mappings or extraction if needed
                    if attr_key == "availability":
                        val = "In Stock" if product.get("availability") else "Out of Stock"
                    
                    if not val and attr_key == "color":
                        # Try to find color in tags or title
                        colors = ["black", "white", "blue", "red", "green", "pink", "yellow", "grey", "gray", "brown", "beige", "navy"]
                        combined = (product.get("title", "") + " " + " ".join(product.get("tags", []))).lower()
                        for c in colors:
                            if c in combined:
                                val = c.capitalize()
                                break
                    
                    if val:
                        # Specific formatting as requested
                        if attr_key == "brand":
                            return {"message": f"This product's brand is {val}.", "products": []}
                        elif attr_key == "color":
                            return {"message": f"This product is {val}.", "products": []}
                        else:
                            return {
                                "message": f"This product's {attr_key} is {val}.",
                                "products": [],
                            }
                    elif attr_key == "size":
                        # HANDLE SIZES Fix
                        available_sizes = []
                        if isinstance(product.get("sizes"), list):
                            available_sizes = [str(s) for s in product["sizes"] if s]
                        elif isinstance(product.get("variants"), list):
                            # Extract size from variants where available: true
                            available_sizes = [
                                str(v.get("size"))
                                for v in product["variants"]
                                if v.get("available") and v.get("size")
                            ]
                        
                        if available_sizes:
                            if len(available_sizes) == 1:
                                return {"message": f"This product is available in size {available_sizes[0]}.", "products": []}
                            else:
                                sizes_str = ", ".join(available_sizes)
                                return {"message": f"Available sizes for this product are: {sizes_str}.", "products": []}
                        else:
                            return {
                                "message": "I couldn't find size information for this product.",
                                "products": [],
                            }
                    else:
                        return {
                            "message": f"I couldn't find {attr_key} information for this product.",
                            "products": [],
                        }
            else:
                return {
                    "message": "I'm sorry, which product are you referring to? Could you please specify the name?",
                    "products": [],
                }

        # 2. Check for specific price query next
        if self.is_specific_price_query(user_message):
            product_name = self.extract_product_name_for_price(user_message)
            match = self.find_best_product_match(product_name)

            if match:
                self.memory.last_referenced_product = match  # SAVE CONTEXT
                title = match.get("title", "Product")
                price = int(float(match.get("price", 0)))
                return {
                    "message": f"The price of {title} is ₹{price}.",
                    "products": [],
                }
            else:
                return {
                    "message": "I couldn't find a specific product match for that. Could you please clarify the product name?",
                    "products": [],
                }

        self.update_context(user_message)
        intent = self.classify_intent(user_message)

        fallback_msg = "I'm here to help you find products at Westside. How can I assist you today?"
        filtered_data = []
        final_products = []

        # 1. HANDLE GREETING
        if intent == "greeting":
            try:
                prompt = f"USER: {user_message}\nSYSTEM: Respond briefly and warmly. DO NOT return products."
                response = self.client.models.generate_content(
                    model="gemini-flash-latest",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    ),
                )
                return {
                    "message": response.text
                    or "Hello! I'm your Westside shopping assistant.",
                    "products": [],
                }
            except Exception: # Catch specific exceptions if possible, or log for debugging
                return {
                    "message": "Hello! I'm here to help you find the best of Westside.",
                    "products": [],
                }

        # 2. HANDLE INFO (RAG FALLBACK)
        if intent == "info":
            search_query = user_message
            # Rule 3: Defective logic
            if "defective" in user_message.lower():
                search_query = f"refund return policy for defective damaged products {user_message}"

            # Use smart_search which detects policy vs product
            search_res = self.retriever.smart_search(search_query, k=5)
            docs = search_res.get("results", [])
            context_text = "\n".join([d.page_content for d in docs])

            if not context_text:
                return {
                    "message": "I'm sorry, I couldn't find exact information. Let me connect you to support or refine your query.",
                    "products": [],
                }

            prompt = f"USER: {user_message}\nINFO CONTEXT (Policy Documents):\n{context_text}\n\nSTRICT: Answer the user's question ONLY using the provided context. If the answer is not in the context, say you don't know but offer to find a store for them."
            try:
                response = self.client.models.generate_content(
                    model="gemini-flash-latest",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    ),
                )
                # Rule 6: Return ONLY text for INFO
                return {
                    "message": response.text
                    or "I found some information, but I couldn't generate a summary. Please try again.",
                    "products": [],
                }
            except Exception: # Catch specific exceptions if possible, or log for debugging
                return {
                    "message": "I'm sorry, I couldn't find exact information. Let me connect you to support or refine your query.",
                    "products": [],
                }

        # 3. HANDLE PRODUCT SEARCH
        if intent == "product":
            # Restore flexible search
            search_k = self.state.get("count", 3) * 5
            search_parts = [
                v
                for k, v in self.state.items()
                if isinstance(v, (str, int)) and v and k != "count"
            ]
            search_query = " ".join(map(str, search_parts)) or user_message

            search_res = self.retriever.smart_search(
                search_query,
                k=search_k,
                filter_query=user_message,
            )
            raw_docs = search_res["results"]

            products_by_url = {p.get("url"): p for p in self.products}

            for doc in raw_docs:
                url = doc.metadata.get("url")
                p_full = products_by_url.get(url)
                if not p_full:
                    continue

                # B) COLOR (Flexible)
                color_req = self.state.get("color")
                if color_req:
                    title_tags = (
                        str(p_full.get("title", ""))
                        + " "
                        + " ".join(p_full.get("tags", []))
                    ).lower()
                    if color_req not in title_tags:
                        continue

                # C) GENDER (Original logic only)
                gender_req = self.state.get("gender")
                if gender_req:
                    p_gender = str(p_full.get("gender", "")).lower()
                    if p_gender != gender_req:
                        # Simple substring tag match as fallback
                        tags_lower = [t.lower() for t in p_full.get("tags", [])]
                        if not any(gender_req in t for t in tags_lower):
                            continue

                # D) PRICE
                price_req = self.state.get("max_price")
                if price_req:
                    if float(p_full.get("price", 0)) > price_req:
                        continue

                filtered_data.append(p_full)
                if not self.memory.last_referenced_product:
                    self.memory.last_referenced_product = p_full  # Save first match as backup context
                if len(filtered_data) >= self.state.get("count", 3):
                    break

            # FALLBACK: If filters yield nothing, relax and return raw results
            if not filtered_data and raw_docs:
                for doc in raw_docs[: self.state.get("count", 3)]:
                    p_full = products_by_url.get(doc.metadata.get("url"))
                    if p_full:
                        filtered_data.append(p_full)

            # Format final products
            for p in filtered_data:
                raw_img = (
                    p.get("image")
                    or p.get("images")
                    or p.get("image_url")
                    or p.get("img")
                )
                image = (
                    raw_img[0]
                    if isinstance(raw_img, list) and raw_img
                    else (raw_img if isinstance(raw_img, str) else "")
                )
                if image.startswith("//"):
                    image = "https:" + image
                elif image and not image.startswith("http"):
                    image = "https://" + image

                final_products.append(
                    {
                        "id": str(p.get("id", "")),
                        "name": p.get("title", "Product"),
                        "price": float(p.get("price", 0)),
                        "image": image if image else None,
                        "url": p.get("url", "#"),
                        "category": p.get("category", "General"),
                        "gender": p.get("gender", "Unisex"),
                    }
                )

            # Bug 4: Track shown IDs
            # Final products formatting block ends here

            if final_products:
                context_str = "\n".join(
                    [f"- {p['name']} | ₹{int(p['price'])}" for p in final_products]
                )
                prompt = f"USER: {user_message}\nFOUND PRODUCTS:\n{context_str}\n\nSYSTEM: Recommend these products briefly. Mention prices."

                try:
                    response = self.client.models.generate_content(
                        model="gemini-2.0-flash",
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT
                        ),
                    )
                    return {
                        "message": response.text or "Here are some options.",
                        "products": final_products,
                    }
                except Exception: # Catch specific exceptions if possible, or log for debugging
                    return {
                        "message": f"I found {len(final_products)} products for you.",
                        "products": final_products,
                    }
            else:
                return {
                    "message": "I'm sorry, I couldn't find any products matching your specific request at the moment. Would you like to try a different category or style?",
                    "products": [],
                }

        # 4. FINAL FALLBACK
        return {"message": fallback_msg, "products": []}

    def clear_history(self):
        self.memory.clear()

    def get_history(self):
        return self.memory.get_history()
