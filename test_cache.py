# test_cache.py
import re
from cache_manager import ThesisCache

# ==========================================
# LAYER 1: The Heuristic Router
# ==========================================
def is_follow_up(query):
    """
    Returns True if the question relies on previous context (bypass cache).
    Returns False if it is a standalone question (safe to cache).
    """
    query_lower = query.lower().strip()
    words = query_lower.replace('?', '').split()

    # Rule 1: Too short. Fragments are almost always follow-ups.
    if len(words) <= 3:
        return True 

    # Rule 2: Exact word boundary matching for context-dependent pronouns.
    pronoun_pattern = r'\b(them|it|that|those|they|this|he|she)\b'
    
    if re.search(pronoun_pattern, query_lower):
        # Exception: "How much" can be standalone if the sentence is long enough
        if "how much" in query_lower and len(words) > 6:
            pass 
        else:
            return True

    # Rule 3: Conversational continuations at the start
    continuations = ('what about', 'how about', 'and', 'also', 'does the same')
    if query_lower.startswith(continuations):
        return True

    return False


# ==========================================
# THE ORCHESTRATOR (Simulating main.py)
# ==========================================
def orchestrate_query(cache, user_input, mock_llm_answer):
    print(f"\n[User]: {user_input}")
    
    # 1. Single question: Is this a follow-up?
    if is_follow_up(user_input):
        print("[Router] 🚦 Follow-up detected! Bypassing cache completely.")
        print(f"[System] Llama 3.2 generating answer using full chat history...")
        # Notice we return the answer but we DO NOT call cache.store()
        return mock_llm_answer 
        
    else:
        print("[Router] ✅ Standalone question. Checking cache...")
        # 2. Check semantic cache
        cached_answer = cache.check(user_input)
        
        if cached_answer:
            return cached_answer
        else:
            print(f"[System] Cache MISS. Llama 3.2 generating answer via RAG...")
            # 3. Save to cache for next time
            cache.store(user_input, mock_llm_answer)
            return mock_llm_answer


# ==========================================
# THE PROVING GROUND
# ==========================================
def run_test():
    # We bump the threshold to 0.40 to handle semantic noise like "dream school"
    cache = ThesisCache(distance_threshold=0.40, max_items=3)
    
    print("\n--- TEST 1: The Initial Question (Standalone) ---")
    ans1 = orchestrate_query(
        cache, 
        "What is the process of enrollment?", 
        "To enroll, submit your form to the Registrar."
    )
    
    print("\n--- TEST 2: The Same Intent, Different Phrasing ---")
    ans2 = orchestrate_query(
        cache, 
        "this is my dream school what is the process of enrollment", 
        "To enroll, submit your form to the Registrar."
    )

    print("\n--- TEST 3: The Dangerous Follow-Up ---")
    # This simulates scenario A from your hypothesis
    ans3 = orchestrate_query(
        cache, 
        "Where do I submit them?", 
        "You submit the forms at the 2nd floor admin office."
    )
     
    print("\n--- TEST 4: Verifying Cache Integrity ---")
    # We manually check the cache to prove the follow-up didn't poison it
    print("\n[Audit] Checking if 'Where do I submit them?' poisoned the database...")
    poison_check = cache.check("Where do I submit them?")
    
    if not poison_check:
        print("[Success] The follow-up was NOT cached. Your database is clean!")
    else:
        print("[Fail] The cache was poisoned.")
    
    # Clean up
    cache.clear()

if __name__ == "__main__":
    run_test()