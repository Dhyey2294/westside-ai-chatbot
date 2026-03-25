import logging
import os
import re
import warnings
from unittest.mock import patch

os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
os.environ["HUGGINGFACE_HUB_VERBOSITY"] = "error"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
os.environ["SAFETENSORS_FAST_GPU"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

warnings.filterwarnings("ignore")
logging.disable(logging.WARNING)

# Heavy imports moved inside properties for lazy loading
from qdrant_client.models import (  # noqa: E402
    FieldCondition,
    Filter,
    MatchValue,
    Range,
)

# hf_logging removed from top level

POLICY_KEYWORDS = [
    "return",
    "refund",
    "exchange",
    "cancel",
    "cancellation",
    "shipping",
    "delivery",
    "dispatch",
    "privacy",
    "data",
    "terms",
    "conditions",
    "warranty",
    "policy",
    "policies",
    "about us",
    "about westside",
    "outlet",
    "outlets",
    "store",
    "stores",
    "branch",
    "branches",
    "location",
    "locations",
    "how many",
    "founded",
    "established",
    "history",
    "tata",
    "trent",
    "brand",
    "brands",
    "zudio",
    "about",
    "company",
    "headquarters",
    "customer service",
    "contact",
    "helpline",
    "support",
    "email",
    "phone",
    "call",
    "timing",
    "timings",
    "hours",
    "open",
    "close",
    "working hours",
    "customer care",
    "help",
    "reach",
    "get in touch",
    "membership",
    "weststyleclub",
    "points",
    "redeem",
    "neucoins",
    "voucher",
    "loyalty",
    "rewards",
    "club",
    "tier",
    "benefits",
    "west style club",
    "member",
    "city",
    "cities",
    "address",
    "near me",
    "nearest",
    "surat",
    "mumbai",
    "delhi",
    "bangalore",
    "chennai",
    "hyderabad",
    "pune",
    "kolkata",
    "ahmedabad",
    "store locator",
    "find store",
    "visit store",
    "mobile",
    "number",
    "telephone",
    "toll free",
    "tollfree",
    "call us",
    "dial",
    "1800",
    "contact number",
    "mobile number",
    "phone number",
    "landline",
    "defective",
    "damaged",
    "tampered",
    "misuse",
    "fault",
    "broken",
    "manufacturing",
]


def is_policy_query(query: str) -> bool:
    q = query.lower()
    return any(re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in POLICY_KEYWORDS)


COMPANY_KEYWORDS = [
    "outlet",
    "store",
    "branch",
    "location",
    "founded",
    "established",
    "how many",
    "tata",
    "trent",
    "about",
    "history",
    "company",
]


class WestsideRetriever:
    def __init__(self):
        self._embeddings = None
        self._client = None
        self._vector_store = None

    @property
    def embeddings(self):
        if self._embeddings is None:
            import torch
            from tqdm import tqdm
            from langchain_huggingface import HuggingFaceEmbeddings
            from unittest.mock import patch

            device = "cuda" if torch.cuda.is_available() else "cpu"
            with patch("tqdm.auto.tqdm", lambda *a, **k: tqdm(*a, disable=True, **k)):
                self._embeddings = HuggingFaceEmbeddings(
                    model_name="sentence-transformers/all-MiniLM-L6-v2",
                    model_kwargs={"device": device},
                    encode_kwargs={"normalize_embeddings": True, "batch_size": 128},
                    show_progress=False,
                )
        return self._embeddings

    @property
    def client(self):
        if self._client is None:
            from qdrant_client import QdrantClient

            self._client = QdrantClient(host="localhost", port=6333)
        return self._client

    @property
    def vector_store(self):
        if self._vector_store is None:
            from langchain_qdrant import QdrantVectorStore

            self._vector_store = QdrantVectorStore(
                client=self.client,
                collection_name="westside_chatbot",
                embedding=self.embeddings,
            )
        return self._vector_store

    def extract_filters(self, query: str) -> dict:
        filters = {}
        q = query.lower()

        # 1. Count extraction (e.g. "3 black shirts", "5 items", "suggest one")
        count_m = re.search(r"\b(\d+)\b", q)
        if count_m:
            val = int(count_m.group(1))
            # Avoid picking up prices as counts
            is_price = (
                any(w in q for w in ["under", "below", "rs", "₹", "inr"]) and val > 100
            )
            if not is_price and val < 50:
                filters["count"] = val
        else:
            # Word counts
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
                    filters["count"] = val
                    break

        # 2. Price filtering
        under_m = re.search(r"(under|below|less than)\s*(?:rs\.?|inr|₹)?\s*(\d+)", q)
        if under_m:
            filters["price_max"] = int(under_m.group(2))

        above_m = re.search(r"(above|more than|over)\s*(?:rs\.?|inr|₹)?\s*(\d+)", q)
        if above_m:
            filters["price_min"] = int(above_m.group(2))

        between_m = re.search(
            r"between\s*(?:rs\.?|inr|₹)?\s*(\d+)\s*(?:and|to|-)\s*(?:rs\.?|inr|₹)?\s*(\d+)",
            q,
        )
        if between_m:
            filters["price_min"] = int(between_m.group(1))
            filters["price_max"] = int(between_m.group(2))

        def matches_any(words):
            return any(re.search(r"\b" + re.escape(w), q) for w in words)

        # 3. Color detection
        colors = [
            "black",
            "white",
            "red",
            "blue",
            "green",
            "yellow",
            "pink",
            "grey",
            "gray",
            "brown",
            "beige",
            "navy",
            "maroon",
            "olive",
            "peach",
            "purple",
        ]
        for color in colors:
            if re.search(r"\b" + color, q):
                filters["color"] = color.capitalize()
                break

        # 4. Gender filtering
        if matches_any(
            ["women", "women's", "ladies", "female", "girls", "kurti", "saree"]
        ):
            filters["gender"] = "Women"
        elif matches_any(
            ["men", "men's", "male", "gents", "boys", "suit"]
        ):  # Removed 'shirt'
            filters["gender"] = "Men"
        elif matches_any(["kids", "children", "baby", "toddler"]):
            filters["gender"] = "Kids"

        # 5. Category/Subcategory filtering (STRICT detected category)
        categories = {
            "Footwear": [
                "shoe",
                "footwear",
                "sandal",
                "sneaker",
                "heel",
                "boot",
                "loafer",
                "flat",
                "chappal",
                "slipper",
                "flip flop",
            ],
            "Accessories": ["jewellery", "accessory", "bag", "belt", "purse", "wallet"],
            "Home": ["home", "decor", "cushion", "bedsheet", "towel", "mug", "candle"],
            "Beauty": [
                "beauty",
                "makeup",
                "skincare",
                "fragrance",
                "cosmetic",
                "lipstick",
                "perfume",
                "parfum",
            ],
            "Apparel": [
                "clothing",
                "apparel",
                "wear",
                "outfit",
                "dress",
                "shirt",
                "jean",
                "top",
                "trouser",
                "t-shirt",
                "tee",
                "kurta",
                "kurti",
                "saree",
                "short",
                "jogger",
            ],
        }

        for cat, keywords in categories.items():
            if matches_any(keywords):
                filters["category"] = cat
                break

        if any(w in q for w in ["in stock", "available"]):
            filters["availability"] = True

        return filters

    def build_qdrant_filter(self, filters: dict) -> Filter:
        musts = []
        if filters.get("source") == "product":
            musts.append(FieldCondition(key="metadata.price", range=Range(gt=0)))

        if "price_max" in filters or "price_min" in filters:
            r = Range()
            if "price_max" in filters:
                r.lte = filters["price_max"]
            if "price_min" in filters:
                r.gte = filters["price_min"]
            musts.append(FieldCondition(key="metadata.price", range=r))

        if "gender" in filters:
            musts.append(
                FieldCondition(
                    key="metadata.gender", match=MatchValue(value=filters["gender"])
                )
            )
        if "category" in filters:
            musts.append(
                FieldCondition(
                    key="metadata.category", match=MatchValue(value=filters["category"])
                )
            )
        if "availability" in filters:
            musts.append(
                FieldCondition(
                    key="metadata.availability",
                    match=MatchValue(value=filters["availability"]),
                )
            )
        if "source" in filters:
            musts.append(
                FieldCondition(
                    key="metadata.source", match=MatchValue(value=filters["source"])
                )
            )

        return Filter(must=musts) if musts else None

    def search(self, query: str, k: int = 5, source_filter: str = None) -> list:
        filters = self.extract_filters(query)
        if source_filter:
            filters["source"] = source_filter

        search_k = filters.get("count", k)
        score_threshold = 0.3

        qf = self.build_qdrant_filter(filters)
        results = self.vector_store.similarity_search_with_score(
            query, k=search_k, filter=qf, score_threshold=score_threshold
        )

        # Sort by score for consistency
        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def search_products(self, query: str, k: int = 5) -> list:
        return self.search(query, k=k, source_filter="product")

    def search_policies(self, query: str, k: int = 3) -> list:
        return self.search(query, k=k, source_filter="policy")

    def smart_search(
        self,
        query: str,
        chat_history: str = "",
        filter_query: str = None,
        k: int = None,
    ) -> dict:
        price_words = [
            "expensive",
            "cheapest",
            "highest",
            "lowest",
            "most",
            "least",
            "under",
            "below",
            "above",
            "between",
            "budget",
            "affordable",
            "premium",
        ]
        q = query.lower()

        filters = self.extract_filters(filter_query if filter_query else query)
        extracted_k = filters.get("count")

        if extracted_k and extracted_k > 0:
            search_k = extracted_k
        elif k:
            search_k = k
        else:
            search_k = 15 if any(w in q for w in price_words) else 5

        is_policy = is_policy_query(query)

        search_query = query
        if is_policy:
            # Enhance company-related queries
            if any(
                re.search(r"\b" + re.escape(kw) + r"\b", q) for kw in COMPANY_KEYWORDS
            ):
                search_query = f"Westside company information {query}"

            res = self.search_policies(search_query, k=3)
            search_type = "policy"
        else:
            res = self.search_products(search_query, k=search_k)
            search_type = "product"

        docs = [item[0] for item in res]
        # Use filter_query (raw message) if provided, else current query
        filters = self.extract_filters(filter_query if filter_query else query)
        filters["source"] = search_type

        return {
            "results": docs,
            "filters_applied": filters,
            "search_type": search_type,
            "query_used": query,
        }
