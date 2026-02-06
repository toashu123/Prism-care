"""
Mock ABDM (Ayushman Bharat Digital Mission) Server
Simulates government health records server with FHIR-compliant endpoints
Port: 8080
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

import json
import os

# Data file path
DATA_FILE = "patients.json"

# Default dummy data (used if file doesn't exist)
DEFAULT_PATIENTS = {
    "ABHA001": {
        "id": "ABHA001",
        "name": "Rajesh Kumar",
        "age": 58,
        "gender": "Male",
        "medication_history": [
            {
                "medicine": "Warfarin",
                "dosage": "5mg",
                "frequency": "Once daily",
                "start_date": "2025-06-15",
                "status": "active"
            },
            {
                "medicine": "Metformin",
                "dosage": "500mg",
                "frequency": "Twice daily",
                "start_date": "2025-01-10",
                "status": "active"
            }
        ]
    },
    "ABHA002": {
        "id": "ABHA002",
        "name": "Priya Sharma",
        "age": 42,
        "gender": "Female",
        "medication_history": [
            {
                "medicine": "Lisinopril",
                "dosage": "10mg",
                "frequency": "Once daily",
                "start_date": "2025-03-20",
                "status": "active"
            },
            {
                "medicine": "Atorvastatin",
                "dosage": "20mg",
                "frequency": "Once daily at night",
                "start_date": "2025-03-20",
                "status": "active"
            }
        ]
    },
    "ABHA003": {
        "id": "ABHA003",
        "name": "Mohammed Ali",
        "age": 35,
        "gender": "Male",
        "medication_history": [
            {
                "medicine": "Ibuprofen",
                "dosage": "400mg",
                "frequency": "As needed",
                "start_date": "2025-12-01",
                "status": "completed"
            }
        ]
    }
}

def load_patients():
    """Load patients from JSON file or create with default data"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print("⚠️ Error reading patients file, recreating...")
    
    # Create file if it doesn't exist
    save_patients(DEFAULT_PATIENTS)
    return DEFAULT_PATIENTS

