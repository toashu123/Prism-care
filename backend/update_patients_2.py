#!/usr/bin/env python3
"""
Script to add comprehensive medical history to patients ABHA006-ABHA010
"""
import json

# Load existing patients
with open('patients.json', 'r') as f:
    patients = json.load(f)

# ABHA006 - Riya Khan (Young adult with recurrent UTIs)
patients["ABHA006"]["chronic_conditions"] = [
    {
        "condition": "Recurrent Urinary Tract Infections",
        "diagnosed_date": "2024-06-21",
        "severity": "Mild",
        "controlled": True,
        "icd_code": "N39.0"
    }
]
patients["ABHA006"]["allergies"] = [
    {
        "allergen": "Ciprofloxacin",
        "reaction": "Tendonitis",
        "severity": "Moderate"
    }
]
patients["ABHA006"]["hospital_history"] = [
    {
        "hospital": "Kokilaben Hospital, Mumbai",
        "visit_date": "2025-12-28",
        "diagnosis": "Acute cystitis (UTI)",
        "treatment": "Antibiotics, increased hydration",
        "medications_prescribed": ["Amoxicillin 500mg TDS x 7 days"],
        "doctor": "Dr. Sneha Joshi (Urologist)",
        "discharge_summary": "UTI resolved, advised cranberry supplements for prevention"
    }
]
patients["ABHA006"]["lab_tests"] = [
    {
        "test_date": "2025-12-28",
        "hospital": "SRL Diagnostics",
        "tests": {
            "Urine Culture": {"value": "E. coli >100,000 CFU/mL", "normal_range": "<10,000 CFU/mL", "status": "Positive"},
            "Complete Blood Count": {"value": "Normal", "normal_range": "Normal", "status": "Normal"},
            "Creatinine": {"value": "0.8 mg/dL", "normal_range": "0.6-1.2 mg/dL", "status": "Normal"}
        }
    }
]
patients["ABHA006"]["family_history"] = ["No significant family history"]
patients["ABHA006"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "Social drinker",
    "exercise": "Dance classes 3 times per week",
    "diet": "Balanced diet",
    "occupation": "Marketing Executive",
    "stress_level": "Moderate"
}
patients["ABHA006"]["vital_signs_history"] = [
    {
        "date": "2025-12-28",
        "blood_pressure": "120/78 mmHg",
        "heart_rate": "74 bpm",
        "weight": "58 kg",
        "bmi": "21.5",
        "temperature": "99.2°F"
    }
]

# ABHA007 - Diya Shah (Young professional with GERD)
patients["ABHA007"]["chronic_conditions"] = [
    {
        "condition": "Gastroesophageal Reflux Disease (GERD)",
        "diagnosed_date": "2024-06-13",
        "severity": "Mild",
        "controlled": True,
        "icd_code": "K21.9"
    }
]
patients["ABHA007"]["allergies"] = []
patients["ABHA007"]["hospital_history"] = [
    {
        "hospital": "Breach Candy Hospital, Mumbai",
        "visit_date": "2025-06-13",
        "diagnosis": "GERD with esophagitis",
        "treatment": "PPI therapy, lifestyle modifications",
        "medications_prescribed": ["Celecoxib 200mg BD"],
        "doctor": "Dr. Vikram Shah (Gastroenterologist)",
        "discharge_summary": "Endoscopy showed mild esophagitis, continue PPI"
    }
]
patients["ABHA007"]["lab_tests"] = [
    {
        "test_date": "2025-06-10",
        "hospital": "Thyrocare",
        "tests": {
            "H. pylori Test": {"value": "Negative", "normal_range": "Negative", "status": "Normal"},
            "Complete Blood Count": {"value": "Normal", "normal_range": "Normal", "status": "Normal"}
        }
    }
]
patients["ABHA007"]["family_history"] = ["GERD (Father)"]
patients["ABHA007"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "Occasional wine",
    "exercise": "Pilates 2 times per week",
    "diet": "Avoiding spicy foods, caffeine",
    "occupation": "Graphic Designer",
    "stress_level": "Moderate"
}
patients["ABHA007"]["vital_signs_history"] = [
    {
        "date": "2025-06-10",
        "blood_pressure": "118/74 mmHg",
        "heart_rate": "70 bpm",
        "weight": "55 kg",
        "bmi": "20.8",
        "temperature": "98.6°F"
    }
]

# ABHA008 - Kiara Patel (Elderly with Type 1 Diabetes and Asthma)
patients["ABHA008"]["chronic_conditions"] = [
    {
        "condition": "Type 1 Diabetes Mellitus",
        "diagnosed_date": "1985-07-08",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "E10.9"
    },
    {
        "condition": "Bronchial Asthma",
        "diagnosed_date": "1990-08-18",
        "severity": "Mild",
        "controlled": True,
        "icd_code": "J45.909"
    }
]
patients["ABHA008"]["allergies"] = [
    {
        "allergen": "Pollen",
        "reaction": "Asthma exacerbation",
        "severity": "Moderate"
    }
]
patients["ABHA008"]["hospital_history"] = [
    {
        "hospital": "Sterling Hospital, Ahmedabad",
        "visit_date": "2025-07-08",
        "diagnosis": "Diabetes follow-up, insulin adjustment",
        "treatment": "Insulin dose optimization, diabetes education",
        "medications_prescribed": ["Insulin Glargine 24 units OD", "Montelukast 10mg OD", "Albuterol inhaler PRN"],
        "doctor": "Dr. Kiran Patel (Endocrinologist)",
        "discharge_summary": "HbA1c 7.1%, well controlled, continue current regimen"
    }
]
patients["ABHA008"]["lab_tests"] = [
    {
        "test_date": "2025-07-05",
        "hospital": "Neuberg Diagnostics",
        "tests": {
            "HbA1c": {"value": "7.1%", "normal_range": "4.0-5.6%", "status": "High"},
            "Fasting Blood Sugar": {"value": "135 mg/dL", "normal_range": "70-100 mg/dL", "status": "High"},
            "Microalbumin/Creatinine Ratio": {"value": "25 mg/g", "normal_range": "<30 mg/g", "status": "Normal"},
            "Pulmonary Function Test": {"value": "FEV1 78% predicted", "normal_range": ">80%", "status": "Borderline"}
        }
    }
]
patients["ABHA008"]["family_history"] = [
    "Type 1 Diabetes (Sister)",
    "Asthma (Mother)"
]
patients["ABHA008"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "None",
    "exercise": "Walking 30 minutes daily",
    "diet": "Diabetic diet, carb counting",
    "occupation": "Retired school principal",
    "stress_level": "Low"
}
patients["ABHA008"]["vital_signs_history"] = [
    {
        "date": "2025-07-05",
        "blood_pressure": "132/84 mmHg",
        "heart_rate": "76 bpm",
        "weight": "65 kg",
        "bmi": "25.2",
        "temperature": "98.4°F"
    }
]

