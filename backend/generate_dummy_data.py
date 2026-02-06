
import json
import random
from datetime import datetime, timedelta

# Output file
DATA_FILE = "patients.json"

# Source data for generation
NAMES_MALE = ["Aarav", "Vihaan", "Aditya", "Sai", "Arjun", "Reyansh", "Muhammad", "Rohan", "Krishna", "Ishaan", "Om", "Vivaan", "Yash", "Kabir", "Dhruv"]
NAMES_FEMALE = ["Saanvi", "Anya", "Aadhya", "Pari", "Diya", "Ananya", "Myra", "Riya", "Fatima", "Zara", "Kiara", "Ira", "Naira", "Aditi", "Meera"]
SURNAMES = ["Sharma", "Verma", "Gupta", "Malik", "Singh", "Patel", "Reddy", "Nair", "Khan", "Ahmed", "Shah", "Joshi", "Kumar", "Das", "Mistri"]

CONDITIONS = [
    {"cond": "Hypertension", "meds": ["Lisinopril", "Amlodipine", "Losartan", "Hydrochlorothiazide"]},
    {"cond": "Diabetes Type 2", "meds": ["Metformin", "Glimepiride", "Sitagliptin", "Insulin Glargine"]},
    {"cond": "Heart Disease", "meds": ["Atorvastatin", "Aspirin", "Clopidogrel", "Warfarin", "Bisoprolol"]},
    {"cond": "Asthma", "meds": ["Albuterol", "Fluticasone", "Montelukast"]},
    {"cond": "Arthritis", "meds": ["Ibuprofen", "Naproxen", "Methotrexate", "Celecoxib"]},
    {"cond": "Infection (Acute)", "meds": ["Amoxicillin", "Azithromycin", "Ciprofloxacin"]},
    {"cond": "Anxiety/Depression", "meds": ["Sertraline", "Escitalopram", "Alprazolam"]},
    {"cond": "GERD", "meds": ["Omeprazole", "Pantoprazole", "Ranitidine"]}
]

def generate_patients(count=50):
    patients = {}
    
    # Add the original 3 distinct cases first to preserve them
    patients["ABHA001"] = {
        "id": "ABHA001", "name": "Rajesh Kumar", "age": 58, "gender": "Male",
        "medication_history": [
            {"medicine": "Warfarin", "dosage": "5mg", "frequency": "Once daily", "start_date": "2025-06-15", "status": "active"},
            {"medicine": "Metformin", "dosage": "500mg", "frequency": "Twice daily", "start_date": "2025-01-10", "status": "active"}
        ]
    }
    patients["ABHA002"] = {
        "id": "ABHA002", "name": "Priya Sharma", "age": 42, "gender": "Female",
        "medication_history": [
            {"medicine": "Lisinopril", "dosage": "10mg", "frequency": "Once daily", "start_date": "2025-03-20", "status": "active"},
            {"medicine": "Atorvastatin", "dosage": "20mg", "frequency": "Once daily", "start_date": "2025-03-20", "status": "active"}
        ]
    }
    patients["ABHA003"] = {
        "id": "ABHA003", "name": "Mohammed Ali", "age": 35, "gender": "Male",
        "medication_history": [
            {"medicine": "Ibuprofen", "dosage": "400mg", "frequency": "As needed", "start_date": "2025-12-01", "status": "completed"}
        ]
    }

    print(f"Generating {count} dummy patients...")
    
    for i in range(4, count + 4):
        pid = f"ABHA{i:03d}"
        gender = random.choice(["Male", "Female"])
        
        if gender == "Male":
            fname = random.choice(NAMES_MALE)
        else:
            fname = random.choice(NAMES_FEMALE)
            
        lname = random.choice(SURNAMES)
        name = f"{fname} {lname}"
        age = random.randint(18, 85)
        
        # Assign 0-3 random conditions
        num_conditions = random.choices([0, 1, 2, 3], weights=[10, 50, 30, 10])[0]
        patient_meds = []
        
        selected_conditions = random.sample(CONDITIONS, min(num_conditions, len(CONDITIONS)))
        
        for cond in selected_conditions:
            # Pick 1-2 meds for this condition
            meds = random.sample(cond["meds"], k=random.randint(1, min(2, len(cond["meds"]))))
            for med in meds:
                patient_meds.append({
                    "medicine": med,
                    "dosage": "Standard dose",
                    "frequency": "As prescribed",
                    "start_date": (datetime.now() - timedelta(days=random.randint(30, 365))).strftime("%Y-%m-%d"),
                    "status": "active"
                })
        
        patients[pid] = {
            "id": pid,
            "name": name,
            "age": age,
            "gender": gender,
            "medication_history": patient_meds
        }
        
    return patients

if __name__ == "__main__":
    data = generate_patients(50)
    
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)
        
    print(f"✅ Successfully generated {len(data)} patients in {DATA_FILE}")
    print("Restart the mock_abdm_server.py to load this new data.")
