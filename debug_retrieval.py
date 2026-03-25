import sys
from chatbot.chain import WestsideChatbot
import json

# Ensure utf-8 output for Windows console
sys.stdout.reconfigure(encoding='utf-8')

bot = WestsideChatbot()

def test_query(q):
    print(f"\n--- Testing Query: {q} ---")
    res = bot.chat(q)
    print(f"Products Found: {len(res['products'])}")
    for i, p in enumerate(res['products']):
        # p.get('gender', 'N/A') -> p['gender'] is guaranteed by normalization in chat()
        print(f"  {i+1}. {p['name']} - ₹{p['price']} ({p.get('gender', 'N/A')}) | Cat: {p.get('category')}")
    print(f"Filters Detected: {json.dumps(res['filters_applied'], indent=2)}")

# Test 1: Kurtis (should match Kurtas and Ethnic)
test_query("3 kurtis for women")

# Test 2: Jeans (plural fallback)
test_query("Show me denim jeans")