# ABHA009 - Om Shah (Middle-aged with GERD and Hypertension on Warfarin)
patients["ABHA009"]["chronic_conditions"] = [
    {
        "condition": "Essential Hypertension",
        "diagnosed_date": "2020-09-09",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "I10"
    },
    {
        "condition": "Gastroesophageal Reflux Disease",
        "diagnosed_date": "2022-11-13",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "K21.9"
    },
    {
        "condition": "Atrial Fibrillation",
        "diagnosed_date": "2023-06-14",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "I48.91"
    }
]
patients["ABHA009"]["allergies"] = []
patients["ABHA009"]["hospital_history"] = [
    {
        "hospital": "Jaslok Hospital, Mumbai",
        "visit_date": "2025-11-13",
        "diagnosis": "GERD management, medication review",
        "treatment": "PPI therapy, dietary counseling",
        "medications_prescribed": ["Omeprazole 20mg OD", "Pantoprazole 40mg OD", "Warfarin 5mg OD", "Losartan 50mg OD"],
        "doctor": "Dr. Mehta (Gastroenterologist)",
        "discharge_summary": "GERD symptoms controlled, continue medications"
    }
]
patients["ABHA009"]["lab_tests"] = [
    {
        "test_date": "2025-10-20",
        "hospital": "Dr. Lal PathLabs",
        "tests": {
            "INR": {"value": "2.4", "normal_range": "2.0-3.0", "status": "Normal"},
            "Blood Pressure": {"value": "138/86 mmHg", "normal_range": "<140/90", "status": "Borderline"},
            "Creatinine": {"value": "1.2 mg/dL", "normal_range": "0.7-1.3 mg/dL", "status": "Normal"}
        }
    }
]
patients["ABHA009"]["family_history"] = [
    "Hypertension (Father)",
    "Heart disease (Paternal grandfather)"
]
patients["ABHA009"]["lifestyle"] = {
    "smoking": "Former smoker (quit 2015)",
    "alcohol": "None",
    "exercise": "Walking 20 minutes daily",
    "diet": "Low salt, avoiding trigger foods",
    "occupation": "Business owner",
    "stress_level": "High"
}
patients["ABHA009"]["vital_signs_history"] = [
    {
        "date": "2025-10-20",
        "blood_pressure": "138/86 mmHg",
        "heart_rate": "74 bpm",
        "weight": "82 kg",
        "bmi": "27.5",
        "temperature": "98.6°F"
    }
]

# ABHA010 - Fatima Kumar (Young adult with recent infection)
patients["ABHA010"]["chronic_conditions"] = []
patients["ABHA010"]["allergies"] = []
patients["ABHA010"]["hospital_history"] = [
    {
        "hospital": "Manipal Hospital, Bangalore",
        "visit_date": "2025-03-13",
        "diagnosis": "Acute bronchitis",
        "treatment": "Antibiotics, bronchodilators",
        "medications_prescribed": ["Azithromycin 500mg OD x 5 days"],
        "doctor": "Dr. Sunita Rao (Pulmonologist)",
        "discharge_summary": "Bronchitis resolved, no complications"
    }
]
patients["ABHA010"]["lab_tests"] = [
    {
        "test_date": "2025-03-12",
        "hospital": "Healthians",
        "tests": {
            "Complete Blood Count": {"value": "WBC 11,500/μL", "normal_range": "4,000-11,000/μL", "status": "Borderline High"},
            "Chest X-ray": {"value": "Mild bronchial wall thickening", "normal_range": "Clear", "status": "Abnormal"},
            "C-Reactive Protein": {"value": "12 mg/L", "normal_range": "<10 mg/L", "status": "High"}
        }
    }
]
patients["ABHA010"]["family_history"] = ["No significant family history"]
patients["ABHA010"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "None",
    "exercise": "Running 3 times per week",
    "diet": "Vegetarian, balanced",
    "occupation": "Software Developer",
    "stress_level": "Moderate"
}
patients["ABHA010"]["vital_signs_history"] = [
    {
        "date": "2025-03-12",
        "blood_pressure": "118/76 mmHg",
        "heart_rate": "82 bpm",
        "weight": "56 kg",
        "bmi": "20.9",
        "temperature": "99.8°F"
    }
]

# Save updated patients
with open('patients.json', 'w') as f:
    json.dump(patients, f, indent=4)

print("✅ Successfully updated patients ABHA006-ABHA010")
print("All top 10 patients now have comprehensive medical histories!")
