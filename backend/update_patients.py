#!/usr/bin/env python3
"""
Script to add comprehensive medical history to patients ABHA003-ABHA010
"""
import json

# Load existing patients
with open('patients.json', 'r') as f:
    patients = json.load(f)

# ABHA003 - Mohammed Ali (Healthy young adult, previous minor injury)
patients["ABHA003"]["chronic_conditions"] = []
patients["ABHA003"]["allergies"] = []
patients["ABHA003"]["hospital_history"] = [
    {
        "hospital": "AIIMS, Delhi",
        "visit_date": "2025-12-01",
        "diagnosis": "Acute lower back pain - Muscle strain",
        "treatment": "NSAIDs, physical therapy referral",
        "medications_prescribed": ["Ibuprofen 400mg PRN"],
        "doctor": "Dr. Suresh Kumar (Orthopedic)",
        "discharge_summary": "Muscle strain from gym injury, advised rest and physiotherapy"
    }
]
patients["ABHA003"]["lab_tests"] = [
    {
        "test_date": "2025-11-15",
        "hospital": "Lal Path Labs",
        "tests": {
            "Complete Blood Count": {"value": "Normal", "normal_range": "Normal", "status": "Normal"},
            "Fasting Blood Sugar": {"value": "88 mg/dL", "normal_range": "70-100 mg/dL", "status": "Normal"},
            "Creatinine": {"value": "1.0 mg/dL", "normal_range": "0.7-1.3 mg/dL", "status": "Normal"}
        }
    }
]
patients["ABHA003"]["family_history"] = ["No significant family history"]
patients["ABHA003"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "Social drinker (occasional)",
    "exercise": "Gym 5 times per week, weight training",
    "diet": "High protein, balanced diet",
    "occupation": "Fitness Trainer",
    "stress_level": "Low"
}
patients["ABHA003"]["vital_signs_history"] = [
    {
        "date": "2025-12-01",
        "blood_pressure": "118/75 mmHg",
        "heart_rate": "62 bpm",
        "weight": "75 kg",
        "bmi": "23.1",
        "temperature": "98.6°F"
    }
]

# ABHA004 - Krishna Reddy (Elderly with arthritis, cardiovascular issues)
patients["ABHA004"]["chronic_conditions"] = [
    {
        "condition": "Osteoarthritis",
        "diagnosed_date": "2018-10-18",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "M19.90"
    },
    {
        "condition": "Coronary Artery Disease",
        "diagnosed_date": "2020-11-05",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "I25.10"
    }
]
patients["ABHA004"]["allergies"] = [
    {
        "allergen": "Aspirin",
        "reaction": "Gastric bleeding",
        "severity": "High"
    }
]
patients["ABHA004"]["hospital_history"] = [
    {
        "hospital": "Yashoda Hospital, Hyderabad",
        "visit_date": "2025-10-18",
        "diagnosis": "Osteoarthritis flare-up, knee pain",
        "treatment": "Intra-articular corticosteroid injection",
        "medications_prescribed": ["Naproxen 500mg BD", "Atorvastatin 20mg OD"],
        "doctor": "Dr. Venkat Rao (Rheumatologist)",
        "discharge_summary": "Pain improved post-injection, continue NSAIDs"
    },
    {
        "hospital": "Care Hospital, Hyderabad",
        "visit_date": "2024-11-05",
        "diagnosis": "Stable angina, cardiac evaluation",
        "treatment": "Angiography, medical management",
        "medications_prescribed": ["Bisoprolol 5mg OD", "Atorvastatin 20mg OD", "Clopidogrel 75mg OD"],
        "doctor": "Dr. Ramesh Reddy (Cardiologist)",
        "discharge_summary": "70% LAD stenosis, opted for medical management"
    }
]
patients["ABHA004"]["lab_tests"] = [
    {
        "test_date": "2025-09-10",
        "hospital": "Vijaya Diagnostics",
        "tests": {
            "Total Cholesterol": {"value": "178 mg/dL", "normal_range": "<200 mg/dL", "status": "Normal"},
            "LDL": {"value": "95 mg/dL", "normal_range": "<100 mg/dL", "status": "Normal"},
            "Troponin I": {"value": "Negative", "normal_range": "Negative", "status": "Normal"},
            "Creatinine": {"value": "1.3 mg/dL", "normal_range": "0.7-1.3 mg/dL", "status": "Normal"}
        }
    }
]
patients["ABHA004"]["family_history"] = [
    "Coronary Artery Disease (Father, died at age 65)",
    "Arthritis (Mother)"
]
patients["ABHA004"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "None",
    "exercise": "Light walking 20 minutes daily",
    "diet": "Low fat, low salt",
    "occupation": "Retired teacher",
    "stress_level": "Low"
}
patients["ABHA004"]["vital_signs_history"] = [
    {
        "date": "2025-09-10",
        "blood_pressure": "135/85 mmHg",
        "heart_rate": "72 bpm",
        "weight": "68 kg",
        "bmi": "24.2",
        "temperature": "98.4°F"
    }
]

# ABHA005 - Riya Kumar (Young adult with anxiety and depression)
patients["ABHA005"]["chronic_conditions"] = [
    {
        "condition": "Generalized Anxiety Disorder",
        "diagnosed_date": "2024-02-01",
        "severity": "Moderate",
        "controlled": True,
        "icd_code": "F41.1"
    },
    {
        "condition": "Major Depressive Disorder",
        "diagnosed_date": "2024-02-01",
        "severity": "Mild to Moderate",
        "controlled": True,
        "icd_code": "F32.1"
    }
]
patients["ABHA005"]["allergies"] = []
patients["ABHA005"]["hospital_history"] = [
    {
        "hospital": "Nimhans, Bangalore",
        "visit_date": "2025-02-01",
        "diagnosis": "Anxiety and depression - Follow-up",
        "treatment": "Cognitive behavioral therapy, medication review",
        "medications_prescribed": ["Escitalopram 10mg OD", "Alprazolam 0.5mg PRN"],
        "doctor": "Dr. Anjali Mehta (Psychiatrist)",
        "discharge_summary": "Symptoms improving, continue therapy and medications"
    }
]
patients["ABHA005"]["lab_tests"] = [
    {
        "test_date": "2025-01-20",
        "hospital": "Metropolis Healthcare",
        "tests": {
            "Thyroid Profile": {"value": "Normal", "normal_range": "Normal", "status": "Normal"},
            "Vitamin D": {"value": "18 ng/mL", "normal_range": "30-100 ng/mL", "status": "Low"},
            "Vitamin B12": {"value": "245 pg/mL", "normal_range": "200-900 pg/mL", "status": "Normal"}
        }
    }
]
patients["ABHA005"]["family_history"] = [
    "Depression (Mother)",
    "Anxiety disorder (Sister)"
]
patients["ABHA005"]["lifestyle"] = {
    "smoking": "Never",
    "alcohol": "None",
    "exercise": "Irregular, trying to establish routine",
    "diet": "Irregular eating patterns",
    "occupation": "College student",
    "stress_level": "High (academic pressure)"
}
patients["ABHA005"]["vital_signs_history"] = [
    {
        "date": "2025-01-20",
        "blood_pressure": "115/72 mmHg",
        "heart_rate": "78 bpm",
        "weight": "52 kg",
        "bmi": "19.8",
        "temperature": "98.6°F"
    }
]

# Save updated patients
with open('patients.json', 'w') as f:
    json.dump(patients, f, indent=4)

print("✅ Successfully updated patients ABHA003-ABHA005")
print("Patients updated with comprehensive medical histories")