def save_patients(data):
    """Save patients to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# Initialize database
PATIENTS_DB = load_patients()

@app.route('/fhir/Patient', methods=['GET'])
def get_patient():
    """
    FHIR-compliant endpoint to retrieve patient demographics and comprehensive medical history
    Query param: identifier (ABHA ID)
    """
    identifier = request.args.get('identifier')
    
    if not identifier:
        return jsonify({
            "error": "Missing identifier parameter"
        }), 400
    
    patient = PATIENTS_DB.get(identifier)
    
    if not patient:
        return jsonify({
            "error": "Patient not found",
            "identifier": identifier
        }), 404
    
    # Return full patient data including comprehensive medical history
    response_data = {
        "resourceType": "Patient",
        "id": patient["id"],
        "identifier": [{
            "system": "https://healthid.ndhm.gov.in",
            "value": patient["id"]
        }],
        "name": [{"text": patient["name"]}],
        "gender": patient["gender"].lower(),
        "birthDate": str(datetime.now().year - patient["age"]) + "-01-01",
        "age": patient["age"],
        
        # Add comprehensive medical history
        "chronic_conditions": patient.get("chronic_conditions", []),
        "allergies": patient.get("allergies", []),
        "hospital_history": patient.get("hospital_history", []),
        "lab_tests": patient.get("lab_tests", []),
        "family_history": patient.get("family_history", []),
        "lifestyle": patient.get("lifestyle", {}),
        "vital_signs_history": patient.get("vital_signs_history", []),
        "medication_history": patient.get("medication_history", [])
    }
    
    return jsonify(response_data), 200

@app.route('/fhir/MedicationRequest', methods=['GET'])
def get_medication_history():
    """
    FHIR-compliant endpoint to retrieve patient's medication history
    Query param: patient (ABHA ID)
    """
    patient_id = request.args.get('patient')
    
    if not patient_id:
        return jsonify({
            "error": "Missing patient parameter"
        }), 400
    
    patient = PATIENTS_DB.get(patient_id)
    
    if not patient:
        return jsonify({
            "error": "Patient not found",
            "patient": patient_id
        }), 404
    
    # FHIR-compliant medication request bundle
    medication_requests = []
    for med in patient["medication_history"]:
        medication_requests.append({
            "resourceType": "MedicationRequest",
            "status": med["status"],
            "intent": "order",
            "medicationCodeableConcept": {
                "text": med["medicine"]
            },
            "subject": {
                "reference": f"Patient/{patient_id}"
            },
            "dosageInstruction": [{
                "text": f"{med['dosage']} {med['frequency']}",
                "timing": {
                    "repeat": {
                        "frequency": med["frequency"]
                    }
                },
                "doseAndRate": [{
                    "doseQuantity": {
                        "value": med["dosage"]
                    }
                }]
            }],
            "authoredOn": med["start_date"]
        })
    
    return jsonify({
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(medication_requests),
        "entry": [{"resource": req} for req in medication_requests]
    }), 200

@app.route('/fhir/Patient', methods=['POST'])
def create_patient():
    """
    Create a new patient record
    Payload: { "name": "Name", "age": 30, "gender": "Female" }
    """
    data = request.json
    if not data or 'name' not in data:
        return jsonify({"error": "Missing patient name"}), 400
    
    # Generate simple ID (e.g., ABHA004)
    new_id = f"ABHA{len(PATIENTS_DB) + 1:03d}"
    
    # Create record
    PATIENTS_DB[new_id] = {
        "id": new_id,
        "name": data.get('name'),
        "age": int(data.get('age', 30)),
        "gender": data.get('gender', 'Unknown'),
        "medication_history": []
    }
    
    save_patients(PATIENTS_DB)
    
    return jsonify({
        "message": "Patient created successfully",
        "identifier": new_id,
        "status": "success"
    }), 201

@app.route('/fhir/MedicationRequest', methods=['POST'])
def add_medication():
    """
    Add a medication to patient's history
    Payload: { "patient": "ABHA001", "medicine": "DrugName", "dosage": "...", "frequency": "..." }
    """
    data = request.json
    patient_id = data.get('patient')
    
    if not patient_id or patient_id not in PATIENTS_DB:
        return jsonify({"error": "Invalid or missing patient identifier"}), 404
    
    medicine_name = data.get('medicine')
    if not medicine_name:
        return jsonify({"error": "Missing medicine name"}), 400
        
    new_med = {
        "medicine": medicine_name,
        "dosage": data.get('dosage', 'As prescribed'),
        "frequency": data.get('frequency', 'Daily'),
        "start_date": datetime.now().strftime("%Y-%m-%d"),
        "status": "active"
    }
    
    PATIENTS_DB[patient_id]['medication_history'].append(new_med)
    save_patients(PATIENTS_DB)
    
    return jsonify({
        "message": "Medication added successfully",
        "status": "success"
    }), 201

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Mock ABDM Server",
        "timestamp": datetime.now().isoformat()
    }), 200

if __name__ == '__main__':
    print("=" * 60)
    print("🏥 Mock ABDM Server Starting...")
    print("=" * 60)
    print(f"📍 Running on: http://localhost:8080")
    print(f"📊 Mock Patients: {len(PATIENTS_DB)}")
    print("\n📋 Available Endpoints:")
    print("  GET /fhir/Patient?identifier=<ABHA_ID>")
    print("  POST /fhir/Patient (Create new patient)")
    print("  GET /fhir/MedicationRequest?patient=<ABHA_ID>")
    print("  POST /fhir/MedicationRequest (Add new medication)")
    print("  GET /health")
    print("\n💡 Sample ABHA IDs: ABHA001, ABHA002, ABHA003")
    print("=" * 60)
    app.run(host='0.0.0.0', port=8080, debug=True)
