import { useState } from 'react';
import { Search, FileText, AlertCircle, Shield, Lock, LogOut, User, Network } from 'lucide-react';
import axios from 'axios';
import toast from 'react-hot-toast';
import Button from '../components/Button';
import Card from '../components/Card';
import Modal from '../components/Modal';
import MedicalHistoryModal from '../components/MedicalHistoryModal';
import SafetyAlerts from '../components/SafetyAlerts';
import InteractionGraph from '../components/InteractionGraphEnhanced';

export default function DoctorDashboard() {
    const [patientId, setPatientId] = useState('');
    const [patient, setPatient] = useState(null);
    const [medicine, setMedicine] = useState('');
    const [dosage, setDosage] = useState('');
    const [result, setResult] = useState(null);
    const [showOverrideModal, setShowOverrideModal] = useState(false);
    const [overrideReason, setOverrideReason] = useState('');
    const [analyzing, setAnalyzing] = useState(false);
    const [reports, setReports] = useState([]);
    const [loadingReports, setLoadingReports] = useState(false);
    const [showPrescribeModal, setShowPrescribeModal] = useState(false);
    const [prescriptionData, setPrescriptionData] = useState({
        dosage: '',
        frequency: '',
        duration: '',
        reasoning: ''
    });
    const [prescribing, setPrescribing] = useState(false);
    const [showHistoryModal, setShowHistoryModal] = useState(false);
    const [fullHistory, setFullHistory] = useState(null);
    const [loadingHistory, setLoadingHistory] = useState(false);
    const [hasConsent, setHasConsent] = useState(false);
    const [checkingConsent, setCheckingConsent] = useState(false);

    // Safety Engine state
    const [safetyAlerts, setSafetyAlerts] = useState([]);
    const [checkingSafety, setCheckingSafety] = useState(false);
    const [showGraphView, setShowGraphView] = useState(false);

    // Doctor authentication state
    const [isLoggedIn, setIsLoggedIn] = useState(false);
    const [doctor, setDoctor] = useState(null);
    const [loginId, setLoginId] = useState('');
    const [loginPassword, setLoginPassword] = useState('');
    const [loggingIn, setLoggingIn] = useState(false);

    const handleDoctorLogin = async (e) => {
        e.preventDefault();
        setLoggingIn(true);

        try {
            const response = await axios.post('/api/doctor/login', {
                doctor_id: loginId,
                password: loginPassword
            });

            setDoctor(response.data.doctor);
            setIsLoggedIn(true);
            toast.success(`Welcome, ${response.data.doctor.name}!`);
        } catch (error) {
            toast.error(error.response?.data?.error || 'Invalid credentials');
        } finally {
            setLoggingIn(false);
        }
    };

    const handleDoctorLogout = () => {
        setDoctor(null);
        setIsLoggedIn(false);
        setPatient(null);
        setLoginId('');
        setLoginPassword('');
        toast.success('Logged out successfully');
    };

    const handlePatientLookup = async (e) => {
        e.preventDefault();
        try {
            const response = await axios.post('/api/login', { abha_id: patientId });
            setPatient(response.data.patient);
            toast.success('Patient loaded');

            // Load patient reports
            loadPatientReports(patientId);

            // Check consent
            checkConsent(patientId);
        } catch (error) {
            toast.error('Patient not found');
        }
    };

    const checkConsent = async (abhaId) => {
        setCheckingConsent(true);
        try {
            const response = await axios.post('/api/consent/check', {
                patient_id: abhaId,
                doctor_id: doctor.id  // Use authenticated doctor ID
            });
            setHasConsent(response.data.has_consent);
        } catch (error) {
            console.error('Failed to check consent:', error);
            setHasConsent(false);
        } finally {
            setCheckingConsent(false);
        }
    };

    const loadPatientReports = async (abhaId) => {
        setLoadingReports(true);
        try {
            const response = await axios.get(`/api/doctor/reports/${abhaId}`);
            setReports(response.data.reports || []);
        } catch (error) {
            console.error('Failed to load reports:', error);
            setReports([]);
        } finally {
            setLoadingReports(false);
        }
    };

    const handleAnalyze = async (e) => {
        e.preventDefault();
        setAnalyzing(true);
        setCheckingSafety(true);
        try {
            const medicationHistory = patient.medications
                .filter(m => m.status === 'active')
                .map(m => m.name);

            // Run both old validation and new 4-layer safety check
            const [validationResponse, safetyResponse] = await Promise.all([
                axios.post('/api/validate', {
                    history: medicationHistory,
                    new_medicine: medicine
                }),
                axios.post('/api/safety/check', {
                    prescription_drug: medicine,
                    patient_profile: {
                        current_meds: medicationHistory,
                        conditions: patient.conditions || [],
                        diet: [],  // Can be enhanced later
                        allergies: patient.allergies || []
                    }
                })
            ]);

            setResult(validationResponse.data);
            setSafetyAlerts(safetyResponse.data.alerts || []);

            if (safetyResponse.data.alerts && safetyResponse.data.alerts.length > 0) {
                toast.error(`${safetyResponse.data.alerts.length} safety alerts detected!`);
            }
        } catch (error) {
            toast.error('Analysis failed');
            console.error('Analysis error:', error);
        } finally {
            setAnalyzing(false);
            setCheckingSafety(false);
        }
    };

    const handleOverride = async () => {
        try {
            await axios.post('/api/admin/override', {
                doctor_id: 'DR001',
                doctor_name: 'Dr. Smith',
                patient_id: patient.abha_id,
                drug: medicine,
                risk_level: result.risk_level,
                reason: overrideReason
            });
            toast.success('Override logged successfully');
            setShowOverrideModal(false);
            setOverrideReason('');
        } catch (error) {
            toast.error('Failed to log override');
        }
    };

    const handlePrescribe = async () => {
        if (!prescriptionData.dosage || !prescriptionData.frequency || !prescriptionData.duration || !prescriptionData.reasoning) {
            toast.error('Please fill in all prescription fields');
            return;
        }

        setPrescribing(true);
        try {
            // Save prescription to MongoDB
            const prescriptionPayload = {
                patient_id: patient.abha_id,
                doctor_id: doctor?.id || 'DR001',
                doctor_name: doctor?.name || 'Dr. Amit Smith',
                hospital: doctor?.hospital || 'Apollo Hospital, Delhi',

                medication: medicine,
                dosage: `${prescriptionData.dosage} ${prescriptionData.frequency}`,
                duration: prescriptionData.duration,
                instructions: prescriptionData.reasoning,

                // Include safety analysis results
                safety_alerts: safetyAlerts,
                ai_analysis: result || {},
                risk_level: result?.status || 'Unknown',

                // Optional diagnosis
                diagnosis: prescriptionData.diagnosis || ''
            };

            const response = await axios.post('/api/prescriptions', prescriptionPayload);

            toast.success(`✅ Prescription saved! ID: ${response.data.prescription_id}`);
            setShowPrescribeModal(false);
            setPrescriptionData({ dosage: '', frequency: '', duration: '', reasoning: '', diagnosis: '' });
        } catch (error) {
            console.error('Prescription save error:', error);
            toast.error(error.response?.data?.error || 'Failed to save prescription');
        } finally {
            setPrescribing(false);
        }
    };

    const fetchPatientHistory = async () => {
        if (!patient) return;

        if (!hasConsent) {
            toast.error('Patient consent required to view full medical history');
            return;
        }

        setLoadingHistory(true);
        try {
            // Fetch full patient data from ABDM server
            const response = await axios.get(`http://localhost:8080/fhir/Patient?identifier=${patient.abha_id}`);
            setFullHistory(response.data);
            setShowHistoryModal(true);
            toast.success('Patient medical history loaded');
        } catch (error) {
            toast.error('Failed to load patient history');
            console.error(error);
        } finally {
            setLoadingHistory(false);
        }
    };

    const handleRequestConsent = () => {
        toast('Please ask the patient to grant you access in their Patient Dashboard', {
            icon: '🔒',
            duration: 5000
        });
    };

    return (
        <div className="min-h-screen bg-slate-50 py-8">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between items-center mb-8">
                    <h1 className="text-3xl font-bold">Doctor Dashboard</h1>
                    {isLoggedIn && doctor && (
                        <div className="flex items-center gap-4">
                            <div className="text-right">
                                <div className="font-semibold">{doctor.name}</div>
                                <div className="text-sm text-slate-600">{doctor.specialization}</div>
                            </div>
                            <Button variant="ghost" onClick={handleDoctorLogout}>
                                <LogOut className="h-4 w-4 mr-2" />
                                Logout
                            </Button>
                        </div>
                    )}
                </div>

                {!isLoggedIn ? (
                    // Login Screen
                    <div className="max-w-md mx-auto mt-20">
                        <Card>
                            <div className="text-center mb-6">
                                <div className="inline-flex items-center justify-center w-16 h-16 bg-primary/10 rounded-full mb-4">
                                    <User className="h-8 w-8 text-primary" />
                                </div>
                                <h2 className="text-2xl font-bold">Doctor Login</h2>
                                <p className="text-slate-600 mt-2">Sign in to access patient records</p>
                            </div>

                            <form onSubmit={handleDoctorLogin} className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-1">
                                        Doctor ID
                                    </label>
                                    <input
                                        type="text"
                                        value={loginId}
                                        onChange={(e) => setLoginId(e.target.value)}
                                        placeholder="e.g., DR001"
                                        className="w-full px-4 py-2 border border-slate-300 rounded-soft focus:ring-2 focus:ring-primary focus:border-transparent"
                                        required
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-1">
                                        Password
                                    </label>
                                    <input
                                        type="password"
                                        value={loginPassword}
                                        onChange={(e) => setLoginPassword(e.target.value)}
                                        placeholder="Enter password"
                                        className="w-full px-4 py-2 border border-slate-300 rounded-soft focus:ring-2 focus:ring-primary focus:border-transparent"
                                        required
                                    />
                                </div>

                                <Button type="submit" className="w-full" loading={loggingIn}>
                                    Login
                                </Button>
                            </form>

                            <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                                <p className="text-sm text-blue-800 font-medium mb-2">Demo Credentials:</p>
                                <p className="text-xs text-blue-700">ID: DR001 | Password: doctor123</p>
                                <p className="text-xs text-blue-700">ID: DR002 | Password: doctor123</p>
                            </div>
                        </Card>
                    </div>
                ) : (
                    <>
                        <div className="grid lg:grid-cols-5 gap-6">
                            {/* Left Panel - Prescription Workspace */}
                            <div className="lg:col-span-3 space-y-6">
                                <Card>
                                    <h2 className="text-xl font-bold mb-4">Patient Lookup</h2>
                                    <form onSubmit={handlePatientLookup} className="flex gap-2">
                                        <input
                                            type="text"
                                            value={patientId}
                                            onChange={(e) => setPatientId(e.target.value)}
                                            placeholder="Enter ABHA ID"
                                            className="flex-1 px-4 py-2 border rounded-soft"
                                            required
                                        />
                                        <Button type="submit">Load Patient</Button>
                                    </form>
                                </Card>

                                {patient && (
                                    <>
                                        <Card>
                                            <h3 className="font-bold mb-2">{patient.name}</h3>
                                            <p className="text-sm text-slate-600">Age: {patient.age} | Gender: {patient.gender}</p>
                                            <div className="mt-4">
                                                <p className="text-sm font-medium">Current Medications:</p>
                                                <ul className="text-sm text-slate-600 mt-2 space-y-1">
                                                    {patient.medications.filter(m => m.status === 'active').map((med, i) => (
                                                        <li key={i}>• {med.name} - {med.dosage}</li>
                                                    ))}
                                                </ul>
                                            </div>

                                            {/* Consent Status */}
                                            <div className="mt-4 p-3 rounded-lg border">
                                                {checkingConsent ? (
                                                    <div className="text-sm text-slate-600">
                                                        Checking access permissions...
                                                    </div>
                                                ) : hasConsent ? (
                                                    <div className="flex items-center text-sm text-green-700 bg-green-50 border-green-200 p-2 rounded">
                                                        <Shield className="h-4 w-4 mr-2" />
                                                        <span className="font-medium">Access Granted</span>
                                                    </div>
                                                ) : (
                                                    <div className="flex items-center text-sm text-orange-700 bg-orange-50 border-orange-200 p-2 rounded">
                                                        <Lock className="h-4 w-4 mr-2" />
                                                        <span className="font-medium">No Access - Consent Required</span>
                                                    </div>
                                                )}
                                            </div>

                                            {/* Action Buttons */}
                                            <div className="mt-4 space-y-2">
                                                {hasConsent ? (
                                                    <Button
                                                        variant="outline"
                                                        className="w-full"
                                                        onClick={fetchPatientHistory}
                                                        loading={loadingHistory}
                                                    >
                                                        📋 View Full Medical History
                                                    </Button>
                                                ) : (
                                                    <Button
                                                        variant="outline"
                                                        className="w-full"
                                                        onClick={handleRequestConsent}
                                                    >
                                                        🔒 Request Patient Consent
                                                    </Button>
                                                )}
                                            </div>
                                        </Card>

                                        {/* Medical Reports Section */}
                                        <Card>
                                            <h3 className="font-bold mb-3 flex items-center gap-2">
                                                <FileText size={18} />
                                                Medical Reports ({reports.length})
                                            </h3>
                                            {loadingReports ? (
                                                <p className="text-sm text-slate-500">Loading reports...</p>
                                            ) : reports.length > 0 ? (
                                                <div className="space-y-3 max-h-64 overflow-y-auto">
                                                    {reports.map((report, idx) => (
                                                        <div key={idx} className="bg-slate-50 p-3 rounded border">
                                                            <div className="flex justify-between items-start mb-2">
                                                                <span className="text-xs text-slate-500">
                                                                    {new Date(report.upload_date).toLocaleDateString()}
                                                                </span>
                                                                <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                                                                    {report.extracted_data?.medications?.length || 0} meds
                                                                </span>
                                                            </div>
                                                            {report.extracted_data?.diagnosis && (
                                                                <p className="text-sm font-medium text-slate-700 mb-1">
                                                                    Dx: {report.extracted_data.diagnosis}
                                                                </p>
                                                            )}
                                                            <p className="text-xs text-slate-600 italic bg-white p-2 rounded border border-slate-200">
                                                                <strong className="text-slate-700">Clinical Notes:</strong>{' '}
                                                                {report.doctor_explanation || report.explanation || 'No clinical notes available'}
                                                            </p>
                                                            {report.extracted_data?.medications && (
                                                                <div className="mt-2 text-xs">
                                                                    <strong>Medications:</strong>
                                                                    <ul className="ml-4 mt-1">
                                                                        {report.extracted_data.medications.slice(0, 3).map((med, i) => (
                                                                            <li key={i}>• {med.medicine} {med.dosage}</li>
                                                                        ))}
                                                                        {report.extracted_data.medications.length > 3 && (
                                                                            <li className="text-slate-500">
                                                                                +{report.extracted_data.medications.length - 3} more
                                                                            </li>
                                                                        )}
                                                                    </ul>
                                                                </div>
                                                            )}
                                                        </div>
                                                    ))}
                                                </div>
                                            ) : (
                                                <p className="text-sm text-slate-500">No reports uploaded yet</p>
                                            )}
                                        </Card>

                                        <Card>
                                            <h2 className="text-xl font-bold mb-4">New Prescription</h2>
                                            <form onSubmit={handleAnalyze} className="space-y-4">
                                                <div>
                                                    <label className="block text-sm font-medium mb-2">Medicine Name</label>
                                                    <input
                                                        type="text"
                                                        value={medicine}
                                                        onChange={(e) => setMedicine(e.target.value)}
                                                        className="w-full px-4 py-2 border rounded-soft"
                                                        required
                                                    />
                                                </div>
                                                <div>
                                                    <label className="block text-sm font-medium mb-2">Dosage</label>
                                                    <input
                                                        type="text"
                                                        value={dosage}
                                                        onChange={(e) => setDosage(e.target.value)}
                                                        placeholder="e.g., 500mg twice daily"
                                                        className="w-full px-4 py-2 border rounded-soft"
                                                    />
                                                </div>
                                                <Button type="submit" className="w-full" loading={analyzing}>
                                                    Analyze Prescription
                                                </Button>
                                            </form>
                                        </Card>
                                    </>
                                )}
                            </div>

                            {/* Right Panel - AI Analysis */}
                            <div className="lg:col-span-2">
                                {result && (
                                    <Card className={result.status === 'Risky' ? 'border-2 border-danger' : 'border-2 border-accent'}>
                                        <h2 className="text-xl font-bold mb-4">AI Analysis</h2>

                                        <div className={`p-4 rounded-soft mb-4 ${result.status === 'Risky' ? 'bg-danger/10' : 'bg-accent/10'}`}>
                                            <p className={`font-bold ${result.status === 'Risky' ? 'text-danger' : 'text-accent'}`}>
                                                {result.status === 'Risky' ? '⚠ Risk Detected' : '✓ Safe'}
                                            </p>
                                        </div>

                                        <div className="space-y-4">
                                            <div>
                                                <h3 className="font-semibold text-sm text-slate-600 mb-2">Clinical Explanation</h3>
                                                <p className="text-sm">{result.doctor_explanation}</p>
                                            </div>

                                            {result.mechanism && (
                                                <div>
                                                    <h3 className="font-semibold text-sm text-slate-600 mb-2">Mechanism</h3>
                                                    <p className="text-sm">{result.mechanism}</p>
                                                </div>
                                            )}

                                            <div>
                                                <h3 className="font-semibold text-sm text-slate-600 mb-2">Source</h3>
                                                <p className="text-xs text-slate-500">{result.source}</p>
                                            </div>

                                            {result.status === 'Risky' && (
                                                <Button
                                                    variant="danger"
                                                    className="w-full"
                                                    onClick={() => setShowOverrideModal(true)}
                                                >
                                                    Override Risk
                                                </Button>
                                            )}

                                            <Button
                                                variant={result.status === 'Risky' ? 'outline' : 'primary'}
                                                className="w-full mt-2"
                                                onClick={() => setShowPrescribeModal(true)}
                                            >
                                                Prescribe to Patient
                                            </Button>
                                        </div>
                                    </Card>
                                )}

                                {/* 4-Layer Safety Alerts */}
                                {(safetyAlerts.length > 0 || checkingSafety) && (
                                    <Card className="mt-4 border-2 border-orange-300">
                                        <div className="flex items-center justify-between mb-4">
                                            <h2 className="text-xl font-bold flex items-center gap-2">
                                                <Shield className="text-orange-600" size={24} />
                                                Multi-Layer Safety Analysis
                                            </h2>
                                            {medicine && !checkingSafety && (
                                                <Button
                                                    variant="outline"
                                                    onClick={() => setShowGraphView(true)}
                                                    className="flex items-center gap-2"
                                                >
                                                    <Network size={18} />
                                                    View Interaction Graph
                                                </Button>
                                            )}
                                        </div>
                                        {checkingSafety ? (
                                            <div className="text-center py-8">
                                                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600 mx-auto mb-4"></div>
                                                <p className="text-slate-600">Running 4-layer safety checks...</p>
                                                <p className="text-xs text-slate-500 mt-2">
                                                    Checking: Drug-Drug, Drug-Disease, Drug-Food, Drug-Allergy
                                                </p>
                                            </div>
                                        ) : (
                                            <SafetyAlerts alerts={safetyAlerts} />
                                        )}
                                    </Card>
                                )}
                            </div>
                        </div>

                        {/* Interaction Graph Modal */}
                        {showGraphView && medicine && (
                            <InteractionGraph
                                drug={medicine}
                                patientProfile={patient}
                                onClose={() => setShowGraphView(false)}
                            />
                        )}

                        {/* Override Modal */}
                        <Modal isOpen={showOverrideModal} onClose={() => setShowOverrideModal(false)}>
                            <Modal.Header>Confirm Risk Override</Modal.Header>
                            <Modal.Body>
                                <p className="text-sm text-slate-600 mb-4">
                                    You are about to override a risk alert. Please provide justification.
                                </p>
                                <textarea
                                    value={overrideReason}
                                    onChange={(e) => setOverrideReason(e.target.value)}
                                    placeholder="Enter reason for override..."
                                    className="w-full px-4 py-2 border rounded-soft h-32"
                                    required
                                />
                            </Modal.Body>
                            <Modal.Footer>
                                <Button variant="ghost" onClick={() => setShowOverrideModal(false)}>
                                    Cancel
                                </Button>
                                <Button variant="danger" onClick={handleOverride}>
                                    Confirm Override
                                </Button>
                            </Modal.Footer>
                        </Modal>

                        {/* Prescription Modal */}
                        <Modal isOpen={showPrescribeModal} onClose={() => setShowPrescribeModal(false)}>
                            <Modal.Header>Prescribe Medicine to Patient</Modal.Header>
                            <Modal.Body>
                                <div className="space-y-4">
                                    <div className="bg-slate-50 p-3 rounded border">
                                        <p className="text-sm font-medium">Medicine: <span className="text-primary">{medicine}</span></p>
                                        {result && (
                                            <p className="text-xs text-slate-600 mt-1">
                                                Validation: <span className={result.status === 'Risky' ? 'text-danger font-medium' : 'text-accent font-medium'}>
                                                    {result.status}
                                                </span>
                                                {result.risk_level && ` (${result.risk_level})`}
                                            </p>
                                        )}
                                    </div>

                                    <div>
                                        <label className="block text-sm font-medium mb-2">Dosage *</label>
                                        <input
                                            type="text"
                                            value={prescriptionData.dosage}
                                            onChange={(e) => setPrescriptionData({ ...prescriptionData, dosage: e.target.value })}
                                            placeholder="e.g., 500mg"
                                            className="w-full px-4 py-2 border rounded-soft"
                                            required
                                        />
                                    </div>

                                    <div>
                                        <label className="block text-sm font-medium mb-2">Frequency *</label>
                                        <input
                                            type="text"
                                            value={prescriptionData.frequency}
                                            onChange={(e) => setPrescriptionData({ ...prescriptionData, frequency: e.target.value })}
                                            placeholder="e.g., Twice daily"
                                            className="w-full px-4 py-2 border rounded-soft"
                                            required
                                        />
                                    </div>

                                    <div>
                                        <label className="block text-sm font-medium mb-2">Duration *</label>
                                        <input
                                            type="text"
                                            value={prescriptionData.duration}
                                            onChange={(e) => setPrescriptionData({ ...prescriptionData, duration: e.target.value })}
                                            placeholder="e.g., 7 days"
                                            className="w-full px-4 py-2 border rounded-soft"
                                            required
                                        />
                                    </div>

                                    <div>
                                        <label className="block text-sm font-medium mb-2">Clinical Reasoning *</label>
                                        <textarea
                                            value={prescriptionData.reasoning}
                                            onChange={(e) => setPrescriptionData({ ...prescriptionData, reasoning: e.target.value })}
                                            placeholder="Enter your clinical reasoning (will be converted to patient-friendly language)..."
                                            className="w-full px-4 py-2 border rounded-soft h-32"
                                            required
                                        />
                                        <p className="text-xs text-slate-500 mt-1">
                                            💡 Your clinical notes will be automatically converted to patient-friendly language using AI
                                        </p>
                                    </div>
                                </div>
                            </Modal.Body>
                            <Modal.Footer>
                                <Button variant="ghost" onClick={() => setShowPrescribeModal(false)}>
                                    Cancel
                                </Button>
                                <Button variant="primary" onClick={handlePrescribe} loading={prescribing}>
                                    Send Prescription
                                </Button>
                            </Modal.Footer>
                        </Modal>
                    </>
                )}

                {/* Medical History Modal */}
                <MedicalHistoryModal
                    isOpen={showHistoryModal}
                    onClose={() => setShowHistoryModal(false)}
                    patient={patient}
                    fullHistory={fullHistory}
                />
            </div>
        </div>
    );
}
