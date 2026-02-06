import networkx as nx
import json
import os

class SafetyEngine:
    def __init__(self, data_path='data/knowledge_graph.json'):
        self.graph = nx.DiGraph()
        self.data_path = os.path.join(os.path.dirname(__file__), data_path)
        self.nodes_data = {}
        self.load_data()

    def load_data(self):
        """Loads interaction data into a NetworkX graph."""
        try:
            with open(self.data_path, 'r') as f:
                data = json.load(f)

            # Load Nodes
            for node in data['nodes']:
                self.graph.add_node(node['id'], **node)
                self.nodes_data[node['id']] = node

            # Load Edges
            for edge in data['edges']:
                self.graph.add_edge(
                    edge['source'], 
                    edge['target'], 
                    relation=edge['relation'], 
                    mechanism=edge.get('mechanism', 'Unknown'),
                    weight=edge.get('weight', 1.0),
                    layer=edge.get('layer', 'Drug')
                )
            print(f"✅ Safety Graph Loaded: {self.graph.number_of_nodes()} Nodes, {self.graph.number_of_edges()} Edges")
        except FileNotFoundError:
            print("❌ Safety Graph Data Not Found!")

    def check_safety(self, prescription_drug, patient_profile):
        """
        Runs the 4-Layer Safety Check.
        Input: 
            - prescription_drug (str): Name of drug being prescribed
            - patient_profile (dict): { 'current_meds': [], 'conditions': [], 'diet': [], 'allergies': [] }
        Output:
            - List of Alerts (Warnings)
        """
        alerts = []
        
        # Layer 1: Drug-Drug (Graph Traversal)
        for current_drug in patient_profile.get('current_meds', []):
            interaction = self._check_drug_drug(current_drug, prescription_drug)
            if interaction:
                alerts.append(interaction)

        # Layer 2: Drug-Disease (Contraindications)
        for condition in patient_profile.get('conditions', []):
            contraindication = self._check_drug_disease(prescription_drug, condition)
            if contraindication:
                alerts.append(contraindication)

        # Layer 3: Drug-Food (Lifestyle)
        # Assuming dietary factors might be passed in profile or inferred
        # For simplicity, checking all known food interactions if diet not specified
        known_foods = ["Grapefruit Juice", "Spinach", "Alcohol"]
        patient_diet = patient_profile.get('diet', known_foods) # Default to checking common risks
        for food in patient_diet:
            food_risk = self._check_drug_food(prescription_drug, food)
            if food_risk:
                alerts.append(food_risk)

        # Layer 4: Drug-Allergy (Cross-Sensitivity)
        for allergy in patient_profile.get('allergies', []):
            allergy_risk = self._check_drug_allergy(prescription_drug, allergy)
            if allergy_risk:
                alerts.append(allergy_risk)

        return alerts

    def _check_drug_drug(self, drug_a, drug_b):
        """Checks for direct and indirect interactions using shortest path."""
        try:
            # Check for Direct Interaction (A -> B or B -> A)
            if self.graph.has_edge(drug_a, drug_b):
                data = self.graph.get_edge_data(drug_a, drug_b)
                return self._format_alert("Drug-Drug", f"Direct Interaction: {drug_a} {data['relation']} {drug_b}", "High", data['mechanism'])
            
            if self.graph.has_edge(drug_b, drug_a):
                data = self.graph.get_edge_data(drug_b, drug_a)
                return self._format_alert("Drug-Drug", f"Direct Interaction: {drug_b} {data['relation']} {drug_a}", "High", data['mechanism'])

            # Check for Indirect (Enzyme-mediated) Path: Drug A -> Enzyme -> Drug B
            # Path length of 2 (A -> X -> B)
            try:
                path = nx.shortest_path(self.graph, source=drug_a, target=drug_b)
                if len(path) <= 3: # A -> Enzyme -> B is length 3 [0,1,2]
                    mechanism_str = " -> ".join(path)
                    return self._format_alert("Drug-Drug (Metabolic)", f"pathway: {mechanism_str}", "Moderate", "Enzyme Interference")
            except nx.NetworkXNoPath:
                pass
                
        except Exception as e:
            print(f"Error checking DDI: {e}")
        return None

    def _check_drug_disease(self, drug, condition):
        """Nodes are linked in graph. Check connection."""
        try:
            if self.graph.has_edge(drug, condition):
                data = self.graph.get_edge_data(drug, condition)
                if data.get('relation') == 'contraindicated_in':
                    return self._format_alert("Drug-Disease", f"Contraindicated in {condition}", "Severe", data['mechanism'])
        except Exception:
            pass
        return None

    def _check_drug_food(self, drug, food):
        try:
            # Check Food -> Drug (e.g., Spinach -> Warfarin)
            if self.graph.has_edge(food, drug):
                data = self.graph.get_edge_data(food, drug)
                return self._format_alert("Drug-Food", f"{food} interacts with {drug}", "Moderate", data['mechanism'])
        except Exception:
            pass
        return None

    def _check_drug_allergy(self, drug, allergy):
        try:
            # Check Drug -> Allergy (e.g., Amoxicillin -> Penicillin Allergy)
            if self.graph.has_edge(drug, allergy):
                data = self.graph.get_edge_data(drug, allergy)
                return self._format_alert("Drug-Allergy", f"Triggers {allergy}", "Critical", data['mechanism'])
        except Exception:
            pass
        return None

    def _format_alert(self, category, warning, risk, mechanism):
        return {
            "type": category,
            "alert": warning,
            "risk_level": risk,
            "mechanism": mechanism,
            "recommendation": "Consider alternative or monitor closely."
        }

    def get_interaction_graph(self, drug, patient_profile=None):
        """
        Extracts a subgraph showing interactions relevant to the given drug and patient.
        Returns data in format compatible with react-force-graph.
        """
        nodes = []
        links = []
        included_nodes = set()

        # Add the primary drug node
        if drug in self.nodes_data:
            nodes.append({
                "id": drug,
                **self.nodes_data[drug]
            })
            included_nodes.add(drug)

        # Add directly connected nodes (1-hop neighbors)
        for neighbor in self.graph.neighbors(drug):
            if neighbor not in included_nodes:
                nodes.append({
                    "id": neighbor,
                    **self.nodes_data.get(neighbor, {"type": "unknown"})
                })
                included_nodes.add(neighbor)
            
            # Add the edge
            edge_data = self.graph.get_edge_data(drug, neighbor)
            links.append({
                "source": drug,
                "target": neighbor,
                "relation": edge_data.get('relation', 'unknown'),
                "mechanism": edge_data.get('mechanism', 'Unknown'),
                "risk_level": self._infer_risk_level(edge_data.get('relation', ''))
            })

        # Add predecessors (nodes that point to the drug)
        for predecessor in self.graph.predecessors(drug):
            if predecessor not in included_nodes:
                nodes.append({
                    "id": predecessor,
                    **self.nodes_data.get(predecessor, {"type": "unknown"})
                })
                included_nodes.add(predecessor)
            
            edge_data = self.graph.get_edge_data(predecessor, drug)
            links.append({
                "source": predecessor,
                "target": drug,
                "relation": edge_data.get('relation', 'unknown'),
                "mechanism": edge_data.get('mechanism', 'Unknown'),
                "risk_level": self._infer_risk_level(edge_data.get('relation', ''))
            })

        # If patient profile provided, add patient-specific nodes
        if patient_profile:
            # Add current medications
            for med in patient_profile.get('current_meds', []):
                if med in self.nodes_data and med not in included_nodes:
                    nodes.append({
                        "id": med,
                        **self.nodes_data[med]
                    })
                    included_nodes.add(med)
                    
                    # Check if there's an interaction
                    if self.graph.has_edge(drug, med) or self.graph.has_edge(med, drug):
                        if self.graph.has_edge(drug, med):
                            edge_data = self.graph.get_edge_data(drug, med)
                            links.append({
                                "source": drug,
                                "target": med,
                                "relation": edge_data.get('relation', 'unknown'),
                                "mechanism": edge_data.get('mechanism', 'Unknown'),
                                "risk_level": "High"
                            })
                        if self.graph.has_edge(med, drug):
                            edge_data = self.graph.get_edge_data(med, drug)
                            links.append({
                                "source": med,
                                "target": drug,
                                "relation": edge_data.get('relation', 'unknown'),
                                "mechanism": edge_data.get('mechanism', 'Unknown'),
                                "risk_level": "High"
                            })

        return {
            "nodes": nodes,
            "links": links
        }

    def _infer_risk_level(self, relation):
        """Infer risk level from relation type."""
        if relation in ['contraindicated_in', 'triggers']:
            return 'Critical'
        elif relation in ['major_interaction', 'inhibits', 'induces']:
            return 'High'
        elif relation in ['interacts_with', 'metabolizes']:
            return 'Moderate'
        else:
            return 'Low'
