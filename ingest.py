# ingest.py
import os
from pypdf import PdfReader
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv

load_dotenv()

# Initialize ChromaDB (creates a local folder called 'chroma_db')
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Setup OpenAI Embeddings
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.environ.get("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)

# Create a collection (think of it as a table in a database)
collection = chroma_client.get_or_create_collection(
    name="school_handbook", 
    embedding_function=openai_ef
)

def chunk_text(text, chunk_size=1000, overlap=200):
    """Splits a massive string into smaller, overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap # Move forward, but keep some overlap for context
    return chunks

def process_pdf(file_path):
    print(f"Reading {file_path}...")
    reader = PdfReader(file_path)
    full_text = ""
    
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            full_text += extracted + "\n"
            
    print("Chunking text...")
    chunks = chunk_text(full_text)
    
    print(f"Saving {len(chunks)} chunks to ChromaDB...")
    # Generate unique IDs for each chunk (e.g., chunk_0, chunk_1)
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    
    # Insert into ChromaDB
    collection.add(
        documents=chunks,
        ids=ids
    )
    print("Ingestion complete! Your database is ready.")

if __name__ == "__main__":
    # Ensure you have a file named handbook.pdf in the directory
    process_pdf("handbook.pdf")