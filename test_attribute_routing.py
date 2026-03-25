import sys
import os
import re
from unittest.mock import MagicMock

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from chatbot.chain import WestsideChatbot

def test_attribute_routing():
    print("\n--- Testing Attribute Routing Logic ---")
    chatbot = WestsideChatbot()
    # Mock data
    chatbot._products = [
        {"title": "Black Cotton Kurta", "price": 1299, "brand": "DUDY", "category": "Kurta", "tags": ["black", "cotton"]}
    ]
    chatbot._retriever = MagicMock()
    
    # 1. Simulate finding a product via price query (Sets context)
    print("User: what is the price of the Black Cotton Kurta?")
    chatbot.chat("what is the price of the Black Cotton Kurta?")
    print(f"Context Product: {chatbot.memory.last_referenced_product.get('title') if chatbot.memory.last_referenced_product else 'None'}")
    
    # 2. Test "brand" follow-up (No pronoun)
    print("\nUser: brand")
    resp = chatbot.chat("brand")
    print(f"Bot: {resp['message']}")
    
    # 3. Test "it has which color" (With pronoun)
    print("\nUser: it has which color")
    resp = chatbot.chat("it has which color")
    print(f"Bot: {resp['message']}")
    
    # 4. Test missing attribute "size"
    print("\nUser: size")
    resp = chatbot.chat("size")
    print(f"Bot: {resp['message']}")

if __name__ == "__main__":
    test_attribute_routing()
