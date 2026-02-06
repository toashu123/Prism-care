"""
Test script to debug why Warfarin + Aspirin interaction is not being detected
"""
import chromadb
import json

# Initialize ChromaDB with persistent storage
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_collection("medical_rules")

print("=" * 60)
print("🔍 Debugging Drug Interaction Matching")
print("=" * 60)

# Test 1: Check if Warfarin exists in the database
print("\n📋 Test 1: Search for 'Warfarin' in database")
results = collection.query(
    query_texts=["Warfarin"],
    n_results=5
)

if results['metadatas'] and len(results['metadatas'][0]) > 0:
    print(f"✅ Found {len(results['metadatas'][0])} results for Warfarin:")
    for i, metadata in enumerate(results['metadatas'][0][:3]):
        print(f"\n   Result {i+1}:")
        print(f"   - Drug 1: {metadata.get('drug1')}")
        print(f"   - Drug 2: {metadata.get('drug2')}")
        print(f"   - Severity: {metadata.get('severity')}")
else:
    print("❌ No results found for Warfarin")

# Test 2: Search for Warfarin + Aspirin combination
print("\n📋 Test 2: Search for 'Warfarin + Aspirin'")
results = collection.query(
    query_texts=["Warfarin + Aspirin"],
    n_results=5
)

if results['metadatas'] and len(results['metadatas'][0]) > 0:
    print(f"✅ Found {len(results['metadatas'][0])} results:")
    for i, metadata in enumerate(results['metadatas'][0][:3]):
        print(f"\n   Result {i+1}:")
        print(f"   - Drug 1: {metadata.get('drug1')}")
        print(f"   - Drug 2: {metadata.get('drug2')}")
        print(f"   - Severity: {metadata.get('severity')}")
        print(f"   - Description: {metadata.get('description')[:100]}...")
else:
    print("❌ No results found")

# Test 3: Check the actual JSON data
print("\n📋 Test 3: Check raw JSON data for Warfarin")
with open('data/interactions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    interactions = data.get('interactions', [])
    
    warfarin_interactions = [
        i for i in interactions 
        if 'warfarin' in i.get('drug1', '').lower() or 'warfarin' in i.get('drug2', '').lower()
    ]
    
    print(f"✅ Found {len(warfarin_interactions)} Warfarin interactions in JSON")
    
    # Check for Aspirin specifically
    aspirin_warfarin = [
        i for i in warfarin_interactions
        if 'aspirin' in i.get('drug1', '').lower() or 'aspirin' in i.get('drug2', '').lower()
    ]
    
    if aspirin_warfarin:
        print(f"✅ Found Warfarin + Aspirin interaction in JSON:")
        interaction = aspirin_warfarin[0]
        print(f"   - Drug 1: {interaction.get('drug1')}")
        print(f"   - Drug 2: {interaction.get('drug2')}")
        print(f"   - Severity: {interaction.get('severity')}")
    else:
        print("❌ No Warfarin + Aspirin interaction found in JSON")
        print(f"   Sample Warfarin interactions:")
        for i in warfarin_interactions[:3]:
            print(f"   - {i.get('drug1')} + {i.get('drug2')}")

print("\n" + "=" * 60)
