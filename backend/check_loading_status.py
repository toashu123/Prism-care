"""
Quick script to check if ChromaDB has loaded the interactions
"""
import chromadb

try:
    # Initialize ChromaDB client
    chroma_client = chromadb.Client()
    
    # Try to get the collection
    try:
        collection = chroma_client.get_collection("medical_rules")
        count = collection.count()
        print(f"✅ ChromaDB Status:")
        print(f"   Loaded interactions: {count:,}")
        print(f"   Target: 50,000")
        print(f"   Progress: {(count/50000)*100:.1f}%")
    except Exception as e:
        print(f"⚠️  Collection not found or empty")
        print(f"   The loading process may still be initializing")
        
except Exception as e:
    print(f"❌ Error: {e}")
