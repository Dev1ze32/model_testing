# cache_manager.py
import os
from dotenv import load_dotenv
from redisvl.extensions.llmcache import SemanticCache
from redisvl.utils.vectorize import OpenAITextVectorizer  # <-- Change this line

load_dotenv()

class ThesisCache:
    def __init__(self, distance_threshold=0.25, max_items=3):
        # 1. Setup the vectorizer to turn questions into math
        # It will automatically find OPENAI_API_KEY in your environment
        self.vectorizer = OpenAITextVectorizer(
            model="text-embedding-3-small"
        )
        
        # 2. Initialize the Semantic Cache connecting to local Redis
        # Distance Threshold: 0.0 is an exact match. 0.15 allows for slight 
        # phrasing differences but strict intent matching.
        self.cache = SemanticCache(
            name="school_faq_cache",
            vectorizer=self.vectorizer,
            redis_url="redis://localhost:6379",
            distance_threshold=distance_threshold
        )
        
        self.max_items = max_items
        self.current_item_count = 0
        
        # Start with a clean slate for testing
        self.clear()

    def check(self, question):
        """Checks if the intent of the question is already in the cache."""
        print(f"\n[Cache] Searching for intent: '{question}'")
        
        # RedisVL automatically embeds the question and searches for close matches
        results = self.cache.check(prompt=question)
        
        if results:
            print("[Cache] HIT! Found a matching intent. Bypassing LLM.")
            # Depending on the redisvl version, it returns a string or a dict.
            # We handle both just in case.
            return results[0]['response'] if isinstance(results[0], dict) else results[0]
            
        print("[Cache] MISS! Intent not found. Needs LLM.")
        return None

    def store(self, question, answer):
        """Saves the Q&A, enforcing the maximum limit."""
        if self.current_item_count >= self.max_items:
            print(f"\n[Cache] Max limit of {self.max_items} reached. Auto-clearing memory...")
            self.clear()

        print(f"[Cache] Saving Q&A to Redis...")
        self.cache.store(prompt=question, response=answer)
        self.current_item_count += 1

    def clear(self):
        """Instantly wipes the cache memory."""
        print("[Cache] Wiping all memory...")
        self.cache.clear()
        self.current_item_count = 0