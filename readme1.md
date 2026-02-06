# 🩺 PrismCare  
**AI-Powered Clinical Safety & Consent Management Platform**

PrismCare is a production-ready MVP designed to improve prescription safety, patient consent handling, and clinical decision transparency using rule-based safety layers, knowledge graphs, and AI-generated explanations.

---

## 🚀 Key Highlights
- Multi-layer drug safety analysis engine
- ABDM-aligned consent management
- AI-powered clinical explanations (Doctor + Patient views)
- Interactive 3D drug interaction visualization
- Secure doctor authentication
- Persistent prescription and consent storage

---

## 🛡️ Multi-Layer Drug Safety Engine
**Status:** ✅ Complete  
**API:** `POST /api/safety/check`

**Files**
- `backend/safety_engine.py`
- `backend/knowledge_graph.json`

**Safety Layers**
1. Drug–Drug Interactions (Graph-based)
2. Drug–Disease Contraindications
3. Drug–Food Interactions
4. Drug–Allergy Cross-Sensitivity

**Coverage**
- 27 drug nodes
- 20 interaction edges

---

## 🔐 ABDM Consent Management
**Status:** ✅ Complete  

**APIs**
- `POST /api/consent/request`
- `POST /api/consent/grant`
- `POST /api/consent/check`

**Features**
- FHIR-compliant consent records
- Expiry date enforcement
- MongoDB persistence
- Real-time consent validation

**Files**
- `backend/consent_model.py`

---

## 🤖 AI-Powered Explanations
**Status:** ✅ Complete  

**Model**
- Google Gemini 2.5 Flash

**Features**
- Converts clinical terminology to patient-friendly language
- Medical report summarization
- Dual explanations:
  - Doctor-focused (technical)
  - Patient-focused (simplified)

**Files**
- `backend/llm_service.py`

---

## 📊 Interactive 3D Graph Visualization
**Status:** ✅ Complete  
**API:** `GET /api/safety/graph`

**Features**
- Force-directed network layout
- Color-coded risk levels
- Patient-specific highlighting
- Interactive hover tooltips
- Visible edge labels

**File**
- `frontend/src/components/InteractionGraphEnhanced.jsx`

---

## 👨‍⚕️ Doctor Authentication
**Status:** ✅ Complete  
**API:** `POST /api/doctor/login`

**Features**
- Secure credential-based login
- Session management
- Doctor context attached to prescriptions

**Files**
- `backend/app.py`
- `backend/doctors.json`

---

## 📋 Comprehensive Medical History
**Status:** ✅ Complete  

**Features**
- Chronic conditions with ICD codes
- Allergy records
- Hospital visit history
- Lab test reports
- Active medications

**File**
- `backend/patients.json`

---

## 💾 Prescription Persistence
**Status:** ✅ Complete  

**APIs**
- `POST /api/prescriptions`
- `GET /api/prescriptions/:patientId`

**Database**
- MongoDB: `prismcare.prescriptions`

**Features**
- Permanent prescription storage
- Auto-generated prescription IDs
- Embedded safety analysis
- Doctor and hospital metadata

**File**
- `backend/app.py` (Lines 231–318)

---

## 📊 Project Statistics
| Metric | Value |
|------|------|
| API Endpoints | 15+ |
| Backend Files | 8 |
| Frontend Components | 10+ |
| Database Collections | 2 |
| Lines of Code | ~3,000 |
| Drug Coverage | 27 drugs |
| Sample Patients | 10 |
| Sample Doctors | 5 |

---

## 🔗 Documentation
- **Main README:** `README.md`
- **Setup Guide:** `setup_guide.md`
- **Safety Walkthrough:** `safety_walkthrough.md`
- **Consent Walkthrough:** `consent_walkthrough.md`
- **Prescription Persistence:** `prescription_persistence_walkthrough.md`
- **Graph Enhancements:** `graph_enhancements.md`

---

## 🚀 Planned Enhancements

### Patient Dashboard
- Patient login
- Prescription history
- Document library
- Medication timeline

### Treatment Records
- Treatment episode management
- Lab report & X-ray uploads
- Discharge summaries
- Cross-hospital portability

### Advanced Safety Features
- CYP450 genetic marker analysis
- Dietary interaction tracking
- Pregnancy warnings
- Age-based dosage validation

---

## 🧪 Testing Credentials

### Doctors
- **DR001 / password123** — Dr. Amit Smith  
- **DR002 / password123** — Dr. Priya Mehta  

### Patients
- **ABHA001:** Rajesh Kumar — Type 2 Diabetes, Atrial Fibrillation  
- **ABHA002:** Priya Sharma — Hypertension, Hyperlipidemia  
- **ABHA003:** Arjun Patel — Asthma, Seasonal Allergies  

### Sample Prescriptions
- Warfarin → Moderate risk (CYP2C9 interaction)
- Aspirin → Generally safe
- Metformin → Renal function check advised
- Lisinopril → Blood pressure monitoring required

---

## 📦 Versioning
- **Version:** 1.0.0  
- **Status:** Production-Ready MVP  
- **Last Updated:** February 6, 2026

---

## 📜 License
This project is released under the MIT License.