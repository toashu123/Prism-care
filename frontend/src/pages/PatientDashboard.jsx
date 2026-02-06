import { useState } from 'react';
import { motion } from 'framer-motion';
import { Search, CheckCircle2, AlertTriangle, Loader2, Pill, Calendar } from 'lucide-react';
import axios from 'axios';
import toast from 'react-hot-toast';
import Button from '../components/Button';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import UploadReport from '../components/UploadReport';
import MedicalHistoryModal from '../components/MedicalHistoryModal';
import ConsentManagement from '../components/ConsentManagement';

export default function PatientDashboard() {
    const [abhaId, setAbhaId] = useState('');
    const [patient, setPatient] = useState(null);
    const [medicine, setMedicine] = useState('');
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [analyzing, setAnalyzing] = useState(false);
    const [prescriptions, setPrescriptions] = useState([]);
    const [loadingPrescriptions, setLoadingPrescriptions] = useState(false);
    const [showHistoryModal, setShowHistoryModal] = useState(false);
    const [fullHistory, setFullHistory] = useState(null);
    const [loadingHistory, setLoadingHistory] = useState(false);

    const handleLogin = async (e) => {
        e.preventDefault();
        setLoading(true);

        try {
            const response = await axios.post('/api/login', { abha_id: abhaId });
            setPatient(response.data.patient);
            toast.success(`Welcome, ${response.data.patient.name}!`);

            // Load prescriptions after login
            loadPrescriptions(abhaId);
        } catch (error) {
            toast.error(error.response?.data?.error || 'Login failed');
        } finally {
            setLoading(false);
        }
    };

    const loadPrescriptions = async (patientAbhaId) => {
        setLoadingPrescriptions(true);
        try {
            const response = await axios.get(`/api/patient/prescriptions/${patientAbhaId}`);
            setPrescriptions(response.data.prescriptions || []);
        } catch (error) {
            console.error('Failed to load prescriptions:', error);
            setPrescriptions([]);
        } finally {
            setLoadingPrescriptions(false);
        }
    };

    const acknowledgePrescription = async (prescriptionId, newStatus) => {
        try {
            await axios.patch(`/api/patient/prescriptions/${prescriptionId}/acknowledge`, {
                status: newStatus
            });
            toast.success(`Prescription marked as ${newStatus}`);
            // Reload prescriptions
            loadPrescriptions(patient.abha_id);
        } catch (error) {
            toast.error('Failed to update prescription status');
        }
    };

    const handleAnalysisComplete = (data) => {
        toast.success('Report analyzed successfully!');
        if (data.medications && data.medications.length > 0) {
            // Optional: Auto-fill the search box with the first found medication
            setMedicine(data.medications[0].medicine);
        }
    };

    const handleCheckSafety = async (e) => {
        e.preventDefault();
        setAnalyzing(true);
        setResult(null);

        try {
            const medicationHistory = patient.medications
                .filter(m => m.status === 'active')
                .map(m => m.name);

            const response = await axios.post('/api/validate', {
                history: medicationHistory,
                new_medicine: medicine
            });

            setResult(response.data);
        } catch (error) {
            toast.error('Analysis failed. Please try again.');
        } finally {
            setAnalyzing(false);
        }
    };

    const fetchFullHistory = async () => {
        setLoadingHistory(true);
        try {
            // Fetch full patient data from ABDM server
            const response = await axios.get(`http://localhost:8080/fhir/Patient?identifier=${patient.abha_id}`);
            setFullHistory(response.data);
            setShowHistoryModal(true);
            toast.success('Medical history loaded');
        } catch (error) {
            toast.error('Failed to load medical history');
            console.error(error);
        } finally {
            setLoadingHistory(false);
        }
    };

    if (!patient) {
        return (
            <div className="min-h-screen bg-gradient-to-br from-primary/5 to-secondary/5 flex items-center justify-center p-4">
                <Card className="max-w-md w-full">
                    <h1 className="text-3xl font-bold text-center mb-6">Patient Login</h1>
                    <form onSubmit={handleLogin} className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium text-slate-700 mb-2">
                                ABHA ID
                            </label>
                            <input
                                type="text"
                                value={abhaId}
                                onChange={(e) => setAbhaId(e.target.value)}
                                placeholder="Enter your ABHA ID (e.g., ABHA001)"
                                className="w-full px-4 py-2 border border-slate-300 rounded-soft focus:ring-2 focus:ring-primary focus:border-transparent"
                                required
                            />
                            <p className="text-sm text-slate-500 mt-1">Try: ABHA001, ABHA002, or ABHA003</p>
                        </div>
                        <Button type="submit" className="w-full" loading={loading}>
                            Login
                        </Button>
                    </form>
                </Card>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-slate-50 py-8">
            <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
                {/* Header */}
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-slate-900">Hello, {patient.name}!</h1>
                    <p className="text-slate-600">ABHA ID: {patient.abha_id}</p>
                </div>

                <div className="grid lg:grid-cols-3 gap-8">
                    {/* Main Section */}
                    <div className="lg:col-span-2 space-y-6">

                        {/* 1. Upload Report (New) */}
                        <UploadReport onAnalysisComplete={handleAnalysisComplete} />

                        {/* 2. Doctor's Prescriptions */}
                        <Card>
                            <h2 className="text-2xl font-bold mb-4">Doctor's Prescriptions</h2>
                            {loadingPrescriptions ? (
                                <div className="text-center py-8">
                                    <LoadingSpinner />
                                    <p className="text-slate-600 mt-2">Loading prescriptions...</p>
                                </div>
                            ) : prescriptions.length > 0 ? (
                                <div className="space-y-4">
                                    {prescriptions.map((prescription, idx) => (
                                        <div key={idx} className="border rounded-soft p-4 bg-slate-50">
                                            <div className="flex justify-between items-start mb-3">
                                                <div>
                                                    <h3 className="font-bold text-lg text-primary">{prescription.medicine}</h3>
                                                    <p className="text-sm text-slate-600">
                                                        {prescription.dosage} • {prescription.frequency} • {prescription.duration}
                                                    </p>
                                                    <p className="text-xs text-slate-500 mt-1">
                                                        Prescribed by {prescription.doctor_name} on {new Date(prescription.prescribed_date).toLocaleDateString()}
                                                    </p>
                                                </div>
                                                <div className="flex flex-col gap-1">
                                                    <span className={`text-xs px-2 py-1 rounded-full ${prescription.validation_status === 'Safe'
                                                        ? 'bg-accent/20 text-accent'
                                                        : 'bg-danger/20 text-danger'
                                                        }`}>
                                                        {prescription.validation_status}
                                                    </span>
                                                    <span className={`text-xs px-2 py-1 rounded-full ${prescription.status === 'pending'
                                                        ? 'bg-blue-100 text-blue-700'
                                                        : prescription.status === 'acknowledged'
                                                            ? 'bg-yellow-100 text-yellow-700'
                                                            : 'bg-green-100 text-green-700'
                                                        }`}>
                                                        {prescription.status.charAt(0).toUpperCase() + prescription.status.slice(1)}
                                                    </span>
                                                </div>
                                            </div>

                                            <div className="bg-white p-3 rounded border border-slate-200 mb-3">
                                                <p className="text-sm font-medium text-slate-700 mb-1">Why your doctor prescribed this:</p>
                                                <p className="text-sm text-slate-600">{prescription.patient_explanation}</p>
                                            </div>

                                            {prescription.status === 'pending' && (
                                                <Button
                                                    size="sm"
                                                    variant="outline"
                                                    onClick={() => acknowledgePrescription(prescription.prescription_id, 'acknowledged')}
                                                >
                                                    I've Read This
                                                </Button>
                                            )}
                                            {prescription.status === 'acknowledged' && (
                                                <Button
                                                    size="sm"
                                                    variant="primary"
                                                    onClick={() => acknowledgePrescription(prescription.prescription_id, 'started')}
                                                >
                                                    Mark as Started
                                                </Button>
                                            )}
                                        </div>
                                    ))}
                                </div>
                            ) : (
                                <div className="text-center py-8 text-slate-500">
                                    <p>No prescriptions from your doctor yet.</p>
                                    <p className="text-sm mt-1">Prescriptions will appear here when your doctor advises new medicines.</p>
                                </div>
                            )}
                        </Card>

                        {/* 3. Medicine Check */}
                        <Card>
                            <h2 className="text-2xl font-bold mb-4">Check Medicine Safety</h2>
                            <form onSubmit={handleCheckSafety} className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-slate-700 mb-2">
                                        Medicine Name
                                    </label>
                                    <div className="relative">
                                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-slate-400" />
                                        <input
                                            type="text"
                                            value={medicine}
                                            onChange={(e) => setMedicine(e.target.value)}
                                            placeholder="Enter medicine name (e.g., Aspirin)"
                                            className="w-full pl-10 pr-4 py-3 border border-slate-300 rounded-soft focus:ring-2 focus:ring-primary focus:border-transparent text-lg"
                                            required
                                        />
                                    </div>
                                </div>
                                <Button type="submit" size="lg" className="w-full" loading={analyzing}>
                                    Check Safety
                                </Button>
                            </form>
                        </Card>

                        {/* Result Card */}
                        {analyzing && (
                            <Card className="text-center py-12">
                                <LoadingSpinner size="lg" />
                                <p className="mt-4 text-slate-600">Analyzing medication safety...</p>
                            </Card>
                        )}

                        {result && !analyzing && (
                            <motion.div
                                initial={{ opacity: 0, scale: 0.95 }}
                                animate={{ opacity: 1, scale: 1 }}
                                transition={{ duration: 0.3 }}
                            >
                                {result.status === 'Safe' ? (
                                    <Card variant="default" className="border-4 border-accent">
                                        <div className="text-center py-8">
                                            <motion.div
                                                initial={{ scale: 0 }}
                                                animate={{ scale: 1 }}
                                                transition={{ type: "spring", duration: 0.5 }}
                                            >
                                                <CheckCircle2 className="h-24 w-24 text-accent mx-auto mb-4" />
                                            </motion.div>
                                            <h3 className="text-3xl font-bold text-accent mb-4">✓ This medicine is safe for you</h3>
                                            <p className="text-lg text-slate-700 mb-4">{result.patient_explanation}</p>
                                            <div className="inline-block bg-accent/10 px-4 py-2 rounded-full">
                                                <span className="text-sm font-medium text-accent">Confidence: {(result.confidence * 100).toFixed(0)}%</span>
                                            </div>
                                        </div>
                                    </Card>
                                ) : (
                                    <Card variant="default" className="border-4 border-danger">
                                        <div className="text-center py-8">
                                            <motion.div
                                                initial={{ scale: 0 }}
                                                animate={{ scale: 1, rotate: [0, -10, 10, -10, 0] }}
                                                transition={{ duration: 0.5 }}
                                            >
                                                <AlertTriangle className="h-24 w-24 text-danger mx-auto mb-4" />
                                            </motion.div>
                                            <h3 className="text-3xl font-bold text-danger mb-4">⚠ Caution: Potential Interaction Detected</h3>
                                            <p className="text-lg text-slate-700 mb-6">{result.patient_explanation}</p>
                                            <div className="bg-danger/10 p-4 rounded-soft mb-4">
                                                <p className="font-semibold text-danger">⚠️ Please consult your doctor before taking this medicine</p>
                                            </div>
                                            <div className="inline-block bg-danger/10 px-4 py-2 rounded-full">
                                                <span className="text-sm font-medium text-danger">Risk Level: {result.risk_level}</span>
                                            </div>
                                        </div>
                                    </Card>
                                )}
                            </motion.div>
                        )}
                    </div>

                    {/* Sidebar */}
                    <div className="space-y-6">
                        {/* Current Medications */}
                        <Card>
                            <h3 className="text-xl font-bold mb-4 flex items-center">
                                <Pill className="h-5 w-5 mr-2 text-primary" />
                                Current Medications
                            </h3>
                            <div className="space-y-3">
                                {patient.medications.filter(m => m.status === 'active').map((med, index) => (
                                    <div key={index} className="p-3 bg-slate-50 rounded-soft">
                                        <div className="font-semibold text-slate-900">{med.name}</div>
                                        <div className="text-sm text-slate-600">{med.dosage}</div>
                                        <div className="text-xs text-slate-500 mt-1 flex items-center">
                                            <Calendar className="h-3 w-3 mr-1" />
                                            Since {med.start_date}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </Card>

                        {/* Consent Management */}
                        <ConsentManagement patientId={patient.abha_id} />

                        {/* Quick Actions */}
                        <Card>
                            <h3 className="text-xl font-bold mb-4">Quick Actions</h3>
                            <div className="space-y-2">
                                <Button
                                    variant="outline"
                                    className="w-full justify-start"
                                    onClick={fetchFullHistory}
                                    loading={loadingHistory}
                                >
                                    View Full History
                                </Button>
                                <Button variant="outline" className="w-full justify-start">
                                    Download Health Report
                                </Button>
                                <Button
                                    variant="ghost"
                                    className="w-full justify-start text-danger"
                                    onClick={() => {
                                        setPatient(null);
                                        setAbhaId('');
                                        toast.success('Logged out');
                                    }}
                                >
                                    Logout
                                </Button>
                            </div>
                        </Card>
                    </div>
                </div>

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
