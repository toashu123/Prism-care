"""
PrismCare Main API Server
Orchestrates backend services and provides REST API for frontend
Port: 5000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from datetime import datetime
import json
import os
from dotenv import load_dotenv
from ai_engine import analyze_prescription
from llm_service import is_llm_available, generate_prescription_explanation
from report_analyzer import analyze_report_image, generate_dual_explanations
from database import ReportModel, PrescriptionModel, get_db_stats
from consent_model import ConsentModel

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Configuration
ABDM_SERVER_URL = "http://localhost:8080"
OVERRIDES_FILE = "overrides.json"
STATS_FILE = "stats.json"
USE_LLM = os.getenv('USE_LLM', 'false').lower() == 'true'

# Initialize stats file
if not os.path.exists(STATS_FILE):
    with open(STATS_FILE, 'w') as f:
        json.dump({
            "total_validations": 0,
            "risky_detections": 0,
            "safe_validations": 0,
            "total_overrides": 0
        }, f)

# Initialize overrides file
if not os.path.exists(OVERRIDES_FILE):
    with open(OVERRIDES_FILE, 'w') as f:
        json.dump([], f)

def update_stats(is_risky: bool, is_override: bool = False):
    """Update statistics"""
    with open(STATS_FILE, 'r') as f:
        stats = json.load(f)
    
    stats['total_validations'] += 1
    if is_risky:
        stats['risky_detections'] += 1
    else:
        stats['safe_validations'] += 1
    
    if is_override:
        stats['total_overrides'] += 1
    
    with open(STATS_FILE, 'w') as f:
        json.dump(stats, f, indent=2)

@app.route('/api/login', methods=['POST'])
def login():
    """
    Patient/Doctor login endpoint
    Fetches patient details from mock ABDM server
    """
    data = request.get_json()
    abha_id = data.get('abha_id')
    
    if not abha_id:
        return jsonify({
            "error": "ABHA ID is required"
        }), 400
    
    try:
        # Query mock ABDM server for patient details
        patient_response = requests.get(
            f"{ABDM_SERVER_URL}/fhir/Patient",
            params={"identifier": abha_id},
            timeout=5
        )
        
        if patient_response.status_code == 404:
            return jsonify({
                "error": "Patient not found",
                "abha_id": abha_id
            }), 404
        
        patient_response.raise_for_status()
        patient_data = patient_response.json()
        
        # Get medication history
        med_response = requests.get(
            f"{ABDM_SERVER_URL}/fhir/MedicationRequest",
            params={"patient": abha_id},
            timeout=5
        )
        med_response.raise_for_status()
        med_data = med_response.json()
        
        # Extract medication list
        medications = []
        if med_data.get('entry'):
            for entry in med_data['entry']:
                resource = entry['resource']
                medications.append({
                    "name": resource['medicationCodeableConcept']['text'],
                    "dosage": resource['dosageInstruction'][0]['text'],
                    "status": resource['status'],
                    "start_date": resource['authoredOn']
                })
        
        return jsonify({
            "success": True,
            "patient": {
                "abha_id": patient_data['id'],
                "name": patient_data['name'][0]['text'],
                "age": patient_data.get('age'),
                "gender": patient_data['gender'],
                "medications": medications
            }
        }), 200
        
    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "Cannot connect to ABDM server. Please ensure mock_abdm_server.py is running on port 8080."
        }), 503
    except Exception as e:
        return jsonify({
            "error": f"Failed to fetch patient data: {str(e)}"
        }), 500

# Load doctor database
DOCTORS_FILE = os.path.join(os.path.dirname(__file__), 'doctors.json')
try:
    with open(DOCTORS_FILE, 'r') as f:
        DOCTORS_DB = json.load(f)
except FileNotFoundError:
    DOCTORS_DB = {}

@app.route('/api/doctor/login', methods=['POST'])
def doctor_login():
    """Doctor login endpoint"""
    data = request.json
    doctor_id = data.get('doctor_id')
    password = data.get('password')
    
    if not doctor_id or not password:
        return jsonify({"error": "Doctor ID and password required"}), 400
    
    doctor = DOCTORS_DB.get(doctor_id)
    
    if doctor and doctor['password'] == password:
        return jsonify({
            "success": True,
            "doctor": {
                "id": doctor["id"],
                "name": doctor["name"],
                "email": doctor["email"],
                "specialization": doctor["specialization"],
                "license": doctor["license"],
                "hospital": doctor["hospital"]
            }
        }), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401

# Initialize Safety Engine
from safety_engine import SafetyEngine
safety_engine = SafetyEngine()

@app.route('/api/safety/check', methods=['POST'])
def check_safety():
    """
    Advanced 4-Layer Safety Check
    Layers: Drug-Drug, Drug-Disease, Drug-Food, Drug-Allergy
    """
    data = request.json
    prescription_drug = data.get('prescription_drug')
    patient_profile = data.get('patient_profile', {})
    
    if not prescription_drug:
        return jsonify({"error": "Prescription drug required"}), 400

    # Run the 4-Layer Safety Engine
    alerts = safety_engine.check_safety(prescription_drug, patient_profile)
    
    return jsonify({
        "status": "Risky" if alerts else "Safe",
        "alerts": alerts,
        "checked_layers": ["Graph (Drug-Drug)", "Disease", "Food", "Allergy"]
    }), 200

@app.route('/api/safety/graph', methods=['GET'])
def get_interaction_graph():
    """
    Get interaction graph data for visualization
    Query params: drug (required), patient_id (optional)
    """
    drug = request.args.get('drug')
    patient_id = request.args.get('patient_id')
    
    if not drug:
        return jsonify({"error": "Drug parameter required"}), 400
    
    # Get patient profile if patient_id provided
    patient_profile = None
    if patient_id:
        try:
            # Fetch patient data from ABDM
            abdm_response = requests.get(f"{ABDM_SERVER}/fhir/Patient?identifier={patient_id}")
            if abdm_response.status_code == 200:
                patient_data = abdm_response.json()
                # Extract current medications
                meds_response = requests.get(f"{ABDM_SERVER}/fhir/MedicationRequest?patient={patient_id}")
                if meds_response.status_code == 200:
                    meds_data = meds_response.json()
                    current_meds = [med['medication']['name'] for med in meds_data.get('medications', [])]
                    patient_profile = {"current_meds": current_meds}
        except Exception as e:
            print(f"Error fetching patient data: {e}")
    
    # Get graph data from safety engine
    graph_data = safety_engine.get_interaction_graph(drug, patient_profile)
    
    return jsonify(graph_data), 200

@app.route('/api/prescriptions', methods=['POST'])
def save_prescription():
    """
    Save a prescription to MongoDB
    """
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['patient_id', 'medication', 'dosage']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Get doctor info from session/request
        doctor_id = data.get('doctor_id', 'DR001')  # Default for now
        doctor_name = data.get('doctor_name', 'Dr. Amit Smith')
        hospital = data.get('hospital', 'Apollo Hospital, Delhi')
        
        # Create prescription document
        prescription = {
            "prescription_id": f"RX-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "patient_id": data['patient_id'],
            "doctor_id": doctor_id,
            "doctor_name": doctor_name,
            "hospital": hospital,
            
            # Prescription details
            "medication": data['medication'],
            "dosage": data.get('dosage', ''),
            "duration": data.get('duration', ''),
            "instructions": data.get('instructions', ''),
            
            # Safety analysis results
            "safety_alerts": data.get('safety_alerts', []),
            "ai_analysis": data.get('ai_analysis', {}),
            "risk_level": data.get('risk_level', 'Unknown'),
            
            # Metadata
            "prescribed_date": datetime.now().isoformat(),
            "status": "active",
            "diagnosis": data.get('diagnosis', '')
        }
        
        # Save to MongoDB
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/')
        db = client['prismcare']
        prescriptions_collection = db['prescriptions']
        
        result = prescriptions_collection.insert_one(prescription)
        
        return jsonify({
            "success": True,
            "prescription_id": prescription['prescription_id'],
            "message": "Prescription saved successfully"
        }), 201
        
    except Exception as e:
        print(f"Error saving prescription: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/prescriptions/<patient_id>', methods=['GET'])
def get_prescriptions(patient_id):
    """
    Retrieve all prescriptions for a patient
    """
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/')
        db = client['prismcare']
        prescriptions_collection = db['prescriptions']
        
        # Find all prescriptions for this patient
        prescriptions = list(prescriptions_collection.find(
            {"patient_id": patient_id},
            {"_id": 0}  # Exclude MongoDB _id from response
        ).sort("prescribed_date", -1))  # Most recent first
        
        return jsonify({
            "patient_id": patient_id,
            "count": len(prescriptions),
            "prescriptions": prescriptions
        }), 200
        
    except Exception as e:
        print(f"Error retrieving prescriptions: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/validate', methods=['POST'])
def validate_prescription():
    """
    Validate prescription for drug interactions
    Uses AI engine for analysis with optional LLM enhancement
    """
    data = request.get_json()
    
    medication_history = data.get('history', [])
    new_medicine = data.get('new_medicine')
    use_llm_override = data.get('use_llm', USE_LLM)  # Allow per-request override
    patient_age = data.get('patient_age')
    patient_conditions = data.get('patient_conditions', [])
    
    if not new_medicine:
        return jsonify({
            "error": "new_medicine is required"
        }), 400
    
    try:
        # Call AI engine with LLM support
        result = analyze_prescription(
            medication_history, 
            new_medicine,
            use_llm=use_llm_override,
            patient_age=patient_age,
            patient_conditions=patient_conditions
        )
        
        # Update statistics
        is_risky = result['status'] == 'Risky'
        update_stats(is_risky)
        
        # Add timestamp
        result['timestamp'] = datetime.now().isoformat()
        result['medicine_checked'] = new_medicine
        result['current_medications'] = medication_history
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500

@app.route('/api/admin/override', methods=['POST'])
def log_override():
    """
    Log doctor override of risk alert
    """
    data = request.get_json()
    
    required_fields = ['doctor_id', 'patient_id', 'drug', 'reason']
    if not all(field in data for field in required_fields):
        return jsonify({
            "error": f"Missing required fields: {required_fields}"
        }), 400
    
    try:
        # Load existing overrides
        with open(OVERRIDES_FILE, 'r') as f:
            overrides = json.load(f)
        
        # Add new override
        override_entry = {
            "id": len(overrides) + 1,
            "timestamp": datetime.now().isoformat(),
            "doctor_id": data['doctor_id'],
            "doctor_name": data.get('doctor_name', 'Unknown'),
            "patient_id": data['patient_id'],
            "drug": data['drug'],
            "risk_level": data.get('risk_level', 'Unknown'),
            "reason": data['reason'],
            "status": "Pending Review"
        }
        
        overrides.append(override_entry)
        
        # Save to file
        with open(OVERRIDES_FILE, 'w') as f:
            json.dump(overrides, f, indent=2)
        
        # Update stats
        update_stats(is_risky=True, is_override=True)
        
        return jsonify({
            "success": True,
            "message": "Override logged successfully",
            "override_id": override_entry['id']
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Failed to log override: {str(e)}"
        }), 500

@app.route('/api/admin/stats', methods=['GET'])
def get_stats():
    """
    Get system statistics for admin dashboard
    """
    try:
        # Load stats
        with open(STATS_FILE, 'r') as f:
            stats = json.load(f)
        
        # Load overrides
        with open(OVERRIDES_FILE, 'r') as f:
            overrides = json.load(f)
        
        # Calculate additional metrics
        total = stats['total_validations']
        risk_percentage = (stats['risky_detections'] / total * 100) if total > 0 else 0
        override_rate = (stats['total_overrides'] / stats['risky_detections'] * 100) if stats['risky_detections'] > 0 else 0
        
        return jsonify({
            "total_validations": stats['total_validations'],
            "risky_detections": stats['risky_detections'],
            "safe_validations": stats['safe_validations'],
            "total_overrides": stats['total_overrides'],
            "risk_percentage": round(risk_percentage, 2),
            "override_rate": round(override_rate, 2),
            "recent_overrides": overrides[-10:] if len(overrides) > 10 else overrides,
            "system_uptime": "99.9%",
            "last_updated": datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Failed to fetch stats: {str(e)}"
        }), 500

@app.route('/api/admin/overrides', methods=['GET'])
def get_all_overrides():
    """
    Get all override logs (with pagination)
    """
    try:
        with open(OVERRIDES_FILE, 'r') as f:
            overrides = json.load(f)
        
        # Get pagination params
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # Calculate pagination
        start = (page - 1) * per_page
        end = start + per_page
        
        return jsonify({
            "overrides": overrides[start:end],
            "total": len(overrides),
            "page": page,
            "per_page": per_page,
            "total_pages": (len(overrides) + per_page - 1) // per_page
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": f"Failed to fetch overrides: {str(e)}"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "PrismCare API",
        "timestamp": datetime.now().isoformat(),
        "abdm_server": ABDM_SERVER_URL
    }), 200

@app.route('/api/upload-report', methods=['POST'])
def upload_report():
    """
    Handle medical report image upload and analysis
    Saves to MongoDB with dual explanations (patient + doctor)
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
        
    file = request.files['file']
    abha_id = request.form.get('abha_id')  # Get patient ID from form data
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if not abha_id:
        return jsonify({"error": "ABHA ID required"}), 400
        
    if file:
        # Save temporarily
        upload_folder = 'uploads'
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
            
        # Create unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{abha_id}_{timestamp}_{file.filename}"
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # Analyze with Gemini Vision
        try:
            # Extract data from image
            extracted_data = analyze_report_image(filepath)
            
            if "error" in extracted_data:
                return jsonify({"error": extracted_data["error"]}), 400
            
            # Generate dual explanations
            patient_explanation, doctor_explanation = generate_dual_explanations(extracted_data)
            
            # Save to MongoDB
            report_id = ReportModel.create_report(
                abha_id=abha_id,
                image_path=filepath,
                extracted_data=extracted_data,
                patient_explanation=patient_explanation,
                doctor_explanation=doctor_explanation
            )
            
            # Return patient-friendly response
            return jsonify({
                "status": "success",
                "report_id": report_id,
                "data": extracted_data,
                "explanation": patient_explanation,  # Layman's terms for patient
                "saved_to_database": report_id is not None
            }), 200
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500

