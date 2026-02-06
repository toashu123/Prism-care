import requests
import json

BASE_URL = "http://localhost:5002/api/safety/check"

def test_safety(drug, profile, test_name):
    print(f"\n--- Testing {test_name} ---")
    payload = {
        "prescription_drug": drug,
        "patient_profile": profile
    }
    try:
        response = requests.post(BASE_URL, json=payload)
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data['status']}")
            for alert in data['alerts']:
                print(f"  [ALERT] {alert['type']}: {alert['alert']} ({alert['risk_level']})")
                print(f"          Mechanism: {alert['mechanism']}")
        else:
            print(f"Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to connect: {e}")

# Test Cases
# 1. Drug-Drug: Warfarin + Aspirin (Bleeding Risk)
test_safety("Warfarin", {"current_meds": ["Aspirin"]}, "Layer 1: Drug-Drug (Graph)")

# 2. Drug-Food: Warfarin + Spinach (Vitamin K)
test_safety("Warfarin", {"diet": ["Spinach"]}, "Layer 3: Drug-Food (Lifestyle)")

# 3. Drug-Disease: Propranolol + Asthma (Contraindication)
test_safety("Propranolol", {"conditions": ["Asthma"]}, "Layer 2: Drug-Disease (Contraindication)")

# 4. Drug-Allergy: Amoxicillin + Penicillin Allergy (Cross-Reactivity)
test_safety("Amoxicillin", {"allergies": ["Penicillin Allergy"]}, "Layer 4: Drug-Allergy")

# 5. Direct Graph Interaction: Sildenafil + Nitroglycerin
test_safety("Sildenafil", {"current_meds": ["Nitroglycerin"]}, "Direct Graph Interaction")
