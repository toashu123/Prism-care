"""
DrugBank XML Parser
Extracts drug interactions from DrugBank database and converts to PrismCare format

Usage:
1. Download DrugBank full database XML from https://go.drugbank.com/releases/latest
2. Place the file as 'drugbank_all_full_database.xml' in this directory
3. Run: python parse_drugbank.py
4. Output: interactions.json (ready for ai_engine.py)
"""

import xml.etree.ElementTree as ET
import json
from typing import List, Dict
import re
import os

# DrugBank XML namespace
NS = {'db': 'http://www.drugbank.ca'}

def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    return text

def extract_drug_info(drug_element) -> Dict:
    """Extract basic drug information"""
    drug_id = drug_element.find('db:drugbank-id[@primary="true"]', NS)
    name = drug_element.find('db:name', NS)
    
    # Get all names (generic + brands)
    aliases = []
    synonyms = drug_element.find('db:synonyms', NS)
    if synonyms is not None:
        for syn in synonyms.findall('db:synonym', NS):
            if syn.text:
                aliases.append(syn.text)
    
    # Get drug groups (approved, experimental, etc.)
    groups = []
    groups_elem = drug_element.find('db:groups', NS)
    if groups_elem is not None:
        for group in groups_elem.findall('db:group', NS):
            if group.text:
                groups.append(group.text)
    
    return {
        'drugbank_id': drug_id.text if drug_id is not None else None,
        'name': name.text if name is not None else None,
        'aliases': aliases[:5],  # Limit to 5 most common
        'groups': groups
    }

def generate_explanations(drug1_name: str, drug2_name: str, description: str) -> Dict:
    """Generate patient and doctor explanations from DrugBank description"""
    
    # Simple heuristic-based explanation generation
    # In production, you'd use an LLM here
    
    severity = "Moderate"
    if any(word in description.lower() for word in ['severe', 'serious', 'fatal', 'death', 'contraindicated']):
        severity = "High"
    elif any(word in description.lower() for word in ['minor', 'unlikely', 'rare']):
        severity = "Low"
    
    # Patient explanation (simplified)
    patient_exp = f"Taking {drug1_name} with {drug2_name} may cause interactions. {description[:200]}..."
    
    # Doctor explanation (keep technical)
    doctor_exp = description
    
    return {
        'severity': severity,
        'patient_explanation': clean_text(patient_exp),
        'doctor_explanation': clean_text(doctor_exp)
    }

