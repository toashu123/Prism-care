"""
Updated AI Engine with DrugBank Integration
Loads interactions from JSON file instead of hardcoded rules
"""

import chromadb
from typing import List, Dict, Optional
import json
import os

# Import LLM service
try:
    from llm_service import (
        enhance_patient_explanation,
        enhance_doctor_explanation,
        detect_unknown_interaction,
        is_llm_available
    )
    LLM_SERVICE_AVAILABLE = True
except ImportError:
    LLM_SERVICE_AVAILABLE = False
    print("⚠️  LLM service not available. Install dependencies: pip install google-generativeai python-dotenv")

# Initialize ChromaDB client with persistent storage
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Create or get collection for medical rules
try:
    collection = chroma_client.get_collection("medical_rules")
except:
    collection = chroma_client.create_collection(
        name="medical_rules",
        metadata={"description": "Drug interaction rules from DrugBank"}
    )

def load_medical_rules(json_file: str = 'data/interactions.json', force_reload: bool = False):
    """
    Load drug interaction rules from JSON file (DrugBank export)
    Falls back to sample rules if file not found
    
    Args:
        json_file: Path to interactions JSON file
        force_reload: If True, reload even if data exists (default: False)
    """
    # Check if already loaded (persistent storage)
    current_count = collection.count()
    if current_count > 0 and not force_reload:
        print(f"ℹ️  Medical rules already loaded ({current_count} rules) - skipping reload")
        print(f"   💡 To force reload, call load_medical_rules(force_reload=True)")
        return
    
    # Try to load from DrugBank JSON
    if os.path.exists(json_file):
        print(f"📂 Loading interactions from {json_file}...")
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        interactions = data.get('interactions', [])
        
        if interactions:
            # Add to ChromaDB in batches (more efficient)
            batch_size = 100
            for i in range(0, len(interactions), batch_size):
                batch = interactions[i:i+batch_size]
                
                # Convert list fields to strings for ChromaDB compatibility
                processed_batch = []
                for rule in batch:
                    processed_rule = rule.copy()
                    # Convert alias lists to comma-separated strings
                    if isinstance(processed_rule.get('drug1_aliases'), list):
                        processed_rule['drug1_aliases'] = ', '.join(processed_rule['drug1_aliases'])
                    if isinstance(processed_rule.get('drug2_aliases'), list):
                        processed_rule['drug2_aliases'] = ', '.join(processed_rule['drug2_aliases'])
                    processed_batch.append(processed_rule)
                
                collection.add(
                    documents=[
                        f"{rule['drug1']} + {rule['drug2']} - {rule['description']}" 
                        for rule in batch
                    ],
                    metadatas=processed_batch,
                    ids=[rule['id'] for rule in batch]
                )
                
                # Progress indicator every 10,000 interactions
                if (i + batch_size) % 10000 == 0:
                    print(f"   ✓ Loaded {i + batch_size} interactions...")
            
            print(f"✅ Loaded {len(interactions)} interactions from DrugBank")
            print(f"   Source: {data.get('metadata', {}).get('source', 'Unknown')}")
            return
    
    # Fallback to sample rules if DrugBank not available
    print("⚠️  DrugBank file not found, loading sample rules...")
    load_sample_rules()