@app.route('/api/save-medications', methods=['POST'])
def save_medications():
    """
    Save a list of medications to the patient's ABDM profile
    Payload: { "abha_id": "ABHA001", "medications": [{ "medicine": "...", "dosage": "..." }] }
    """
    data = request.json
    abha_id = data.get('abha_id')
    medications = data.get('medications', [])
    
    if not abha_id or not medications:
        return jsonify({"error": "Missing ABHA ID or medications list"}), 400
        
    saved_count = 0
    errors = []
    
    for med in medications:
        try:
            # Prepare payload for ABDM server
            payload = {
                "patient": abha_id,
                "medicine": med.get('medicine'),
                "dosage": med.get('dosage', 'Standard'),
                "frequency": med.get('frequency', 'Daily')
            }
            
            # Send to Mock ABDM Server
            response = requests.post(
                f"{ABDM_SERVER_URL}/fhir/MedicationRequest",
                json=payload
            )
            
            if response.status_code == 201:
                saved_count += 1
            else:
                errors.append(f"Failed to save {med.get('medicine')}")
                
        except Exception as e:
            errors.append(f"Error saving {med.get('medicine')}: {str(e)}")
            
    return jsonify({
        "status": "success",
        "saved": saved_count,
        "total": len(medications),
        "errors": errors
    }), 200

