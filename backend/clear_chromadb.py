"""
Script to clear ChromaDB and force reload of all 50,000 interactions
"""
import chromadb
import shutil
import os

print("=" * 60)
print("🗑️  Clearing ChromaDB and Reloading Data")
print("=" * 60)

# Delete the chroma_db directory
if os.path.exists("./chroma_db"):
    print("\n🗑️  Deleting old ChromaDB data...")
    shutil.rmtree("./chroma_db")
    print("✅ Old data deleted")
else:
    print("\n⚠️  No existing ChromaDB data found")

print("\n🔄 Now run: python ai_engine.py")
print("   This will reload all 50,000 interactions (takes 2-5 minutes)")
print("=" * 60)
