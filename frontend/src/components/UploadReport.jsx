import React, { useState } from 'react';

const UploadReport = ({ onAnalysisComplete, abhaId }) => {
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [loading, setLoading] = useState(false);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);
    const [analysis, setAnalysis] = useState(null);
    const [saveStatus, setSaveStatus] = useState(null);

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            setFile(selectedFile);
            setPreview(URL.createObjectURL(selectedFile));
            setAnalysis(null);
            setError(null);
            setSaveStatus(null);
        }
    };

    const handleUpload = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('abha_id', abhaId);  // Send patient ID

        try {
            const response = await fetch('http://localhost:5002/api/upload-report', {
                method: 'POST',
                body: formData,
            });

            const data = await response.json();

            if (response.ok) {
                setAnalysis({
                    ...data.data,
                    explanation: data.explanation,  // Patient-friendly explanation
                    report_id: data.report_id
                });
                if (onAnalysisComplete) {
                    onAnalysisComplete(data.data);
                }
            } else {
                setError(data.error || 'Failed to analyze report');
            }
        } catch (err) {
            setError('Error connecting to server. Is backend running?');
        } finally {
            setLoading(false);
        }
    };

    const handleSaveToProfile = async () => {
        if (!analysis || !analysis.medications || !abhaId) return;

        setSaving(true);
        try {
            const response = await fetch('http://localhost:5002/api/save-medications', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    abha_id: abhaId,
                    medications: analysis.medications
                })
            });

            const result = await response.json();

            if (response.ok) {
                setSaveStatus({ success: true, count: result.saved });
            } else {
                setSaveStatus({ success: false, error: result.error });
            }
        } catch (err) {
            setSaveStatus({ success: false, error: "Connection failed" });
        } finally {
            setSaving(false);
        }
    };

    return (
        <div className="bg-white p-6 rounded-lg shadow-md mb-6 border border-gray-100">
            <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
                <span>📄</span> Upload Medical Report
            </h3>

            <div className="flex flex-col md:flex-row gap-6">
                {/* Upload Section */}
                <div className="flex-1">
                    <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-blue-500 transition-colors">
                        <input
                            type="file"
                            accept="image/*,.pdf"
                            onChange={handleFileChange}
                            className="hidden"
                            id="report-upload"
                        />
                        <label
                            htmlFor="report-upload"
                            className="cursor-pointer flex flex-col items-center gap-2"
                        >
                            {preview ? (
                                <img
                                    src={preview}
                                    alt="Preview"
                                    className="max-h-48 rounded shadow-sm object-contain"
                                />
                            ) : (
                                <div className="text-gray-400">
                                    <span className="text-4xl block mb-2">📷</span>
                                    <span className="text-sm">Click to upload prescription or report</span>
                                </div>
                            )}
                        </label>
                    </div>

                    {file && !analysis && (
                        <button
                            onClick={handleUpload}
                            disabled={loading}
                            className={`mt-4 w-full py-2 px-4 rounded-lg font-medium text-white transition-all
                                ${loading
                                    ? 'bg-gray-400 cursor-not-allowed'
                                    : 'bg-blue-600 hover:bg-blue-700 shadow-md hover:shadow-lg'
                                }`}
                        >
                            {loading ? '🔍 AI Analyzing...' : '🚀 Analyze with AI'}
                        </button>
                    )}

                    {error && (
                        <div className="mt-3 p-3 bg-red-50 text-red-700 rounded-md text-sm border border-red-100">
                            ❌ {error}
                        </div>
                    )}
                </div>

                {/* Results Section */}
                {analysis && (
                    <div className="flex-1 bg-blue-50 p-5 rounded-lg border border-blue-100 animate-fade-in flex flex-col justify-between">
                        <div>
                            <h4 className="font-semibold text-blue-900 mb-3 border-b border-blue-200 pb-2">
                                🤖 AI Extracted Data
                            </h4>

                            <div className="space-y-3 text-sm">
                                <p><strong className="text-gray-700">Patient:</strong> {analysis.patient_name}</p>
                                <p><strong className="text-gray-700">Doctor:</strong> {analysis.doctor_name}</p>

                                {analysis.diagnosis && (
                                    <div className="bg-white p-2 rounded border border-blue-100">
                                        <strong>Diagnosis:</strong> {analysis.diagnosis}
                                    </div>
                                )}

                                {analysis.medications && analysis.medications.length > 0 && (
                                    <div>
                                        <strong className="block mb-1 text-gray-700">Medications Found ({analysis.medications.length}):</strong>
                                        <ul className="space-y-1 max-h-40 overflow-y-auto">
                                            {analysis.medications.map((med, idx) => (
                                                <li key={idx} className="bg-white p-2 rounded border border-blue-100 flex justify-between">
                                                    <span className="font-medium text-blue-800">{med.medicine}</span>
                                                    <span className="text-gray-500 text-xs">{med.dosage}</span>
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                )}

                                {analysis.explanation && (
                                    <div className="mt-3 bg-green-50 p-3 rounded border border-green-200">
                                        <strong className="block mb-1 text-green-800">📝 What this means:</strong>
                                        <p className="text-sm text-gray-700 italic">{analysis.explanation}</p>
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Save Section */}
                        <div className="mt-4 pt-3 border-t border-blue-200">
                            {saveStatus ? (
                                saveStatus.success ? (
                                    <div className="text-green-700 font-medium text-center bg-green-100 p-2 rounded">
                                        ✅ Saved {saveStatus.count} meds to history!
                                    </div>
                                ) : (
                                    <div className="text-red-700 font-medium text-center bg-red-100 p-2 rounded">
                                        ❌ Save failed: {saveStatus.error}
                                    </div>
                                )
                            ) : (
                                <button
                                    onClick={handleSaveToProfile}
                                    disabled={saving || !abhaId}
                                    className={`w-full py-2 px-4 rounded-lg font-medium text-white transition-all flex items-center justify-center gap-2
                                ${saving
                                            ? 'bg-green-400'
                                            : 'bg-green-600 hover:bg-green-700 shadow-sm'
                                        }`}
                                >
                                    {saving ? '💾 Saving...' : '💾 Save to My Profile'}
                                </button>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default UploadReport;
