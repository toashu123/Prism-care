import { X, AlertCircle, Activity, FileText, Heart, Users, Dumbbell, Calendar } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export default function MedicalHistoryModal({ isOpen, onClose, patient, fullHistory }) {
    if (!isOpen) return null;

    return (
        <AnimatePresence>
            <div className="fixed inset-0 z-50 overflow-y-auto">
                {/* Backdrop */}
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="fixed inset-0 bg-black/50 backdrop-blur-sm"
                    onClick={onClose}
                />

                {/* Modal */}
                <div className="flex min-h-full items-center justify-center p-4">
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.95 }}
                        className="relative bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden"
                    >
                        {/* Header */}
                        <div className="sticky top-0 bg-gradient-to-r from-primary to-secondary text-white p-6 flex justify-between items-center">
                            <div>
                                <h2 className="text-2xl font-bold">{patient?.name || 'Patient'}'s Medical History</h2>
                                <p className="text-white/80 text-sm">ABHA ID: {patient?.abha_id || patient?.id}</p>
                            </div>
                            <button
                                onClick={onClose}
                                className="p-2 hover:bg-white/20 rounded-full transition-colors"
                            >
                                <X className="h-6 w-6" />
                            </button>
                        </div>

                        {/* Content */}
                        <div className="p-6 overflow-y-auto max-h-[calc(90vh-100px)]">
                            {fullHistory ? (
                                <div className="space-y-6">
                                    {/* Chronic Conditions */}
                                    {fullHistory.chronic_conditions && fullHistory.chronic_conditions.length > 0 && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-danger">
                                                <AlertCircle className="h-5 w-5 mr-2" />
                                                Chronic Conditions
                                            </h3>
                                            <div className="grid md:grid-cols-2 gap-3">
                                                {fullHistory.chronic_conditions.map((condition, idx) => (
                                                    <div key={idx} className="border rounded-lg p-4 bg-red-50 border-red-200">
                                                        <div className="font-bold text-lg text-red-900">{condition.condition}</div>
                                                        <div className="text-sm text-red-700 mt-1">
                                                            Diagnosed: {new Date(condition.diagnosed_date).toLocaleDateString()}
                                                        </div>
                                                        <div className="flex gap-2 mt-2">
                                                            <span className={`text-xs px-2 py-1 rounded-full ${condition.severity === 'Severe' ? 'bg-red-200 text-red-800' :
                                                                    condition.severity === 'Moderate' ? 'bg-orange-200 text-orange-800' :
                                                                        'bg-yellow-200 text-yellow-800'
                                                                }`}>
                                                                {condition.severity}
                                                            </span>
                                                            <span className={`text-xs px-2 py-1 rounded-full ${condition.controlled ? 'bg-green-200 text-green-800' : 'bg-red-200 text-red-800'
                                                                }`}>
                                                                {condition.controlled ? 'Controlled' : 'Uncontrolled'}
                                                            </span>
                                                            {condition.icd_code && (
                                                                <span className="text-xs px-2 py-1 rounded-full bg-gray-200 text-gray-700">
                                                                    ICD: {condition.icd_code}
                                                                </span>
                                                            )}
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        </section>
                                    )}

                                    {/* Allergies */}
                                    {fullHistory.allergies && fullHistory.allergies.length > 0 && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-orange-600">
                                                <AlertCircle className="h-5 w-5 mr-2" />
                                                Allergies
                                            </h3>
                                            <div className="grid md:grid-cols-2 gap-3">
                                                {fullHistory.allergies.map((allergy, idx) => (
                                                    <div key={idx} className="border rounded-lg p-3 bg-orange-50 border-orange-200">
                                                        <div className="font-bold text-orange-900">{allergy.allergen}</div>
                                                        <div className="text-sm text-orange-700">{allergy.reaction}</div>
                                                        <span className={`text-xs px-2 py-1 rounded-full inline-block mt-2 ${allergy.severity === 'Severe' ? 'bg-red-200 text-red-800' :
                                                                allergy.severity === 'Moderate' ? 'bg-orange-200 text-orange-800' :
                                                                    'bg-yellow-200 text-yellow-800'
                                                            }`}>
                                                            {allergy.severity} Severity
                                                        </span>
                                                    </div>
                                                ))}
                                            </div>
                                        </section>
                                    )}

                                    {/* Hospital History */}
                                    {fullHistory.hospital_history && fullHistory.hospital_history.length > 0 && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-blue-600">
                                                <FileText className="h-5 w-5 mr-2" />
                                                Hospital Visit History
                                            </h3>
                                            <div className="space-y-3">
                                                {fullHistory.hospital_history.map((visit, idx) => (
                                                    <div key={idx} className="border rounded-lg p-4 bg-blue-50 border-blue-200">
                                                        <div className="flex justify-between items-start mb-2">
                                                            <div>
                                                                <div className="font-bold text-blue-900">{visit.hospital}</div>
                                                                <div className="text-sm text-blue-700">{visit.doctor}</div>
                                                            </div>
                                                            <div className="text-sm text-blue-600">
                                                                {new Date(visit.visit_date).toLocaleDateString()}
                                                            </div>
                                                        </div>
                                                        <div className="text-sm mt-2">
                                                            <div className="font-semibold text-gray-700">Diagnosis:</div>
                                                            <div className="text-gray-600">{visit.diagnosis}</div>
                                                        </div>
                                                        <div className="text-sm mt-2">
                                                            <div className="font-semibold text-gray-700">Treatment:</div>
                                                            <div className="text-gray-600">{visit.treatment}</div>
                                                        </div>
                                                        {visit.medications_prescribed && visit.medications_prescribed.length > 0 && (
                                                            <div className="text-sm mt-2">
                                                                <div className="font-semibold text-gray-700">Medications Prescribed:</div>
                                                                <div className="flex flex-wrap gap-1 mt-1">
                                                                    {visit.medications_prescribed.map((med, medIdx) => (
                                                                        <span key={medIdx} className="text-xs px-2 py-1 bg-blue-100 text-blue-800 rounded-full">
                                                                            {med}
                                                                        </span>
                                                                    ))}
                                                                </div>
                                                            </div>
                                                        )}
                                                        {visit.discharge_summary && (
                                                            <div className="text-sm mt-2 p-2 bg-white rounded border border-blue-200">
                                                                <div className="font-semibold text-gray-700">Summary:</div>
                                                                <div className="text-gray-600">{visit.discharge_summary}</div>
                                                            </div>
                                                        )}
                                                    </div>
                                                ))}
                                            </div>
                                        </section>
                                    )}

                                    {/* Lab Tests */}
                                    {fullHistory.lab_tests && fullHistory.lab_tests.length > 0 && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-purple-600">
                                                <Activity className="h-5 w-5 mr-2" />
                                                Lab Test Results
                                            </h3>
                                            <div className="space-y-3">
                                                {fullHistory.lab_tests.map((labTest, idx) => (
                                                    <div key={idx} className="border rounded-lg p-4 bg-purple-50 border-purple-200">
                                                        <div className="flex justify-between items-center mb-3">
                                                            <div className="font-bold text-purple-900">
                                                                {new Date(labTest.test_date).toLocaleDateString()}
                                                            </div>
                                                            <div className="text-sm text-purple-700">{labTest.hospital}</div>
                                                        </div>
                                                        <div className="grid md:grid-cols-2 gap-2">
                                                            {Object.entries(labTest.tests).map(([testName, testData]) => (
                                                                <div key={testName} className="p-2 bg-white rounded border border-purple-200">
                                                                    <div className="text-sm font-semibold text-gray-700">{testName}</div>
                                                                    <div className="text-sm text-gray-600">
                                                                        {typeof testData === 'object' ? (
                                                                            <>
                                                                                <div className="font-bold">{testData.value}</div>
                                                                                <div className="text-xs text-gray-500">Normal: {testData.normal_range}</div>
                                                                                <span className={`text-xs px-2 py-0.5 rounded-full inline-block mt-1 ${testData.status === 'Normal' ? 'bg-green-100 text-green-800' :
                                                                                        testData.status === 'High' || testData.status === 'Low' ? 'bg-red-100 text-red-800' :
                                                                                            'bg-yellow-100 text-yellow-800'
                                                                                    }`}>
                                                                                    {testData.status}
                                                                                </span>
                                                                            </>
                                                                        ) : (
                                                                            testData
                                                                        )}
                                                                    </div>
                                                                </div>
                                                            ))}
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        </section>
                                    )}

                                    {/* Family History */}
                                    {fullHistory.family_history && fullHistory.family_history.length > 0 && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-green-600">
                                                <Users className="h-5 w-5 mr-2" />
                                                Family History
                                            </h3>
                                            <div className="border rounded-lg p-4 bg-green-50 border-green-200">
                                                <ul className="space-y-2">
                                                    {fullHistory.family_history.map((history, idx) => (
                                                        <li key={idx} className="flex items-start">
                                                            <Heart className="h-4 w-4 mr-2 mt-0.5 text-green-600 flex-shrink-0" />
                                                            <span className="text-gray-700">{history}</span>
                                                        </li>
                                                    ))}
                                                </ul>
                                            </div>
                                        </section>
                                    )}

                                    {/* Lifestyle */}
                                    {fullHistory.lifestyle && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-indigo-600">
                                                <Dumbbell className="h-5 w-5 mr-2" />
                                                Lifestyle
                                            </h3>
                                            <div className="grid md:grid-cols-2 gap-3">
                                                {Object.entries(fullHistory.lifestyle).map(([key, value]) => (
                                                    <div key={key} className="border rounded-lg p-3 bg-indigo-50 border-indigo-200">
                                                        <div className="text-sm font-semibold text-indigo-900 capitalize">
                                                            {key.replace('_', ' ')}
                                                        </div>
                                                        <div className="text-sm text-indigo-700">{value}</div>
                                                    </div>
                                                ))}
                                            </div>
                                        </section>
                                    )}

                                    {/* Vital Signs */}
                                    {fullHistory.vital_signs_history && fullHistory.vital_signs_history.length > 0 && (
                                        <section>
                                            <h3 className="text-xl font-bold mb-3 flex items-center text-pink-600">
                                                <Activity className="h-5 w-5 mr-2" />
                                                Recent Vital Signs
                                            </h3>
                                            {fullHistory.vital_signs_history.map((vitals, idx) => (
                                                <div key={idx} className="border rounded-lg p-4 bg-pink-50 border-pink-200">
                                                    <div className="text-sm text-pink-700 mb-2">
                                                        {new Date(vitals.date).toLocaleDateString()}
                                                    </div>
                                                    <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                                                        {Object.entries(vitals).filter(([key]) => key !== 'date').map(([key, value]) => (
                                                            <div key={key} className="text-center p-2 bg-white rounded">
                                                                <div className="text-xs text-gray-500 capitalize">{key.replace('_', ' ')}</div>
                                                                <div className="font-bold text-gray-900">{value}</div>
                                                            </div>
                                                        ))}
                                                    </div>
                                                </div>
                                            ))}
                                        </section>
                                    )}
                                </div>
                            ) : (
                                <div className="text-center py-12 text-gray-500">
                                    <FileText className="h-16 w-16 mx-auto mb-4 text-gray-300" />
                                    <p>No comprehensive medical history available</p>
                                    <p className="text-sm mt-2">Only current medications are shown</p>
                                </div>
                            )}
                        </div>
                    </motion.div>
                </div>
            </div>
        </AnimatePresence>
    );
}
