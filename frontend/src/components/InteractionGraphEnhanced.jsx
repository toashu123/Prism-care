import { useEffect, useRef, useState } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import { X, ZoomIn, ZoomOut, Maximize2, AlertTriangle, Info } from 'lucide-react';

export default function InteractionGraphEnhanced({ drug, patientProfile, onClose }) {
    const graphRef = useRef();
    const [graphData, setGraphData] = useState({ nodes: [], links: [] });
    const [loading, setLoading] = useState(true);
    const [highlightNodes, setHighlightNodes] = useState(new Set());
    const [highlightLinks, setHighlightLinks] = useState(new Set());
    const [hoverNode, setHoverNode] = useState(null);

    useEffect(() => {
        fetchGraphData();
    }, [drug, patientProfile]);

    const fetchGraphData = async () => {
        setLoading(true);
        try {
            const response = await fetch(`/api/safety/graph?drug=${drug}&patient_id=${patientProfile?.abha_id || ''}`);
            const data = await response.json();

            // Enhance nodes with patient-specific flags
            const enhancedNodes = data.nodes.map(node => ({
                ...node,
                isPatientSpecific: isNodePatientRelevant(node, patientProfile)
            }));

            // Enhance links with patient-specific flags
            const enhancedLinks = data.links.map(link => ({
                ...link,
                isPatientSpecific: isLinkPatientRelevant(link, patientProfile, data.nodes)
            }));

            setGraphData({
                nodes: enhancedNodes,
                links: enhancedLinks
            });
        } catch (error) {
            console.error('Failed to load graph:', error);
        } finally {
            setLoading(false);
        }
    };

    const isNodePatientRelevant = (node, profile) => {
        if (!profile) return false;

        const nodeId = node.id.toLowerCase();

        // Check if it's a current medication
        const currentMeds = profile.current_meds || [];
        if (currentMeds.some(med => med.toLowerCase().includes(nodeId) || nodeId.includes(med.toLowerCase()))) {
            return true;
        }

        // Check if it's a patient condition
        const conditions = profile.conditions || [];
        if (conditions.some(cond => cond.toLowerCase().includes(nodeId) || nodeId.includes(cond.toLowerCase()))) {
            return true;
        }

        // Check if it's a patient allergy
        const allergies = profile.allergies || [];
        if (allergies.some(allergy => allergy.toLowerCase().includes(nodeId) || nodeId.includes(allergy.toLowerCase()))) {
            return true;
        }

        return false;
    };

    const isLinkPatientRelevant = (link, profile, nodes) => {
        const sourceNode = nodes.find(n => n.id === link.source);
        const targetNode = nodes.find(n => n.id === link.target);

        return isNodePatientRelevant(sourceNode, profile) || isNodePatientRelevant(targetNode, profile);
    };

    const getNodeColor = (node) => {
        const nodeType = node.type?.toLowerCase();

        // If patient-specific, use brighter colors
        if (node.isPatientSpecific) {
            switch (nodeType) {
                case 'drug':
                    return '#1d4ed8'; // Darker blue
                case 'disease':
                    return '#dc2626'; // Darker red
                case 'allergy':
                    return '#ea580c'; // Darker orange
                default:
                    return '#374151'; // Dark gray
            }
        }

        // General knowledge base - lighter colors
        switch (nodeType) {
            case 'drug':
                return '#93c5fd'; // Light blue
            case 'enzyme':
                return '#c4b5fd'; // Light purple
            case 'food':
                return '#fde047'; // Light yellow
            case 'disease':
                return '#fca5a5'; // Light red
            case 'allergy':
                return '#fdba74'; // Light orange
            default:
                return '#d1d5db'; // Light gray
        }
    };

    const getLinkColor = (link) => {
        // Patient-specific links in bold colors
        if (link.isPatientSpecific) {
            const riskLevel = link.risk_level?.toLowerCase();
            switch (riskLevel) {
                case 'critical':
                case 'severe':
                    return '#dc2626'; // Bold red
                case 'high':
                    return '#ea580c'; // Bold orange
                case 'moderate':
                    return '#ca8a04'; // Bold yellow
                default:
                    return '#6b7280'; // Gray
            }
        }

        // General knowledge base - lighter colors
        const riskLevel = link.risk_level?.toLowerCase();
        switch (riskLevel) {
            case 'critical':
            case 'severe':
                return '#fca5a5'; // Light red
            case 'high':
                return '#fdba74'; // Light orange
            case 'moderate':
                return '#fde047'; // Light yellow
            default:
                return '#d1d5db'; // Light gray
        }
    };

    const getLinkWidth = (link) => {
        if (link.isPatientSpecific) {
            const riskLevel = link.risk_level?.toLowerCase();
            switch (riskLevel) {
                case 'critical':
                case 'severe':
                    return 4;
                case 'high':
                    return 3;
                case 'moderate':
                    return 2.5;
                default:
                    return 1.5;
            }
        }
        return 1;
    };

    const handleNodeHover = (node) => {
        setHoverNode(node);
        if (node) {
            const neighbors = new Set();
            const links = new Set();

            graphData.links.forEach(link => {
                if (link.source.id === node.id || link.target.id === node.id) {
                    neighbors.add(link.source.id);
                    neighbors.add(link.target.id);
                    links.add(link);
                }
            });

            setHighlightNodes(neighbors);
            setHighlightLinks(links);
        } else {
            setHighlightNodes(new Set());
            setHighlightLinks(new Set());
        }
    };

    const handleZoomIn = () => {
        if (graphRef.current) {
            graphRef.current.zoom(graphRef.current.zoom() * 1.2);
        }
    };

    const handleZoomOut = () => {
        if (graphRef.current) {
            graphRef.current.zoom(graphRef.current.zoom() / 1.2);
        }
    };

    const handleFitView = () => {
        if (graphRef.current) {
            graphRef.current.zoomToFit(400);
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg shadow-2xl w-[95vw] h-[95vh] flex flex-col">
                {/* Header */}
                <div className="flex items-center justify-between p-4 border-b bg-gradient-to-r from-blue-50 to-purple-50">
                    <div>
                        <h2 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
                            <AlertTriangle className="text-orange-600" size={28} />
                            Drug Interaction Network: {drug}
                        </h2>
                        <p className="text-sm text-gray-600 mt-1">
                            Interactive visualization showing all potential interactions
                        </p>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                    >
                        <X size={24} />
                    </button>
                </div>

                {/* Graph Container */}
                <div className="flex-1 relative bg-gray-50">
                    {loading ? (
                        <div className="absolute inset-0 flex items-center justify-center">
                            <div className="text-center">
                                <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 mx-auto mb-4"></div>
                                <p className="text-gray-600">Loading interaction network...</p>
                            </div>
                        </div>
                    ) : (
                        <>
                            <ForceGraph2D
                                ref={graphRef}
                                graphData={graphData}
                                nodeLabel={(node) => `${node.id}\n${node.type}\n${node.description || ''}`}
                                nodeCanvasObject={(node, ctx, globalScale) => {
                                    const label = node.id;
                                    const fontSize = 14 / globalScale;
                                    ctx.font = `${fontSize}px Sans-Serif`;

                                    // Draw node circle
                                    const baseSize = node.isPatientSpecific ? 8 : 5;
                                    const nodeSize = highlightNodes.has(node.id) ? baseSize * 1.3 : baseSize;

                                    ctx.fillStyle = getNodeColor(node);
                                    ctx.beginPath();
                                    ctx.arc(node.x, node.y, nodeSize, 0, 2 * Math.PI, false);
                                    ctx.fill();

                                    // Add stroke for patient-specific or highlighted nodes
                                    if (node.isPatientSpecific || highlightNodes.has(node.id)) {
                                        ctx.strokeStyle = node.isPatientSpecific ? '#fbbf24' : '#fff';
                                        ctx.lineWidth = node.isPatientSpecific ? 3 : 2;
                                        ctx.stroke();
                                    }

                                    // Draw label
                                    ctx.textAlign = 'center';
                                    ctx.textBaseline = 'middle';
                                    ctx.fillStyle = '#1f2937';
                                    ctx.font = `bold ${fontSize}px Sans-Serif`;

                                    // Add background to label
                                    const textWidth = ctx.measureText(label).width;
                                    ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
                                    ctx.fillRect(
                                        node.x - textWidth / 2 - 2,
                                        node.y + nodeSize + 2,
                                        textWidth + 4,
                                        fontSize + 2
                                    );

                                    ctx.fillStyle = '#1f2937';
                                    ctx.fillText(label, node.x, node.y + nodeSize + fontSize / 2 + 4);
                                }}
                                linkLabel={(link) => {
                                    const relation = link.relation?.replace(/_/g, ' ').toUpperCase() || '';
                                    const risk = link.risk_level || '';
                                    const patientFlag = link.isPatientSpecific ? '⚠️ PATIENT-SPECIFIC' : '';
                                    return `${patientFlag}\n${relation}\nRisk: ${risk}\n${link.mechanism || ''}`;
                                }}
                                linkColor={getLinkColor}
                                linkWidth={getLinkWidth}
                                linkDirectionalParticles={(link) => link.isPatientSpecific ? 4 : 2}
                                linkDirectionalParticleWidth={(link) =>
                                    link.isPatientSpecific ? 3 : (highlightLinks.has(link) ? 4 : 0)
                                }
                                linkDirectionalArrowLength={4}
                                linkDirectionalArrowRelPos={1}
                                linkCanvasObjectMode={() => 'after'}
                                linkCanvasObject={(link, ctx, globalScale) => {
                                    const MAX_FONT_SIZE = 4;
                                    const fontSize = Math.max(2.5, Math.min(MAX_FONT_SIZE, 12 / globalScale));
                                    ctx.font = `${fontSize}px Sans-Serif`;

                                    const label = link.relation?.replace(/_/g, ' ').toUpperCase() || '';
                                    const start = link.source;
                                    const end = link.target;

                                    if (!start || !end || typeof start.x === 'undefined') return;

                                    const textPos = {
                                        x: start.x + (end.x - start.x) / 2,
                                        y: start.y + (end.y - start.y) / 2
                                    };

                                    const textWidth = ctx.measureText(label).width;
                                    const padding = fontSize * 0.5;
                                    const bckgDimensions = [textWidth + padding * 2, fontSize * 1.4];

                                    // Background color based on patient-specific status
                                    ctx.fillStyle = link.isPatientSpecific ? 'rgba(254, 243, 199, 0.98)' : 'rgba(255, 255, 255, 0.95)';
                                    ctx.fillRect(
                                        textPos.x - bckgDimensions[0] / 2,
                                        textPos.y - bckgDimensions[1] / 2,
                                        bckgDimensions[0],
                                        bckgDimensions[1]
                                    );

                                    // Border for patient-specific links
                                    if (link.isPatientSpecific) {
                                        ctx.strokeStyle = '#f59e0b';
                                        ctx.lineWidth = 1;
                                        ctx.strokeRect(
                                            textPos.x - bckgDimensions[0] / 2,
                                            textPos.y - bckgDimensions[1] / 2,
                                            bckgDimensions[0],
                                            bckgDimensions[1]
                                        );
                                    }

                                    ctx.textAlign = 'center';
                                    ctx.textBaseline = 'middle';
                                    ctx.fillStyle = getLinkColor(link);
                                    ctx.font = `bold ${fontSize}px Sans-Serif`;
                                    ctx.fillText(label, textPos.x, textPos.y);
                                }}
                                onNodeHover={handleNodeHover}
                                d3VelocityDecay={0.3}
                                cooldownTicks={100}
                                onEngineStop={() => graphRef.current?.zoomToFit(400)}
                            />

                            {/* Controls */}
                            <div className="absolute top-4 right-4 flex flex-col gap-2">
                                <button
                                    onClick={handleZoomIn}
                                    className="p-3 bg-white rounded-lg shadow-lg hover:bg-gray-100 transition-colors border border-gray-200"
                                    title="Zoom In"
                                >
                                    <ZoomIn size={22} />
                                </button>
                                <button
                                    onClick={handleZoomOut}
                                    className="p-3 bg-white rounded-lg shadow-lg hover:bg-gray-100 transition-colors border border-gray-200"
                                    title="Zoom Out"
                                >
                                    <ZoomOut size={22} />
                                </button>
                                <button
                                    onClick={handleFitView}
                                    className="p-3 bg-white rounded-lg shadow-lg hover:bg-gray-100 transition-colors border border-gray-200"
                                    title="Fit to View"
                                >
                                    <Maximize2 size={22} />
                                </button>
                            </div>

                            {/* Hover Info Panel */}
                            {hoverNode && (
                                <div className="absolute bottom-4 left-4 bg-white rounded-lg shadow-2xl p-5 max-w-md border-2 border-blue-500">
                                    <div className="flex items-center gap-2 mb-3">
                                        <h3 className="font-bold text-xl text-blue-700">{hoverNode.id}</h3>
                                        {hoverNode.isPatientSpecific && (
                                            <span className="px-2 py-1 bg-yellow-100 text-yellow-800 text-xs font-bold rounded border border-yellow-300">
                                                PATIENT-SPECIFIC
                                            </span>
                                        )}
                                    </div>
                                    <div className="space-y-2 text-sm">
                                        <div className="flex items-center gap-2">
                                            <span className="font-medium">Type:</span>
                                            <span className="px-2 py-1 rounded text-xs font-bold" style={{
                                                backgroundColor: getNodeColor(hoverNode),
                                                color: 'white'
                                            }}>
                                                {hoverNode.type}
                                            </span>
                                        </div>
                                        {hoverNode.class && (
                                            <p><span className="font-medium">Class:</span> {hoverNode.class}</p>
                                        )}
                                        {hoverNode.description && (
                                            <p className="text-gray-700 mt-2 italic bg-gray-50 p-2 rounded">"{hoverNode.description}"</p>
                                        )}

                                        {/* Show connections */}
                                        <div className="mt-3 pt-3 border-t">
                                            <p className="font-medium text-gray-700 mb-2">Interactions:</p>
                                            <div className="text-xs space-y-2">
                                                {graphData.links
                                                    .filter(link =>
                                                        link.source.id === hoverNode.id || link.target.id === hoverNode.id
                                                    )
                                                    .map((link, idx) => {
                                                        const otherNode = link.source.id === hoverNode.id ? link.target.id : link.source.id;
                                                        return (
                                                            <div key={idx} className={`flex items-start gap-2 p-2 rounded ${link.isPatientSpecific ? 'bg-yellow-50 border border-yellow-200' : 'bg-gray-50'}`}>
                                                                <span className="font-bold" style={{ color: getLinkColor(link) }}>
                                                                    {link.risk_level}:
                                                                </span>
                                                                <span className="flex-1">{link.relation?.replace(/_/g, ' ')} → {otherNode}</span>
                                                            </div>
                                                        );
                                                    })
                                                }
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* Enhanced Legend */}
                            <div className="absolute top-4 left-4 bg-white rounded-lg shadow-2xl p-4 border border-gray-200">
                                <h3 className="font-bold mb-3 text-lg flex items-center gap-2">
                                    <Info size={20} className="text-blue-600" />
                                    Legend
                                </h3>

                                <div className="mb-4">
                                    <p className="text-xs font-semibold text-gray-600 mb-2">NODE TYPES</p>
                                    <div className="space-y-2 text-sm">
                                        <div className="flex items-center gap-2">
                                            <div className="w-5 h-5 rounded-full bg-blue-500 border-2 border-yellow-400"></div>
                                            <span className="font-medium">Drug (Patient-Specific)</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-4 h-4 rounded-full" style={{ backgroundColor: '#93c5fd' }}></div>
                                            <span>Drug (General)</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-4 h-4 rounded-full" style={{ backgroundColor: '#c4b5fd' }}></div>
                                            <span>Enzyme</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-4 h-4 rounded-full" style={{ backgroundColor: '#fde047' }}></div>
                                            <span>Food</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-5 h-5 rounded-full bg-red-600 border-2 border-yellow-400"></div>
                                            <span className="font-medium">Disease (Patient-Specific)</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-4 h-4 rounded-full" style={{ backgroundColor: '#fca5a5' }}></div>
                                            <span>Disease (General)</span>
                                        </div>
                                    </div>
                                </div>

                                <div className="border-t pt-3">
                                    <p className="text-xs font-semibold text-gray-600 mb-2">RISK LEVELS</p>
                                    <div className="space-y-2 text-sm">
                                        <div className="flex items-center gap-2">
                                            <div className="w-10 h-1.5 bg-red-600"></div>
                                            <span className="font-medium">Critical (Patient)</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-10 h-1 bg-red-300"></div>
                                            <span>Critical (General)</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-10 h-1.5 bg-orange-600"></div>
                                            <span className="font-medium">High (Patient)</span>
                                        </div>
                                        <div className="flex items-center gap-2">
                                            <div className="w-10 h-1 bg-yellow-400"></div>
                                            <span>Moderate</span>
                                        </div>
                                    </div>
                                </div>

                                <div className="mt-3 pt-3 border-t">
                                    <div className="flex items-center gap-2 text-xs bg-yellow-50 p-2 rounded border border-yellow-200">
                                        <AlertTriangle size={16} className="text-yellow-600" />
                                        <span className="font-medium">Yellow border = Patient-specific risk</span>
                                    </div>
                                </div>
                            </div>
                        </>
                    )}
                </div>
            </div>
        </div>
    );
}