@app.route('/api/llm/status', methods=['GET'])
def llm_status():
    """
    Check LLM service status
    """
    try:
        from llm_service import is_llm_available, GEMINI_API_KEY, LLM_MODEL
        
        return jsonify({
            "llm_enabled": USE_LLM,
            "llm_available": is_llm_available(),
            "api_key_set": bool(GEMINI_API_KEY),
            "model": LLM_MODEL if is_llm_available() else None,
            "status": "ready" if (USE_LLM and is_llm_available()) else "disabled"
        }), 200
    except ImportError:
        return jsonify({
            "llm_enabled": USE_LLM,
            "llm_available": False,
            "error": "LLM service not installed",
            "status": "unavailable"
        }), 200

@app.route('/api/doctor/reports/<abha_id>', methods=['GET'])
def get_doctor_reports(abha_id):
    """
    Get all medical reports for a patient (doctor view with medical terminology)
    """
    try:
        reports = ReportModel.get_doctor_reports(abha_id, limit=20)
        return jsonify({
            "status": "success",
            "patient_id": abha_id,
            "reports": reports,
            "total": len(reports)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patient/reports/<abha_id>', methods=['GET'])
def get_patient_reports(abha_id):
    """
    Get all medical reports for a patient (patient view with layman's terms)
    """
    try:
        reports = ReportModel.get_patient_reports(abha_id, limit=20)
        return jsonify({
            "status": "success",
            "reports": reports,
            "total": len(reports)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/database/stats', methods=['GET'])
def database_stats():
    """
    Get database statistics
    """
    return jsonify(get_db_stats()), 200

@app.route('/api/doctor/prescribe', methods=['POST'])
def prescribe_medicine():
    """
    Doctor prescribes medicine to patient after AI validation
    Generates patient-friendly explanation using LLM
    """
    data = request.get_json()
    
    required_fields = ['abha_id', 'medicine', 'dosage', 'frequency', 'duration', 'doctor_reasoning', 'validation_result']
    if not all(field in data for field in required_fields):
        return jsonify({
            "error": f"Missing required fields: {required_fields}"
        }), 400
    
    try:
        # Generate patient-friendly explanation from doctor's reasoning
        patient_explanation = generate_prescription_explanation(
            medicine=data['medicine'],
            dosage=data['dosage'],
            frequency=data['frequency'],
            duration=data['duration'],
            doctor_reasoning=data['doctor_reasoning'],
            validation_result=data['validation_result']
        )
        
        # Save prescription to database
        prescription_id = PrescriptionModel.create_prescription(
            abha_id=data['abha_id'],
            doctor_id=data.get('doctor_id', 'DR001'),
            doctor_name=data.get('doctor_name', 'Dr. Smith'),
            medicine=data['medicine'],
            dosage=data['dosage'],
            frequency=data['frequency'],
            duration=data['duration'],
            doctor_reasoning=data['doctor_reasoning'],
            patient_explanation=patient_explanation,
            validation_result=data['validation_result'],
            status='pending'
        )
        
        if prescription_id:
            return jsonify({
                "success": True,
                "message": "Prescription sent to patient successfully",
                "prescription_id": prescription_id,
                "patient_explanation": patient_explanation
            }), 201
        else:
            return jsonify({
                "error": "Failed to save prescription"
            }), 500
            
    except Exception as e:
        return jsonify({
            "error": f"Failed to create prescription: {str(e)}"
        }), 500

@app.route('/api/patient/prescriptions/<abha_id>', methods=['GET'])
def get_patient_prescriptions(abha_id):
    """
    Get all prescriptions for a patient
    Returns prescriptions with patient-friendly explanations
    """
    try:
        prescriptions = PrescriptionModel.get_patient_prescriptions(abha_id, limit=20)
        return jsonify({
            "status": "success",
            "patient_id": abha_id,
            "prescriptions": prescriptions,
            "total": len(prescriptions)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patient/prescriptions/<prescription_id>/acknowledge', methods=['PATCH'])
def acknowledge_prescription(prescription_id):
    """
    Update prescription status when patient acknowledges/starts it
    """
    data = request.get_json()
    new_status = data.get('status', 'acknowledged')
    
    # Validate status
    valid_statuses = ['pending', 'acknowledged', 'started', 'completed']
    if new_status not in valid_statuses:
        return jsonify({
            "error": f"Invalid status. Must be one of: {valid_statuses}"
        }), 400
    
    try:
        success = PrescriptionModel.update_prescription_status(prescription_id, new_status)
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Prescription status updated to '{new_status}'",
                "prescription_id": prescription_id,
                "status": new_status
            }), 200
        else:
            return jsonify({
                "error": "Prescription not found or not updated"
            }), 404
            
    except Exception as e:
        return jsonify({
            "error": f"Failed to update prescription: {str(e)}"
        }), 500

# ============================================================
# CONSENT MANAGEMENT ENDPOINTS
# ============================================================

@app.route('/api/consent/grant', methods=['POST'])
def grant_consent():
    """Patient grants consent for doctor to access full medical history"""
    data = request.get_json()
    
    required_fields = ['patient_id', 'doctor_id', 'doctor_name']
    if not all(field in data for field in required_fields):
        return jsonify({"error": f"Missing required fields: {required_fields}"}), 400
    
    try:
        success = ConsentModel.grant_consent(
            patient_id=data['patient_id'],
            doctor_id=data['doctor_id'],
            doctor_name=data['doctor_name']
        )
        
        if success:
            return jsonify({
                "success": True,
                "message": f"Consent granted to {data['doctor_name']}"
            }), 200
        else:
            return jsonify({"error": "Failed to grant consent"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/consent/revoke', methods=['POST'])
def revoke_consent():
    """Patient revokes consent for doctor to access full medical history"""
    data = request.get_json()
    
    required_fields = ['patient_id', 'doctor_id']
    if not all(field in data for field in required_fields):
        return jsonify({"error": f"Missing required fields: {required_fields}"}), 400
    
    try:
        success = ConsentModel.revoke_consent(
            patient_id=data['patient_id'],
            doctor_id=data['doctor_id']
        )
        
        if success:
            return jsonify({"success": True, "message": "Consent revoked successfully"}), 200
        else:
            return jsonify({"error": "No active consent found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/consent/check', methods=['POST'])
def check_consent():
    """Check if doctor has consent to access patient's full medical history"""
    data = request.get_json()
    
    required_fields = ['patient_id', 'doctor_id']
    if not all(field in data for field in required_fields):
        return jsonify({"error": f"Missing required fields: {required_fields}"}), 400
    
    try:
        has_consent = ConsentModel.check_consent(
            patient_id=data['patient_id'],
            doctor_id=data['doctor_id']
        )
        
        return jsonify({
            "has_consent": has_consent,
            "patient_id": data['patient_id'],
            "doctor_id": data['doctor_id']
        }), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patient/<abha_id>/consents', methods=['GET'])
def get_patient_consents(abha_id):
    """Get all consents for a patient"""
    try:
        consents = ConsentModel.get_patient_consents(abha_id)
        return jsonify({
            "patient_id": abha_id,
            "consents": consents,
            "total": len(consents)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/doctor/<doctor_id>/consents', methods=['GET'])
def get_doctor_consents(doctor_id):
    """Get all patients who have granted consent to a doctor"""
    try:
        consents = ConsentModel.get_doctor_consents(doctor_id)
        return jsonify({
            "doctor_id": doctor_id,
            "consents": consents,
            "total": len(consents)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/doctor/patient-history/<abha_id>', methods=['GET'])
def get_full_patient_history(abha_id):
    """
    Get full patient medical history (requires consent)
    Doctor must have patient's consent to access this data
    """
    doctor_id = request.args.get('doctor_id') or request.headers.get('X-Doctor-ID')
    
    if not doctor_id:
        return jsonify({"error": "Doctor ID required"}), 400
    
    try:
        # Check consent
        has_consent = ConsentModel.check_consent(abha_id, doctor_id)
        
        if not has_consent:
            return jsonify({
                "error": "Access denied - Patient consent required",
                "has_consent": False
            }), 403
        
        # Load patient data from ABDM server
        response = requests.get(f"{ABDM_SERVER_URL}/fhir/Patient?identifier={abha_id}")
        
        if response.status_code != 200:
            return jsonify({"error": "Patient not found"}), 404
        
        patient_data = response.json()
        
        # Return full medical history
        return jsonify({
            "success": True,
            "has_consent": True,
            "patient": patient_data,
            "access_note": "Full medical history access granted by patient consent"
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 PrismCare API Server Starting...")
    print("=" * 60)
    print(f"📍 Running on: http://localhost:5002")
    print(f"🔗 ABDM Server: {ABDM_SERVER_URL}")
    print(f"🤖 LLM Enabled: {USE_LLM}")
    print("\n📋 Available Endpoints:")
    print("  POST /api/login")
    print("  POST /api/validate")
    print("  POST /api/admin/override")
    print("  GET  /api/admin/stats")
    print("  GET  /api/admin/overrides")
    print("  GET  /api/llm/status")
    print("  GET  /health")
    print("\n⚠️  Make sure mock_abdm_server.py is running on port 8080!")
    if USE_LLM:
        print("💡 LLM features enabled - ensure GEMINI_API_KEY is set in .env")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5002, debug=True)
