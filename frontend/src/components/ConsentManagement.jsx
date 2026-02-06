import { useState, useEffect } from 'react';
import { Users, UserPlus, UserMinus, Shield, CheckCircle2 } from 'lucide-react';
import axios from 'axios';
import toast from 'react-hot-toast';
import Button from './Button';
import Card from './Card';

export default function ConsentManagement({ patientId }) {
    const [consents, setConsents] = useState([]);
    const [loading, setLoading] = useState(false);
    const [showGrantForm, setShowGrantForm] = useState(false);
    const [doctorId, setDoctorId] = useState('');
    const [doctorName, setDoctorName] = useState('');
    const [granting, setGranting] = useState(false);

    useEffect(() => {
        if (patientId) {
            loadConsents();
        }
    }, [patientId]);

    const loadConsents = async () => {
        setLoading(true);
        try {
            const response = await axios.get(`/api/patient/${patientId}/consents`);
            setConsents(response.data.consents || []);
        } catch (error) {
            console.error('Failed to load consents:', error);
            setConsents([]);
        } finally {
            setLoading(false);
        }
    };

    const handleGrantConsent = async (e) => {
        e.preventDefault();
        setGranting(true);

        try {
            await axios.post('/api/consent/grant', {
                patient_id: patientId,
                doctor_id: doctorId,
                doctor_name: doctorName
            });

            toast.success(`Access granted to ${doctorName}`);
            setDoctorId('');
            setDoctorName('');
            setShowGrantForm(false);
            loadConsents();
        } catch (error) {
            toast.error('Failed to grant consent');
        } finally {
            setGranting(false);
        }
    };

    const handleRevokeConsent = async (doctor_id, doctor_name) => {
        if (!confirm(`Revoke access for ${doctor_name}?`)) return;

        try {
            await axios.post('/api/consent/revoke', {
                patient_id: patientId,
                doctor_id: doctor_id
            });

            toast.success(`Access revoked for ${doctor_name}`);
            loadConsents();
        } catch (error) {
            toast.error('Failed to revoke consent');
        }
    };

    return (
        <Card>
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold flex items-center">
                    <Shield className="h-5 w-5 mr-2 text-primary" />
                    Manage Doctor Access
                </h3>
                <Button
                    size="sm"
                    variant={showGrantForm ? 'ghost' : 'primary'}
                    onClick={() => setShowGrantForm(!showGrantForm)}
                >
                    {showGrantForm ? 'Cancel' : '+ Grant Access'}
                </Button>
            </div>

            {/* Grant Consent Form */}
            {showGrantForm && (
                <form onSubmit={handleGrantConsent} className="mb-4 p-4 bg-primary/5 rounded-lg border border-primary/20">
                    <h4 className="font-semibold mb-3 text-primary">Grant Access to Doctor</h4>
                    <div className="space-y-3">
                        <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">
                                Doctor ID
                            </label>
                            <input
                                type="text"
                                value={doctorId}
                                onChange={(e) => setDoctorId(e.target.value)}
                                placeholder="e.g., DR001"
                                className="w-full px-3 py-2 border border-slate-300 rounded-soft focus:ring-2 focus:ring-primary focus:border-transparent"
                                required
                            />
                        </div>
                        <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">
                                Doctor Name
                            </label>
                            <input
                                type="text"
                                value={doctorName}
                                onChange={(e) => setDoctorName(e.target.value)}
                                placeholder="e.g., Dr. Smith"
                                className="w-full px-3 py-2 border border-slate-300 rounded-soft focus:ring-2 focus:ring-primary focus:border-transparent"
                                required
                            />
                        </div>
                        <Button type="submit" className="w-full" loading={granting}>
                            <UserPlus className="h-4 w-4 mr-2" />
                            Grant Access
                        </Button>
                    </div>
                </form>
            )}

            {/* Consents List */}
            <div>
                <p className="text-sm text-slate-600 mb-3">
                    Doctors with access to your full medical history:
                </p>

                {loading ? (
                    <div className="text-center py-4 text-slate-500">
                        <p>Loading...</p>
                    </div>
                ) : consents.length > 0 ? (
                    <div className="space-y-2">
                        {consents.map((consent, idx) => (
                            <div
                                key={idx}
                                className="flex items-center justify-between p-3 bg-green-50 border border-green-200 rounded-lg"
                            >
                                <div className="flex items-center">
                                    <CheckCircle2 className="h-5 w-5 text-green-600 mr-3" />
                                    <div>
                                        <div className="font-semibold text-slate-900">
                                            {consent.doctor_name}
                                        </div>
                                        <div className="text-xs text-slate-600">
                                            ID: {consent.doctor_id}
                                        </div>
                                        <div className="text-xs text-green-700">
                                            Granted: {new Date(consent.granted_date).toLocaleDateString()}
                                        </div>
                                    </div>
                                </div>
                                <Button
                                    size="sm"
                                    variant="ghost"
                                    className="text-danger hover:bg-danger/10"
                                    onClick={() => handleRevokeConsent(consent.doctor_id, consent.doctor_name)}
                                >
                                    <UserMinus className="h-4 w-4 mr-1" />
                                    Revoke
                                </Button>
                            </div>
                        ))}
                    </div>
                ) : (
                    <div className="text-center py-6 text-slate-500 bg-slate-50 rounded-lg">
                        <Users className="h-12 w-12 mx-auto mb-2 text-slate-300" />
                        <p className="text-sm">No doctors have access yet</p>
                        <p className="text-xs mt-1">Click "Grant Access" to allow a doctor to view your full medical history</p>
                    </div>
                )}
            </div>

            <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
                <p className="text-xs text-blue-800">
                    <strong>Privacy Notice:</strong> Only doctors you grant access to can view your complete medical history.
                    You can revoke access at any time.
                </p>
            </div>
        </Card>
    );
}
