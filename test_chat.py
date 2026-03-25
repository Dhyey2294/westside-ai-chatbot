import sys
import time
from chatbot.chain import WestsideChatbot

# Force UTF-8 encoding to handle emojis:
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    print("Loading RAG models...")
    try:
        bot = WestsideChatbot()
    except Exception as e:
        print(f"Failed to load chatbot: {e}")
        return

    print("\n🛍️ Welcome to Westside Shopping Assistant!")
    print("Type your question and press Enter.")
    print("Type 'quit' to exit.")
    print("Type 'clear' to clear chat history.")
    print("─────────────────────────────────────────")

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not user_input:
            continue

        if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
            print("Goodbye!")
            break
            
        if user_input.lower() == 'clear':
            bot.clear_history()
            print("✅ Chat history cleared!")
            continue

        print("Thinking...")
        
        while True:
            try:
                response = bot.chat(user_input)
                break
            except Exception as e:
                err_str = str(e).lower()
                if "429" in err_str or "quota" in err_str or "rate limit" in err_str:
                    print("⏳ Rate limit hit, waiting 30 seconds...")
                    time.sleep(30)
                else:
                    print(f"❌ Error: {e}")
                    response = None
                    break
                    
        response = bot.chat(user_input)
        
        print("\n─────────────────────────────────────────")
        print("🤖 Westside Assistant:")
        print(f"{response.get('response', '')}")
        print("─────────────────────────────────────────")

if __name__ == "__main__":
    main()
