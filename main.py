# main.py
from dotenv import load_dotenv
load_dotenv()

from prompt import SYSTEM_PROMPT
from memory import ConversationMemory
from llm_client import LLMClient
from knowledge_base import KnowledgeBase

def main():
    print("RAG Chatbot Initialized. Type 'quit' or 'exit' to stop.")
    print("-" * 50)

    # Initialize modules
    memory = ConversationMemory(system_prompt=SYSTEM_PROMPT, max_pairs=4)
    llm = LLMClient(model="gpt-4o-mini")
    kb = KnowledgeBase() # Initialize ChromaDB connection

    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ['quit', 'exit']:
            print("Ending conversation. Goodbye!")
            break

        # 1. Retrieve relevant info from the school handbook
        retrieved_context = kb.search(user_input)

        # 2. Package the retrieved context with the user's actual question
        # We don't show this raw chunk to the user, we just feed it to the AI
        augmented_prompt = (
            f"Here is some relevant context from the school handbook:\n"
            f"{retrieved_context}\n\n"
            f"User Question: {user_input}"
        )

        # 3. Add the augmented prompt to memory (as the user message)
        # Note: We store the 'user_input' for display, but send 'augmented_prompt' to the AI
        memory.add_message("user", augmented_prompt)

        # 4. Generate AI Response
        current_context = memory.get_context()
        assistant_reply = llm.generate_response(current_context)
        print(f"\nAI: {assistant_reply}")

        # 5. Save AI's response to memory
        if not assistant_reply.startswith("Error:"):
            memory.add_message("assistant", assistant_reply)

if __name__ == "__main__":
    main()