def parse_drugbank_xml(xml_file: str, max_interactions: int = 50000) -> List[Dict]:
    """
    Parse DrugBank XML using streaming to handle large files efficiently
    
    Args:
        xml_file: Path to DrugBank XML file
        max_interactions: Maximum number of interactions to extract (None = all)
    
    Returns:
        List of interaction dictionaries
    """
    print(f"🔄 Parsing DrugBank XML with streaming (target: {max_interactions or 'ALL'} interactions)...")
    print("   This may take 10-30 minutes for large databases...")
    
    interactions = []
    interaction_count = 0
    drug_count = 0
    
    # Use iterparse for memory-efficient streaming
    context = ET.iterparse(xml_file, events=('start', 'end'))
    context = iter(context)
    
    # Get root element
    event, root = next(context)
    
    current_drug = None
    current_drug_info = None
    
    for event, elem in context:
        # Only process end events for complete elements
        if event == 'end':
            # Check if this is a drug element
            if elem.tag == '{http://www.drugbank.ca}drug':
                drug_count += 1
                
                # Extract drug info
                drug_info = extract_drug_info(elem)
                
                # Only process approved drugs
                if 'approved' in [g.lower() for g in drug_info['groups']]:
                    drug1_name = drug_info['name']
                    
                    if drug1_name:
                        # Find drug interactions
                        drug_interactions = elem.find('db:drug-interactions', NS)
                        
                        if drug_interactions is not None:
                            for interaction in drug_interactions.findall('db:drug-interaction', NS):
                                # Extract interaction details
                                drug2_id = interaction.find('db:drugbank-id', NS)
                                drug2_name = interaction.find('db:name', NS)
                                description = interaction.find('db:description', NS)
                                
                                if drug2_name is None or description is None:
                                    continue
                                
                                # Generate explanations
                                explanations = generate_explanations(
                                    drug1_name, 
                                    drug2_name.text, 
                                    description.text
                                )
                                
                                # Only include High and Moderate severity for quality
                                if explanations['severity'] in ['High', 'Moderate']:
                                    # Create interaction record
                                    interaction_record = {
                                        'id': f'INT_{interaction_count:05d}',
                                        'drug1': drug1_name,
                                        'drug1_aliases': drug_info['aliases'],
                                        'drug2': drug2_name.text,
                                        'drug2_aliases': [],
                                        'severity': explanations['severity'],
                                        'description': clean_text(description.text),
                                        'patient_explanation': explanations['patient_explanation'],
                                        'doctor_explanation': explanations['doctor_explanation'],
                                        'source': 'DrugBank Database',
                                        'evidence_level': 'A',
                                        'drugbank_id_1': drug_info['drugbank_id'],
                                        'drugbank_id_2': drug2_id.text if drug2_id is not None else None
                                    }
                                    
                                    interactions.append(interaction_record)
                                    interaction_count += 1
                                    
                                    # Progress indicator
                                    if interaction_count % 500 == 0:
                                        print(f"   ✓ Processed {interaction_count} interactions from {drug_count} drugs...")
                                    
                                    # Limit check
                                    if max_interactions and interaction_count >= max_interactions:
                                        print(f"✅ Reached target of {max_interactions} interactions")
                                        elem.clear()
                                        root.clear()
                                        return interactions
                
                # Clear element to free memory (critical for streaming)
                elem.clear()
    
    # Clear root
    root.clear()
    
    print(f"✅ Parsing complete! Extracted {interaction_count} interactions from {drug_count} drugs")
    return interactions

def save_interactions(interactions: List[Dict], output_file: str = 'interactions.json'):
    """Save interactions to JSON file"""
    
    output = {
        'metadata': {
            'source': 'DrugBank',
            'version': '5.1.x',
            'total_interactions': len(interactions),
            'date_extracted': '2026-01-30'
        },
        'interactions': interactions
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Saved {len(interactions)} interactions to {output_file}")
    print(f"📊 File size: {len(json.dumps(output)) / 1024 / 1024:.2f} MB")

def main():
    """Main execution"""
    print("=" * 60)
    print("🏥 DrugBank Parser for PrismCare (Streaming Mode)")
    print("=" * 60)
    
    # Configuration
    XML_FILE = 'drugbank_all_full_database.xml'
    OUTPUT_FILE = 'data/interactions.json'
    MAX_INTERACTIONS = 50000  # Extract 50,000 high-quality interactions (High/Moderate severity only)
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    try:
        # Parse DrugBank with streaming
        interactions = parse_drugbank_xml(XML_FILE, MAX_INTERACTIONS)
        
        # Save to JSON
        save_interactions(interactions, OUTPUT_FILE)
        
        # Statistics
        print("\n" + "=" * 60)
        print("📈 Statistics:")
        print(f"   Total interactions: {len(interactions)}")
        
        severity_counts = {}
        for i in interactions:
            sev = i['severity']
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
        
        for severity, count in severity_counts.items():
            print(f"   {severity}: {count}")
        
        print("=" * 60)
        print("✅ DrugBank parsing complete!")
        print(f"💡 Next step: Update ai_engine.py to load from {OUTPUT_FILE}")
        
    except FileNotFoundError:
        print(f"\n❌ Error: {XML_FILE} not found!")
        print("\n📋 Instructions:")
        print("1. Download DrugBank XML from https://go.drugbank.com/releases/latest")
        print("2. Place it in this directory as 'drugbank_all_full_database.xml'")
        print("3. Run this script again")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
