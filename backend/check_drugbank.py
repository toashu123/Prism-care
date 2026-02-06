"""
Quick script to check DrugBank database status
Shows how many interactions are loaded and allows searching
"""
import json
import os

# Check if interactions.json exists
interactions_file = 'data/interactions.json'

if not os.path.exists(interactions_file):
    print("❌ DrugBank interactions.json file NOT found!")
    print(f"   Expected location: {os.path.abspath(interactions_file)}")
    print("\n💡 To set up DrugBank data:")
    print("   1. See DRUGBANK_SETUP.md for instructions")
    print("   2. Or the app will use sample rules (5 interactions)")
    exit(1)

print("=" * 60)
print("📊 DrugBank Database Status")
print("=" * 60)

# Load and analyze the file
with open(interactions_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

interactions = data.get('interactions', [])
metadata = data.get('metadata', {})

print(f"\n✅ File found: {interactions_file}")
print(f"📦 Total interactions: {len(interactions):,}")
print(f"📅 Source: {metadata.get('source', 'Unknown')}")
print(f"🗓️  Generated: {metadata.get('generated_date', 'Unknown')}")

# Show severity breakdown
severity_counts = {}
for interaction in interactions:
    sev = interaction.get('severity', 'Unknown')
    severity_counts[sev] = severity_counts.get(sev, 0) + 1

print(f"\n📈 Severity Breakdown:")
for severity, count in sorted(severity_counts.items()):
    print(f"   {severity}: {count:,}")

# Sample interactions
print(f"\n🔍 Sample Interactions (first 3):")
for i, interaction in enumerate(interactions[:3], 1):
    print(f"\n   {i}. {interaction.get('drug1')} + {interaction.get('drug2')}")
    print(f"      Severity: {interaction.get('severity')}")
    print(f"      Description: {interaction.get('description', 'N/A')[:80]}...")

# Search function
print("\n" + "=" * 60)
drug_name = input("🔎 Enter a drug name to search (or press Enter to skip): ").strip()

if drug_name:
    found = []
    for interaction in interactions:
        drug1 = interaction.get('drug1', '').lower()
        drug2 = interaction.get('drug2', '').lower()
        if drug_name.lower() in drug1 or drug_name.lower() in drug2:
            found.append(interaction)
    
    print(f"\n✅ Found {len(found)} interactions involving '{drug_name}':")
    for i, interaction in enumerate(found[:5], 1):
        print(f"\n   {i}. {interaction.get('drug1')} + {interaction.get('drug2')}")
        print(f"      Severity: {interaction.get('severity')}")
        print(f"      {interaction.get('description', 'N/A')[:100]}...")
    
    if len(found) > 5:
        print(f"\n   ... and {len(found) - 5} more")

print("\n" + "=" * 60)
