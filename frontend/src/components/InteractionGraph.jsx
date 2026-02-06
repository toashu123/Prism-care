import { useEffect, useRef, useState } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import { X, ZoomIn, ZoomOut, Maximize2 } from 'lucide-react';

export default function InteractionGraph({ drug, patientProfile, onClose }) {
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
            setGraphData(data);
        } catch (error) {
            console.error('Failed to load graph:', error);
        } finally {
            setLoading(false);
        }
    };

    const getNodeColor = (node) => {
        const nodeType = node.type?.toLowerCase();
        switch (nodeType) {
            case 'drug':
                return '#3b82f6'; // Blue
            case 'enzyme':
                return '#a855f7'; // Purple
            case 'food':
                return '#eab308'; // Yellow
            case 'disease':
                return '#ef4444'; // Red
            case 'allergy':
                return '#f97316'; // Orange
            default:
                return '#6b7280'; // Gray
        }
    };

    const getLinkColor = (link) => {
        const riskLevel = link.risk_level?.toLowerCase();
        switch (riskLevel) {
            case 'critical':
            case 'severe':
                return '#dc2626'; // Red
            case 'high':
                return '#f97316'; // Orange
            case 'moderate':
                return '#eab308'; // Yellow
            default:
                return '#6b7280'; // Gray
        }
    };

    const getLinkWidth = (link) => {
        const riskLevel = link.risk_level?.toLowerCase();
        switch (riskLevel) {
            case 'critical':
            case 'severe':
                return 3;
            case 'high':
                return 2.5;
            case 'moderate':
                return 2;
            default:
                return 1;
        }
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
            <div className="bg-white rounded-lg shadow-2xl w-[90vw] h-[90vh] flex flex-col">
                {/* Header */}
                <div className="flex items-center justify-between p-4 border-b">
                    <div>
                        <h2 className="text-xl font-bold text-gray-900">
                            Interaction Network: {drug}
                        </h2>
                        <p className="text-sm text-gray-600">
                            Interactive visualization of drug interaction pathways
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
                                nodeLabel="id"
                                nodeColor={getNodeColor}
                                nodeRelSize={8}
                                nodeVal={(node) => highlightNodes.has(node.id) ? 12 : 8}
                                linkLabel={(link) => {
                                    const relation = link.relation?.replace(/_/g, ' ').toUpperCase() || '';
                                    const risk = link.risk_level || '';
                                    return `${relation}\nRisk: ${risk}`;
                                }}
                                linkColor={getLinkColor}
                                linkWidth={getLinkWidth}
                                linkDirectionalParticles={2}
                                linkDirectionalParticleWidth={(link) =>
                                    highlightLinks.has(link) ? 4 : 0
                                }
                                linkDirectionalArrowLength={3.5}
                                linkDirectionalArrowRelPos={1}
                                linkCanvasObjectMode={() => 'after'}
                                linkCanvasObject={(link, ctx, globalScale) => {
                                    const MAX_FONT_SIZE = 3;
                                    const fontSize = Math.max(2, Math.min(MAX_FONT_SIZE, 10 / globalScale));
                                    ctx.font = `${fontSize}px Sans-Serif`;

                                    const label = link.relation?.replace(/_/g, ' ') || '';
                                    const start = link.source;
                                    const end = link.target;

                                    if (!start || !end || typeof start.x === 'undefined') return;

                                    const textPos = {
                                        x: start.x + (end.x - start.x) / 2,
                                        y: start.y + (end.y - start.y) / 2
                                    };

                                    const textWidth = ctx.measureText(label).width;
                                    const bckgDimensions = [textWidth + fontSize * 0.4, fontSize * 1.2];
                                    ctx.fillStyle = 'rgba(255, 255, 255, 0.95)';
                                    ctx.fillRect(
                                        textPos.x - bckgDimensions[0] / 2,
                                        textPos.y - bckgDimensions[1] / 2,
                                        bckgDimensions[0],
                                        bckgDimensions[1]
                                    );

                                    ctx.textAlign = 'center';
                                    ctx.textBaseline = 'middle';
                                    ctx.fillStyle = getLinkColor(link);
                                    ctx.font = `bold ${fontSize}px Sans-Serif`;
                                    ctx.fillText(label, textPos.x, textPos.y);
                                }}
                                onNodeHover={handleNodeHover}
                                cooldownTicks={100}
                                onEngineStop={() => graphRef.current?.zoomToFit(400)}
                            />

                            {/* Controls */}
                            <div className="absolute top-4 right-4 flex flex-col gap-2">
                                <button
                                    onClick={handleZoomIn}
                                    className="p-2 bg-white rounded-lg shadow-md hover:bg-gray-100 transition-colors"
                                    title="Zoom In"
                                >
                                    <ZoomIn size={20} />
                                </button>
                                <button
                                    onClick={handleZoomOut}
                                    className="p-2 bg-white rounded-lg shadow-md hover:bg-gray-100 transition-colors"
                                    title="Zoom Out"
                                >
                                    <ZoomOut size={20} />
                                </button>
                                <button
                                    onClick={handleFitView}
                                    className="p-2 bg-white rounded-lg shadow-md hover:bg-gray-100 transition-colors"
                                    title="Fit to View"
                                >
                                    <Maximize2 size={20} />
                                </button>
                            </div>

                            {/* Hover Info Panel */}
                            {hoverNode && (
                                <div className="absolute bottom-4 left-4 bg-white rounded-lg shadow-lg p-4 max-w-md border-2 border-blue-500">
                                    <h3 className="font-bold text-lg mb-2 text-blue-700">{hoverNode.id}</h3>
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
                                            <p className="text-gray-700 mt-2 italic">"{hoverNode.description}"</p>
                                        )}

                                        {/* Show connections */}
                                        <div className="mt-3 pt-3 border-t">
                                            <p className="font-medium text-gray-700 mb-1">Interactions:</p>
                                            <div className="text-xs space-y-1">
                                                {graphData.links
                                                    .filter(link =>
                                                        link.source.id === hoverNode.id || link.target.id === hoverNode.id
                                                    )
                                                    .map((link, idx) => {
                                                        const otherNode = link.source.id === hoverNode.id ? link.target.id : link.source.id;
                                                        return (
                                                            <div key={idx} className="flex items-start gap-1">
                                                                <span className="font-bold" style={{ color: getLinkColor(link) }}>
                                                                    {link.risk_level}:
                                                                </span>
                                                                <span>{link.relation?.replace(/_/g, ' ')} → {otherNode}</span>
                                                            </div>
                                                        );
                                                    })
                                                }
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* Legend */}
                            <div className="absolute top-4 left-4 bg-white rounded-lg shadow-lg p-4">
                                <h3 className="font-bold mb-3">Legend</h3>
                                <div className="space-y-2 text-sm">
                                    <div className="flex items-center gap-2">
                                        <div className="w-4 h-4 rounded-full bg-blue-500"></div>
                                        <span>Drug</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-4 h-4 rounded-full bg-purple-500"></div>
                                        <span>Enzyme</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-4 h-4 rounded-full bg-yellow-500"></div>
                                        <span>Food</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-4 h-4 rounded-full bg-red-500"></div>
                                        <span>Disease</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-4 h-4 rounded-full bg-orange-500"></div>
                                        <span>Allergy</span>
                                    </div>
                                    <hr className="my-2" />
                                    <div className="flex items-center gap-2">
                                        <div className="w-8 h-1 bg-red-600"></div>
                                        <span>Critical Risk</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-8 h-1 bg-orange-500"></div>
                                        <span>High Risk</span>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <div className="w-8 h-1 bg-yellow-500"></div>
                                        <span>Moderate Risk</span>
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
