"""
Simple test to check if Warfarin + Aspirin interaction exists in the JSON data
"""
import json

print("=" * 60)
print("🔍 Checking for Warfarin + Aspirin in JSON")
print("=" * 60)

with open('data/interactions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    interactions = data.get('interactions', [])
    
    print(f"\n📊 Total interactions in JSON: {len(interactions)}")
    
    # Search for Warfarin
    warfarin_count = 0
    aspirin_warfarin_found = False
    
    for interaction in interactions:
        drug1 = interaction.get('drug1', '').lower()
        drug2 = interaction.get('drug2', '').lower()
        
        if 'warfarin' in drug1 or 'warfarin' in drug2:
            warfarin_count += 1
            
            if 'aspirin' in drug1 or 'aspirin' in drug2:
                aspirin_warfarin_found = True
                print(f"\n✅ FOUND Warfarin + Aspirin interaction!")
                print(f"   Drug 1: {interaction.get('drug1')}")
                print(f"   Drug 2: {interaction.get('drug2')}")
                print(f"   Severity: {interaction.get('severity')}")
                print(f"   Description: {interaction.get('description')[:150]}...")
                break
    
    print(f"\n📊 Total Warfarin interactions: {warfarin_count}")
    
    if not aspirin_warfarin_found:
        print(f"\n❌ Warfarin + Aspirin interaction NOT found in the 50,000 interactions")
        print(f"   This means it wasn't in the DrugBank data we extracted")
        print(f"\n   Sample Warfarin interactions:")
        count = 0
        for interaction in interactions:
            drug1 = interaction.get('drug1', '').lower()
            drug2 = interaction.get('drug2', '').lower()
            if 'warfarin' in drug1 or 'warfarin' in drug2:
                print(f"   - {interaction.get('drug1')} + {interaction.get('drug2')}")
                count += 1
                if count >= 5:
                    break

print("\n" + "=" * 60)
