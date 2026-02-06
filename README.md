# 🏥 PrismCare - AI-Powered Medical Safety Platform

> **ABDM-Compliant Healthcare Platform with 4-Layer Drug Safety Engine**

PrismCare is an advanced healthcare platform that integrates with India's Ayushman Bharat Digital Mission (ABDM) to provide intelligent prescription validation, consent management, and comprehensive medical record keeping.

---

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Database Schema](#-database-schema)
- [Key Implementations](#-key-implementations)
- [Project Structure](#-project-structure)
- [Screenshots](#-screenshots)
- [Future Enhancements](#-future-enhancements)

---

## ✨ Features

### 🛡️ 1. Multi-Layer Drug Safety Engine

**4-Layer Safety Analysis System**:
- **Layer 1: Drug-Drug Interactions** - Graph-based interaction detection
- **Layer 2: Drug-Disease Contraindications** - Medical condition checks
- **Layer 3: Drug-Food Interactions** - Lifestyle compatibility analysis
- **Layer 4: Drug-Allergy Cross-Sensitivity** - Allergic reaction prevention

**Implementation**: [`backend/safety_engine.py`](backend/safety_engine.py)

```python
class SafetyEngine:
    def check_safety(self, prescription_drug, patient_profile):
        alerts = []
        alerts.extend(self._check_drug_drug(prescription_drug, patient_profile))
        alerts.extend(self._check_drug_disease(prescription_drug, patient_profile))
        alerts.extend(self._check_drug_food(prescription_drug, patient_profile))
        alerts.extend(self._check_drug_allergy(prescription_drug, patient_profile))
        return alerts
```

**Knowledge Base**: 27 nodes, 20 edges covering common medications
- File: [`backend/knowledge_graph.json`](backend/knowledge_graph.json)
- Includes: Warfarin, Aspirin, Metformin, Lisinopril, Atorvastatin, etc.

---

### 🔐 2. ABDM Consent Management

**FHIR-Compliant Consent System**:
- Patient grants/revokes access to medical records
- Doctor requests consent before viewing data
- Consent expiry and audit logging
- Real-time consent status checking

**Implementation**: [`backend/consent_model.py`](backend/consent_model.py)

```python
class ConsentModel:
    def grant_consent(self, patient_id, doctor_id, purpose, expiry_date):
        # Creates FHIR-compliant consent record
        
    def check_consent(self, patient_id, doctor_id):
        # Validates active consent exists
```

**Features**:
- ✅ Consent request workflow
- ✅ Expiry date management
- ✅ Purpose-based access control
- ✅ MongoDB persistence

---

### 🤖 3. AI-Powered Clinical Explanations

**Gemini LLM Integration**:
- Converts medical jargon to patient-friendly language
- Generates clinical reasoning explanations
- Analyzes medical reports (X-rays, lab results)
- Dual explanations: Doctor (technical) + Patient (simple)

**Implementation**: [`backend/llm_service.py`](backend/llm_service.py)

```python
def generate_prescription_explanation(doctor_reasoning):
    prompt = f"""Convert this clinical reasoning to patient-friendly language:
    {doctor_reasoning}
    
    Make it simple, reassuring, and easy to understand."""
    
    response = model.generate_content(prompt)
    return response.text
```

**Use Cases**:
- Prescription explanations
- Medical report analysis
- Drug interaction warnings
- Treatment plan summaries

---

### 📊 4. Interactive 3D Graph Visualization

**Force-Directed Drug Interaction Network**:
- Visual representation of drug relationships
- Color-coded by entity type and risk severity
- Patient-specific highlighting (yellow borders)
- Interactive hover tooltips with medical context

**Implementation**: [`frontend/src/components/InteractionGraphEnhanced.jsx`](frontend/src/components/InteractionGraphEnhanced.jsx)

**Features**:
- 🎨 **Node Colors**: Drug (blue), Enzyme (purple), Food (yellow), Disease (red), Allergy (orange)
- 🔴 **Edge Colors**: Critical (red), High (orange), Moderate (yellow), Low (gray)
- 🏷️ **Edge Labels**: Relationship types (contraindicated_in, metabolizes, decreases_efficacy)
- 🎯 **Patient-Specific**: Bold colors + yellow borders for patient-relevant nodes

**Visual Indicators**:
```javascript
// Patient-specific nodes have yellow borders
if (node.isPatientSpecific) {
    ctx.strokeStyle = '#fbbf24'; // Yellow border
    ctx.lineWidth = 3;
    ctx.stroke();
}
```

---

### 👨‍⚕️ 5. Doctor Authentication & Session Management

**Secure Doctor Login**:
- Doctor ID + Password authentication
- Session management with doctor context
- Role-based access control
- Logout functionality

**Implementation**: [`backend/app.py`](backend/app.py) - `/api/doctor/login`

```python
@app.route('/api/doctor/login', methods=['POST'])
def doctor_login():
    doctor_id = request.json.get('doctor_id')
    password = request.json.get('password')
    
    # Validate credentials from doctors.json
    if doctor and doctor['password'] == password:
        return jsonify({"doctor": doctor_info}), 200
```

**Doctor Data**: [`backend/doctors.json`](backend/doctors.json)
- Sample doctors with specializations
- Hospital affiliations
- Credentials for testing

---

### 📋 6. Comprehensive Medical History

**Patient Medical Records**:
- Chronic conditions with ICD codes
- Allergy records with severity levels
- Hospital visit history
- Lab test results with normal ranges
- Current medications

**Data Source**: [`backend/patients.json`](backend/patients.json)

**Example Patient Record**:
```json
{
  "ABHA001": {
    "name": "Rajesh Kumar",
    "age": 58,
    "chronic_conditions": [
      {
        "condition": "Type 2 Diabetes Mellitus",
        "icd_code": "E11.9",
        "severity": "Moderate"
      }
    ],
    "allergies": [
      {
        "allergen": "Penicillin",
        "reaction": "Severe rash",
        "severity": "High"
      }
    ],
    "current_medications": [
      "Warfarin - 5mg Once daily",
      "Metformin - 500mg Twice daily"
    ]
  }
}
```

---

### 💾 7. Prescription Database Persistence

**MongoDB Integration**:
- Prescriptions saved permanently to database
- Retrieve patient prescription history
- Includes complete safety analysis results
- Auto-generated prescription IDs

**Implementation**: [`backend/app.py`](backend/app.py)

**API Endpoints**:
```python
# Save prescription
POST /api/prescriptions
{
  "patient_id": "ABHA001",
  "medication": "Warfarin",
  "dosage": "5mg Twice daily",
  "safety_alerts": [...],
  "ai_analysis": {...}
}

# Retrieve prescriptions
GET /api/prescriptions/ABHA001
```

**Database Schema**:
```javascript
{
  prescription_id: "RX-20260206154700",
  patient_id: "ABHA001",
  medication: "Warfarin",
  dosage: "5mg Twice daily",
  duration: "30 days",
  safety_alerts: [...],
  prescribed_date: "2026-02-06T15:47:00Z",
  doctor_name: "Dr. Amit Smith",
  status: "active"
}
```

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Doctor     │  │   Patient    │  │  Consent     │      │
│  │  Dashboard   │  │  Dashboard   │  │  Management  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Backend (Flask API)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Safety     │  │     LLM      │  │   Consent    │      │
│  │   Engine     │  │   Service    │  │    Model     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Layer                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   MongoDB    │  │  Knowledge   │  │  ABDM Mock   │      │
│  │  (Consents,  │  │    Graph     │  │   Server     │      │
│  │Prescriptions)│  │    (JSON)    │  │   (FHIR)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

```
Doctor Login → Load Patient → Check Consent → Analyze Prescription
     ↓              ↓              ↓                  ↓
  Auth Check   ABDM Server   MongoDB Query    Safety Engine
     ↓              ↓              ↓                  ↓
  Session      Patient Data   Consent Status   4-Layer Check
     ↓              ↓              ↓                  ↓
  Dashboard    Medical History  Grant/Deny    Safety Alerts
     ↓              ↓              ↓                  ↓
  Prescribe    Display Info   Access Control  Save to MongoDB
```

---

## 🛠️ Tech Stack

### Frontend
- **Framework**: React 18
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Notifications**: React Hot Toast
- **Icons**: Lucide React
- **Graph Visualization**: react-force-graph-2d
- **Build Tool**: Vite

### Backend
- **Framework**: Flask (Python)
- **CORS**: Flask-CORS
- **Database**: MongoDB (PyMongo)
- **AI/LLM**: Google Gemini 2.5 Flash
- **Graph Processing**: NetworkX
- **Environment**: python-dotenv

### Database
- **Primary**: MongoDB (Consents, Prescriptions)
- **Mock Data**: JSON files (Patients, Doctors, Knowledge Graph)

### External Services
- **ABDM Mock Server**: FHIR-compliant patient data
- **Gemini API**: AI-powered explanations

---

## 📦 Installation

### Prerequisites
- Node.js 18+ and npm
- Python 3.9+
- MongoDB 6.0+
- Google Gemini API Key

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd Project
```

### Step 2: Backend Setup
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install flask flask-cors pymongo requests python-dotenv networkx google-generativeai

# Create .env file
cat > .env << EOF
GEMINI_API_KEY=your_gemini_api_key_here
USE_LLM=true
EOF

# Start MongoDB
mongod --dbpath /path/to/data/db

# Start ABDM Mock Server
python3 mock_abdm_server.py  # Port 8080

# Start Main API Server
python3 app.py  # Port 5002
```

### Step 3: Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev  # Port 5173
```

### Step 4: Access Application
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5002
- **ABDM Mock**: http://localhost:8080

---

## 🎮 Usage

### Doctor Workflow

#### 1. Login
```
Doctor ID: DR001
Password: password123
```

#### 2. Load Patient
```
ABHA ID: ABHA001 (Rajesh Kumar)
```

#### 3. Request Consent
- Click "Request Consent"
- Patient grants access
- View full medical history

#### 4. Prescribe Medication
```
Medicine: Warfarin
Dosage: 5mg
Frequency: Twice daily
Duration: 30 days
```

#### 5. Analyze Safety
- Click "Analyze Prescription"
- View 4-layer safety alerts
- Check interaction graph
- Review AI explanation

#### 6. Save Prescription
- Click "Prescribe to Patient"
- Fill prescription form
- Submit to MongoDB
- Prescription ID generated

---

## 📡 API Documentation

### Authentication

#### `POST /api/doctor/login`
**Request**:
```json
{
  "doctor_id": "DR001",
  "password": "password123"
}
```

**Response**:
```json
{
  "doctor": {
    "id": "DR001",
    "name": "Dr. Amit Smith",
    "specialization": "General Physician",
    "hospital": "Apollo Hospital, Delhi"
  }
}
```

---

### Patient Management

#### `POST /api/login`
**Request**:
```json
{
  "abha_id": "ABHA001"
}
```

**Response**:
```json
{
  "patient": {
    "abha_id": "ABHA001",
    "name": "Rajesh Kumar",
    "age": 58,
    "current_meds": ["Warfarin", "Metformin"],
    "conditions": ["Type 2 Diabetes", "Atrial Fibrillation"],
    "allergies": ["Penicillin", "Sulfa drugs"]
  }
}
```

---

### Consent Management

#### `POST /api/consent/request`
**Request**:
```json
{
  "patient_id": "ABHA001",
  "doctor_id": "DR001",
  "purpose": "Prescription validation and medical history review",
  "expiry_days": 30
}
```

**Response**:
```json
{
  "consent_id": "CONSENT-001",
  "status": "pending"
}
```

#### `POST /api/consent/grant`
**Request**:
```json
{
  "patient_id": "ABHA001",
  "doctor_id": "DR001"
}
```

**Response**:
```json
{
  "message": "Consent granted successfully",
  "expires_at": "2026-03-08T15:00:00Z"
}
```

#### `POST /api/consent/check`
**Request**:
```json
{
  "patient_id": "ABHA001",
  "doctor_id": "DR001"
}
```

**Response**:
```json
{
  "has_consent": true,
  "consent_id": "CONSENT-001",
  "granted_at": "2026-02-06T15:00:00Z",
  "expires_at": "2026-03-08T15:00:00Z"
}
```

---

### Safety Analysis

#### `POST /api/safety/check`
**Request**:
```json
{
  "prescription_drug": "Warfarin",
  "patient_profile": {
    "current_meds": ["Metformin"],
    "conditions": ["Type 2 Diabetes", "Atrial Fibrillation"],
    "allergies": ["Penicillin"],
    "diet": ["Spinach"]
  }
}
```

**Response**:
```json
{
  "status": "Safe",
  "alerts": [
    {
      "layer": "Drug-Food",
      "severity": "Moderate",
      "pathway": "Warfarin → Spinach",
      "mechanism": "Vitamin K in spinach decreases Warfarin efficacy",
      "recommendation": "Maintain consistent Vitamin K intake"
    }
  ],
  "checked_layers": ["Graph (Drug-Drug)", "Disease", "Food", "Allergy"]
}
```

#### `GET /api/safety/graph?drug=Warfarin&patient_id=ABHA001`
**Response**:
```json
{
  "nodes": [
    {
      "id": "Warfarin",
      "type": "Drug",
      "class": "Anticoagulant",
      "isPatientSpecific": true
    },
    {
      "id": "Bleeding Disorder",
      "type": "Disease",
      "isPatientSpecific": false
    }
  ],
  "links": [
    {
      "source": "Warfarin",
      "target": "Bleeding Disorder",
      "relation": "contraindicated_in",
      "risk_level": "Critical",
      "isPatientSpecific": false
    }
  ]
}
```

---

### Prescription Management

#### `POST /api/prescriptions`
**Request**:
```json
{
  "patient_id": "ABHA001",
  "medication": "Warfarin",
  "dosage": "5mg Twice daily",
  "duration": "30 days",
  "instructions": "Take with food, monitor INR",
  "safety_alerts": [...],
  "ai_analysis": {...},
  "risk_level": "Safe",
  "doctor_id": "DR001",
  "doctor_name": "Dr. Amit Smith"
}
```

**Response**:
```json
{
  "success": true,
  "prescription_id": "RX-20260206154700",
  "message": "Prescription saved successfully"
}
```

#### `GET /api/prescriptions/:patientId`
**Response**:
```json
{
  "patient_id": "ABHA001",
  "count": 2,
  "prescriptions": [
    {
      "prescription_id": "RX-20260206154700",
      "medication": "Warfarin",
      "dosage": "5mg Twice daily",
      "prescribed_date": "2026-02-06T15:47:00Z",
      "doctor_name": "Dr. Amit Smith",
      "status": "active"
    }
  ]
}
```

---

## 🗄️ Database Schema

### MongoDB Collections

#### 1. **consents**
```javascript
{
  _id: ObjectId,
  consent_id: "CONSENT-001",
  patient_id: "ABHA001",
  doctor_id: "DR001",
  purpose: "Prescription validation",
  status: "granted",
  granted_at: ISODate("2026-02-06T15:00:00Z"),
  expires_at: ISODate("2026-03-08T15:00:00Z"),
  created_at: ISODate("2026-02-06T14:00:00Z")
}
```

#### 2. **prescriptions**
```javascript
{
  _id: ObjectId,
  prescription_id: "RX-20260206154700",
  patient_id: "ABHA001",
  doctor_id: "DR001",
  doctor_name: "Dr. Amit Smith",
  hospital: "Apollo Hospital, Delhi",
  
  medication: "Warfarin",
  dosage: "5mg Twice daily",
  duration: "30 days",
  instructions: "Take with food",
  
  safety_alerts: [
    {
      layer: "Drug-Food",
      severity: "Moderate",
      pathway: "Warfarin → Spinach"
    }
  ],
  ai_analysis: {
    status: "Safe",
    explanation: "..."
  },
  risk_level: "Safe",
  
  prescribed_date: ISODate("2026-02-06T15:47:00Z"),
  status: "active",
  diagnosis: "Atrial Fibrillation"
}
```

---

## 🔑 Key Implementations

### 1. Safety Engine Algorithm

**File**: `backend/safety_engine.py`

```python
class SafetyEngine:
    def __init__(self):
        self.graph = nx.Graph()
        self.nodes_data = {}
        self.load_data()
    
    def check_safety(self, prescription_drug, patient_profile):
        """
        4-Layer Safety Check
        Returns list of alerts with severity, pathway, and recommendations
        """
        alerts = []
        
        # Layer 1: Drug-Drug Interactions (Graph-based)
        alerts.extend(self._check_drug_drug(prescription_drug, patient_profile))
        
        # Layer 2: Drug-Disease Contraindications
        alerts.extend(self._check_drug_disease(prescription_drug, patient_profile))
        
        # Layer 3: Drug-Food Interactions
        alerts.extend(self._check_drug_food(prescription_drug, patient_profile))
        
        # Layer 4: Drug-Allergy Cross-Sensitivity
        alerts.extend(self._check_drug_allergy(prescription_drug, patient_profile))
        
        return alerts
    
    def _check_drug_drug(self, drug, patient_profile):
        """Check for drug-drug interactions using graph traversal"""
        alerts = []
        current_meds = patient_profile.get('current_meds', [])
        
        for med in current_meds:
            if self.graph.has_edge(drug, med):
                edge_data = self.graph.get_edge_data(drug, med)
                alerts.append({
                    "layer": "Drug-Drug (Graph)",
                    "severity": self._infer_risk_level(edge_data.get('relation')),
                    "pathway": f"{drug} ↔ {med}",
                    "mechanism": edge_data.get('mechanism'),
                    "recommendation": "Consider alternative or monitor closely."
                })
        
        return alerts
```

---

### 2. Consent Management

**File**: `backend/consent_model.py`

```python
class ConsentModel:
    def __init__(self, db):
        self.collection = db['consents']
    
    def grant_consent(self, patient_id, doctor_id, purpose, expiry_date):
        """Create FHIR-compliant consent record"""
        consent = {
            "consent_id": f"CONSENT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "purpose": purpose,
            "status": "granted",
            "granted_at": datetime.now(),
            "expires_at": expiry_date,
            "created_at": datetime.now()
        }
        
        self.collection.insert_one(consent)
        return consent['consent_id']
    
    def check_consent(self, patient_id, doctor_id):
        """Validate active consent exists"""
        consent = self.collection.find_one({
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "status": "granted",
            "expires_at": {"$gt": datetime.now()}
        })
        
        return consent is not None
```

---

### 3. Interactive Graph Visualization

**File**: `frontend/src/components/InteractionGraphEnhanced.jsx`

```javascript
const InteractionGraphEnhanced = ({ drug, patientProfile, onClose }) => {
    const [graphData, setGraphData] = useState({ nodes: [], links: [] });
    
    // Fetch graph data from backend
    useEffect(() => {
        fetch(`/api/safety/graph?drug=${drug}&patient_id=${patientProfile?.abha_id}`)
            .then(res => res.json())
            .then(data => {
                // Enhance with patient-specific flags
                const enhancedNodes = data.nodes.map(node => ({
                    ...node,
                    isPatientSpecific: isNodePatientRelevant(node, patientProfile)
                }));
                
                setGraphData({ nodes: enhancedNodes, links: data.links });
            });
    }, [drug, patientProfile]);
    
    // Color coding for visual clarity
    const getNodeColor = (node) => {
        if (node.isPatientSpecific) {
            // Bold colors for patient-specific nodes
            return node.type === 'Drug' ? '#1d4ed8' : '#dc2626';
        }
        // Light colors for general knowledge
        return node.type === 'Drug' ? '#93c5fd' : '#fca5a5';
    };
    
    return (
        <ForceGraph2D
            graphData={graphData}
            nodeColor={getNodeColor}
            linkColor={getLinkColor}
            linkLabel={(link) => `${link.relation}\nRisk: ${link.risk_level}`}
            nodeCanvasObject={(node, ctx, globalScale) => {
                // Custom rendering with patient-specific highlighting
                if (node.isPatientSpecific) {
                    ctx.strokeStyle = '#fbbf24'; // Yellow border
                    ctx.lineWidth = 3;
                    ctx.stroke();
                }
            }}
        />
    );
};
```

---

### 4. AI-Powered Explanations

**File**: `backend/llm_service.py`

```python
import google.generativeai as genai

genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
model = genai.GenerativeModel('gemini-2.5-flash')

def generate_prescription_explanation(doctor_reasoning):
    """Convert clinical reasoning to patient-friendly language"""
    prompt = f"""
    You are a medical communication expert. Convert this doctor's clinical 
    reasoning into simple, patient-friendly language:
    
    Doctor's Notes: {doctor_reasoning}
    
    Requirements:
    - Use simple words (avoid medical jargon)
    - Be reassuring and clear
    - Explain WHY the medication is needed
    - Mention any important precautions
    - Keep it under 100 words
    """
    
    response = model.generate_content(prompt)
    return response.text

def analyze_report_image(image_path):
    """Analyze medical reports using vision model"""
    image = Image.open(image_path)
    
    prompt = """
    Analyze this medical report and provide:
    1. Key findings
    2. Abnormal values (if any)
    3. Clinical significance
    4. Recommendations
    """
    
    response = model.generate_content([prompt, image])
    return response.text
```

---

## 📁 Project Structure

```
Project/
├── backend/
│   ├── app.py                      # Main Flask API server
│   ├── safety_engine.py            # 4-Layer safety analysis
│   ├── consent_model.py            # FHIR consent management
│   ├── llm_service.py              # Gemini AI integration
│   ├── mock_abdm_server.py         # ABDM FHIR mock server
│   ├── knowledge_graph.json        # Drug interaction database
│   ├── patients.json               # Patient medical records
│   ├── doctors.json                # Doctor credentials
│   └── requirements.txt            # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   └── DoctorDashboard.jsx # Main doctor interface
│   │   ├── components/
│   │   │   ├── SafetyAlerts.jsx    # Safety alert display
│   │   │   ├── InteractionGraphEnhanced.jsx  # 3D graph viz
│   │   │   ├── MedicalHistoryModal.jsx       # Patient history
│   │   │   ├── Button.jsx          # Reusable button component
│   │   │   ├── Card.jsx            # Card component
│   │   │   └── Modal.jsx           # Modal component
│   │   ├── App.jsx                 # React app entry
│   │   └── main.jsx                # Vite entry point
│   ├── package.json                # Node dependencies
│   └── vite.config.js              # Vite configuration
│
└── README.md                       # This file
```

---

## 📸 Screenshots

### Doctor Dashboard - Patient Lookup & Safety Analysis
![Doctor Dashboard](file:///Users/swayam/.gemini/antigravity/brain/12afe3fc-e309-4286-b81f-255372486aed/media__1770361495655.png)
*Complete doctor interface showing patient lookup, medical history, and prescription analysis*

### Multi-Layer Safety Analysis Results
![Safety Analysis](file:///Users/swayam/.gemini/antigravity/brain/12afe3fc-e309-4286-b81f-255372486aed/media__1770362626436.png)
*4-layer safety check results with color-coded risk levels and AI-powered explanations*

### Interactive 3D Graph Visualization
![Interaction Graph](file:///Users/swayam/.gemini/antigravity/brain/12afe3fc-e309-4286-b81f-255372486aed/media__1770360507659.png)
*Force-directed graph showing drug interactions with patient-specific highlighting*

### Consent Management System
![Consent Management](file:///Users/swayam/.gemini/antigravity/brain/12afe3fc-e309-4286-b81f-255372486aed/consent_management_ui_1770153816307.png)
*ABDM-compliant consent request and grant workflow*

### Consent Granted Successfully
![Consent Granted](file:///Users/swayam/.gemini/antigravity/brain/12afe3fc-e309-4286-b81f-255372486aed/consent_granted_successfully_1770153852820.png)
*Confirmation screen after patient grants access to medical records*

### Doctor Authentication
![Doctor Login](file:///Users/swayam/.gemini/antigravity/brain/12afe3fc-e309-4286-b81f-255372486aed/doctor_login_success_1770154643659.png)
*Secure doctor login with session management*

---

## 🚀 Future Enhancements

### Planned Features

#### 1. **Patient Dashboard**
- View prescription history
- Download prescriptions as PDF
- Medication reminders
- Adherence tracking

#### 2. **Treatment Records**
- Complete treatment episodes
- Attach medical documents (X-rays, lab reports)
- Discharge summaries
- Cross-hospital data portability

#### 3. **Advanced Safety Features**
- **CYP450 Genetic Markers**: Pharmacogenomic analysis
- **Dietary Tracking**: Patient food intake monitoring
- **Pregnancy Warnings**: Teratogenic drug alerts
- **Age-Based Dosing**: Pediatric/geriatric adjustments

#### 4. **Real ABDM Integration**
- Connect to production ABDM servers
- FHIR resource synchronization
- Health locker integration
- Consent artifact exchange

#### 5. **Analytics Dashboard**
- Prescription trends
- Safety alert statistics
- Doctor performance metrics
- Patient outcomes tracking

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 👥 Team

- **Developer**: [Your Name]
- **Project**: PrismCare - ABDM Healthcare Platform
- **Contact**: [Your Email]

---

## 🙏 Acknowledgments

- **ABDM (Ayushman Bharat Digital Mission)** for healthcare digitization vision
- **Google Gemini** for AI-powered medical explanations
- **MongoDB** for flexible healthcare data storage
- **React Force Graph** for interactive visualizations

---

## 📞 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Email: [support@prismcare.com]
- Documentation: [docs.prismcare.com]

---

**Built with ❤️ for better healthcare in India**
