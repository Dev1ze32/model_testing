# inspect_db.py
import chromadb

def inspect_chunks(limit=5):
    # Connect to the local database folder
    client = chromadb.PersistentClient(path="./chroma_db")
    
    try:
        collection = client.get_collection(name="school_handbook")
    except chromadb.errors.NotFoundError:
        print("Database not found! Make sure you run ingest.py first.")
        return

    # Get total count
    total_chunks = collection.count()
    print(f"Total chunks in the database: {total_chunks}\n")

    # Peek at the first few chunks
    data = collection.peek(limit=limit)

    for i, document in enumerate(data['documents']):
        print(f"========== CHUNK {i+1} (ID: {data['ids'][i]}) ==========\n")
        print(document)
        print("\n" + "="*55 + "\n")

if __name__ == "__main__":
    inspect_chunks(limit=3) # Change this number to see more or fewer chunks