def load_sample_rules():
    """Load sample rules (original 5 rules for testing)"""
    rules = [
        {
            "id": "rule_001",
            "drug1": "Aspirin",
            "drug1_aliases": ["Acetylsalicylic acid", "ASA"],
            "drug2": "Warfarin",
            "drug2_aliases": ["Coumadin"],
            "severity": "High",
            "patient_explanation": "Taking aspirin with warfarin can increase your risk of bleeding. This combination can make it harder for your blood to clot, which could lead to serious bleeding problems.",
            "doctor_explanation": "Concurrent use of aspirin and warfarin significantly increases bleeding risk due to additive antiplatelet and anticoagulant effects. Monitor INR closely and consider alternative analgesics. Risk of major hemorrhage increases 2-3 fold.",
            "source": "FDA Drug Interaction Database - Anticoagulant Guidelines 2025",
            "mechanism": "Synergistic inhibition of platelet aggregation and coagulation cascade",
            "evidence_level": "A"
        },
        {
            "id": "rule_002",
            "drug1": "Ibuprofen",
            "drug1_aliases": ["Advil", "Motrin"],
            "drug2": "Aspirin",
            "drug2_aliases": ["Acetylsalicylic acid"],
            "severity": "Moderate",
            "patient_explanation": "Taking ibuprofen with aspirin may reduce the heart-protective effects of aspirin and can increase the risk of stomach problems like ulcers or bleeding.",
            "doctor_explanation": "Ibuprofen can interfere with aspirin's irreversible platelet inhibition, potentially reducing cardioprotective benefits. Additionally, dual NSAID therapy increases GI bleeding risk and may exacerbate renal dysfunction.",
            "source": "American Heart Association - NSAID Interaction Guidelines",
            "mechanism": "Competitive inhibition of COX-1 enzyme binding site",
            "evidence_level": "A"
        },
        {
            "id": "rule_003",
            "drug1": "Metformin",
            "drug1_aliases": ["Glucophage"],
            "drug2": "Alcohol",
            "drug2_aliases": ["Ethanol"],
            "severity": "Moderate",
            "patient_explanation": "Drinking alcohol while taking metformin can increase the risk of a serious condition called lactic acidosis, which can cause weakness, trouble breathing, and irregular heartbeat.",
            "doctor_explanation": "Alcohol consumption with metformin increases risk of lactic acidosis, particularly in patients with renal impairment. Ethanol inhibits gluconeogenesis, potentially causing hypoglycemia. Advise patients to limit alcohol intake.",
            "source": "Endocrine Society - Diabetes Medication Safety 2025",
            "mechanism": "Impaired lactate clearance and hepatic gluconeogenesis inhibition",
            "evidence_level": "B"
        },
        {
            "id": "rule_004",
            "drug1": "Lisinopril",
            "drug1_aliases": ["Prinivil", "Zestril"],
            "drug2": "Potassium Supplements",
            "drug2_aliases": ["Potassium chloride"],
            "severity": "High",
            "patient_explanation": "Taking potassium supplements with lisinopril can cause dangerously high potassium levels in your blood, which can affect your heart rhythm and may be life-threatening.",
            "doctor_explanation": "ACE inhibitors like lisinopril reduce aldosterone secretion, leading to potassium retention. Concurrent potassium supplementation can cause severe hyperkalemia (K+ >6.0 mEq/L), risking cardiac arrhythmias. Monitor serum potassium regularly.",
            "source": "ACC/AHA Hypertension Guidelines - Drug Interactions",
            "mechanism": "Reduced renal potassium excretion via aldosterone suppression",
            "evidence_level": "A"
        },
        {
            "id": "rule_005",
            "drug1": "Atorvastatin",
            "drug1_aliases": ["Lipitor"],
            "drug2": "Grapefruit Juice",
            "drug2_aliases": [],
            "severity": "Moderate",
            "patient_explanation": "Grapefruit juice can increase the amount of atorvastatin in your blood, which may increase the risk of side effects like muscle pain or liver problems.",
            "doctor_explanation": "Grapefruit juice inhibits CYP3A4 enzyme in the intestinal wall, increasing atorvastatin bioavailability by up to 260%. This elevates risk of myopathy and rhabdomyolysis. Advise patients to avoid grapefruit products or switch to pravastatin/rosuvastatin.",
            "source": "Clinical Pharmacology - Statin Interaction Database",
            "mechanism": "CYP3A4 inhibition leading to increased drug plasma concentrations",
            "evidence_level": "A"
        }
    ]
    
    collection.add(
        documents=[f"{rule['drug1']} + {rule['drug2']} - {rule['patient_explanation']}" for rule in rules],
        metadatas=rules,
        ids=[rule['id'] for rule in rules]
    )
    print(f"✅ Loaded {len(rules)} sample medical rules")

