# knowledge_base.py
import os
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

class KnowledgeBase:
    def __init__(self, collection_name="school_handbook"):
        # Connect to the local ChromaDB folder
        self.client = chromadb.PersistentClient(path="./chroma_db")
        
        self.openai_ef = embedding_functions.OpenAIEmbeddingFunction(
            api_key=os.environ.get("OPENAI_API_KEY"),
            model_name="text-embedding-3-small"
        )
        
        # Load the existing collection
        self.collection = self.client.get_collection(
            name=collection_name, 
            embedding_function=self.openai_ef
        )

    def search(self, query, top_k=3):
        """Searches the database for the closest matching text chunks."""
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        # If we found relevant documents, join them into a single string
        if results['documents'] and results['documents'][0]:
            return "\n\n---\n\n".join(results['documents'][0])
        
        return "No relevant information found in the handbook."