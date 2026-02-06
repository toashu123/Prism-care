import { AlertCircle, AlertTriangle, XCircle, Shield } from 'lucide-react';

export default function SafetyAlerts({ alerts = [] }) {
    if (!alerts || alerts.length === 0) {
        return (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 flex items-center gap-3">
                <Shield className="text-green-600" size={24} />
                <div>
                    <h3 className="font-semibold text-green-900">All Safety Checks Passed</h3>
                    <p className="text-sm text-green-700">No interactions detected across all 4 safety layers.</p>
                </div>
            </div>
        );
    }

    const getRiskColor = (level) => {
        switch (level?.toLowerCase()) {
            case 'critical':
            case 'severe':
                return 'red';
            case 'high':
                return 'orange';
            case 'moderate':
                return 'yellow';
            default:
                return 'blue';
        }
    };

    const getRiskIcon = (level) => {
        switch (level?.toLowerCase()) {
            case 'critical':
            case 'severe':
                return <XCircle size={24} />;
            case 'high':
                return <AlertTriangle size={24} />;
            default:
                return <AlertCircle size={24} />;
        }
    };

    return (
        <div className="space-y-3">
            <div className="flex items-center gap-2 mb-4">
                <AlertTriangle className="text-red-600" size={24} />
                <h3 className="text-lg font-bold text-gray-900">
                    Safety Alerts ({alerts.length})
                </h3>
            </div>

            {alerts.map((alert, index) => {
                const color = getRiskColor(alert.risk_level);
                const bgColor = `bg-${color}-50`;
                const borderColor = `border-${color}-300`;
                const textColor = `text-${color}-900`;
                const iconColor = `text-${color}-600`;

                return (
                    <div
                        key={index}
                        className={`${bgColor} border ${borderColor} rounded-lg p-4 shadow-sm`}
                    >
                        <div className="flex items-start gap-3">
                            <div className={iconColor}>
                                {getRiskIcon(alert.risk_level)}
                            </div>
                            <div className="flex-1">
                                <div className="flex items-center justify-between mb-2">
                                    <span className={`text-xs font-semibold ${textColor} uppercase tracking-wide`}>
                                        {alert.type}
                                    </span>
                                    <span className={`text-xs font-bold ${textColor} px-2 py-1 bg-white rounded`}>
                                        {alert.risk_level}
                                    </span>
                                </div>
                                <h4 className={`font-semibold ${textColor} mb-1`}>
                                    {alert.alert}
                                </h4>
                                <p className="text-sm text-gray-700 mb-2">
                                    <span className="font-medium">Mechanism:</span> {alert.mechanism}
                                </p>
                                <p className="text-sm text-gray-600 italic">
                                    {alert.recommendation}
                                </p>
                            </div>
                        </div>
                    </div>
                );
            })}
        </div>
    );
}