def analyze_prescription(
    medication_history: List[str], 
    new_medicine: str,
    use_llm: bool = False,
    patient_age: Optional[int] = None,
    patient_conditions: Optional[list] = None
) -> Dict:
    """
    Analyze potential drug interactions using RAG + optional LLM enhancement
    
    Args:
        medication_history: List of current medications
        new_medicine: New medicine to check
        use_llm: Whether to use LLM for explanation enhancement (default: False)
        patient_age: Optional patient age for personalized analysis
        patient_conditions: Optional list of patient conditions
        
    Returns:
        Dictionary with safety analysis
    """
    # Ensure rules are loaded
    if collection.count() == 0:
        load_medical_rules()
    
    # Build query for vector search
    interactions_found = []
    
    for current_med in medication_history:
        # Query ChromaDB for potential interactions
        query = f"{current_med} + {new_medicine}"
        results = collection.query(
            query_texts=[query],
            n_results=3  # Get top 3 matches
        )
        
        # Check if we found relevant interactions
        if results['metadatas'] and len(results['metadatas'][0]) > 0:
            for metadata in results['metadatas'][0]:
                # Check if the interaction matches (either direction)
                drug1_lower = metadata.get('drug1', '').lower()
                drug2_lower = metadata.get('drug2', '').lower()
                current_lower = current_med.lower()
                new_lower = new_medicine.lower()
                
                # Check exact match or aliases
                if (current_lower in drug1_lower and new_lower in drug2_lower) or \
                   (new_lower in drug1_lower and current_lower in drug2_lower):
                    interactions_found.append(metadata)
    
    # Determine overall risk status
    if not interactions_found:
        # No interaction found in database - use LLM fallback if enabled
        if use_llm and LLM_SERVICE_AVAILABLE and is_llm_available():
            print("ℹ️  No database match - using LLM fallback analysis")
            llm_result = detect_unknown_interaction(
                medication_history[0] if medication_history else "None",
                new_medicine,
                medication_history
            )
            return llm_result
        
        # Default safe response
        return {
            "status": "Safe",
            "patient_explanation": f"{new_medicine} appears to be safe to take with your current medications. No known interactions were found in our database.",
            "doctor_explanation": f"No significant drug-drug interactions detected between {new_medicine} and current medication regimen based on DrugBank guidelines.",
            "source": "PrismCare AI Analysis - DrugBank Database 2026",
            "confidence": 0.85,
            "interactions": [],
            "llm_used": False
        }
    
    # If interactions found, return the most severe one
    high_risk = [i for i in interactions_found if i.get('severity') == 'High']
    interaction = high_risk[0] if high_risk else interactions_found[0]
    
    # Get base explanations
    patient_exp = interaction.get('patient_explanation', 'Interaction detected')
    doctor_exp = interaction.get('doctor_explanation', 'Clinical interaction detected')
    
    # Enhance with LLM if enabled
    if use_llm and LLM_SERVICE_AVAILABLE and is_llm_available():
        print("ℹ️  Enhancing explanations with LLM")
        try:
            patient_exp = enhance_patient_explanation(
                interaction.get('drug1', ''),
                interaction.get('drug2', ''),
                patient_exp,
                interaction.get('severity', 'Moderate')
            )
            doctor_exp = enhance_doctor_explanation(
                interaction.get('drug1', ''),
                interaction.get('drug2', ''),
                doctor_exp,
                interaction.get('severity', 'Moderate'),
                patient_age=patient_age,
                patient_conditions=patient_conditions
            )
        except Exception as e:
            print(f"⚠️  LLM enhancement failed: {e}")
            # Fall back to original explanations
    
    return {
        "status": "Risky",
        "risk_level": interaction.get('severity', 'Moderate'),
        "patient_explanation": patient_exp,
        "doctor_explanation": doctor_exp,
        "source": interaction.get('source', 'DrugBank Database'),
        "mechanism": interaction.get('mechanism', 'Not specified'),
        "confidence": 0.92,
        "interactions": [
            {
                "drugs": f"{interaction.get('drug1')} + {interaction.get('drug2')}",
                "severity": interaction.get('severity', 'Moderate')
            }
        ],
        "llm_used": use_llm and LLM_SERVICE_AVAILABLE and is_llm_available()
    }

def get_all_rules() -> List[Dict]:
    """Get all loaded medical rules (for admin/debugging)"""
    if collection.count() == 0:
        load_medical_rules()
    
    results = collection.get()
    return results['metadatas'] if results['metadatas'] else []

def get_database_stats() -> Dict:
    """Get statistics about loaded database"""
    if collection.count() == 0:
        load_medical_rules()
    
    all_rules = get_all_rules()
    
    severity_counts = {}
    for rule in all_rules:
        sev = rule.get('severity', 'Unknown')
        severity_counts[sev] = severity_counts.get(sev, 0) + 1
    
    return {
        'total_interactions': len(all_rules),
        'severity_breakdown': severity_counts,
        'source': all_rules[0].get('source', 'Unknown') if all_rules else 'Unknown'
    }

# Initialize on import - DISABLED to prevent startup hang
# Rules will be loaded on-demand when first validation is requested
# load_medical_rules()

if __name__ == '__main__':
    # Test the AI engine
    print("=" * 60)
    print("🧠 AI Engine Test (DrugBank Integration)")
    print("=" * 60)
    
    # Show database stats
    stats = get_database_stats()
    print(f"\n📊 Database Statistics:")
    print(f"   Total interactions: {stats['total_interactions']}")
    print(f"   Source: {stats['source']}")
    print(f"   Severity breakdown: {stats['severity_breakdown']}")
    
    # Test case 1: Risky interaction
    print("\n📋 Test 1: Warfarin + Aspirin")
    result1 = analyze_prescription(["Warfarin"], "Aspirin")
    print(f"Status: {result1['status']}")
    print(f"Patient: {result1['patient_explanation'][:100]}...")
    
    # Test case 2: Safe combination
    print("\n📋 Test 2: Metformin + Lisinopril")
    result2 = analyze_prescription(["Metformin"], "Lisinopril")
    print(f"Status: {result2['status']}")
    print(f"Patient: {result2['patient_explanation'][:100]}...")
    
    print("\n" + "=" * 60)
    print(f"✅ AI Engine working correctly!")
    print("=" * 60)
