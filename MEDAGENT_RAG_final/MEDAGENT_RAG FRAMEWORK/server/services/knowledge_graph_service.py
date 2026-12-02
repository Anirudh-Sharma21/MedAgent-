import logging
from typing import Dict, Any, List, Optional
import networkx as nx

logger = logging.getLogger("medagent.kg_service")

class KnowledgeGraphService:
    """
    Medical Knowledge Graph Service
    Constructs an ontological semantic subgraph using NetworkX linking
    symptoms, clinical findings, diseases, and ICD-11 codes.
    Calculates coordinates using Spring Layout.
    """

    def build_graph(
        self,
        disease_title: str,
        icd_code: str,
        symptoms: List[str],
        findings: List[str],
        differential_diagnoses: List[str]
    ) -> Dict[str, Any]:
        """
        Builds a NetworkX graph and serializes nodes and links conforming to src/types/clinical.ts.
        """
        G = nx.DiGraph()

        # 1. Primary Disease Node
        G.add_node(
            "n1",
            label=disease_title,
            type="Disease",
            definition=f"Target primary diagnosis classified as {icd_code}.",
            icdRelationship=f"Maps to ICD-11 {icd_code}",
            evidence=f"Primary clinical consensus diagnosis confirmed by MedAgent RAG."
        )

        # 2. ICD-11 Target Code Node
        G.add_node(
            "n2",
            label=f"ICD-11: {icd_code}",
            type="ICD-11 Code",
            definition=f"WHO ICD-11 MMS entity stem code {icd_code}.",
            icdRelationship="WHO Foundation Graph Root",
            evidence="Linearized WHO diagnostic classification standard."
        )
        G.add_edge("n1", "n2", relationship="coded_as")

        node_counter = 3

        # 3. Symptoms Nodes
        for symp in symptoms[:3]:
            nid = f"n{node_counter}"
            node_counter += 1
            G.add_node(
                nid,
                label=symp[:32] + ("..." if len(symp) > 32 else ""),
                type="Symptom",
                definition=symp,
                icdRelationship="Core clinical presentation",
                evidence="Documented subjective patient complaint."
            )
            G.add_edge(nid, "n1", relationship="symptom_of")

        # 4. Clinical Findings Nodes
        for find in findings[:3]:
            nid = f"n{node_counter}"
            node_counter += 1
            G.add_node(
                nid,
                label=find[:32] + ("..." if len(find) > 32 else ""),
                type="Clinical Finding",
                definition=find,
                icdRelationship="Diagnostic prerequisite",
                evidence="Corroborated by physical examination, labs, or imaging."
            )
            G.add_edge(nid, "n1", relationship="pathognomonic_finding")
            G.add_edge(nid, "n2", relationship="evidences_coding")

        # 5. Differential Diagnosis / Concept Node
        if differential_diagnoses:
            nid = f"n{node_counter}"
            diff_title = differential_diagnoses[0].split("(")[0].strip()
            G.add_node(
                nid,
                label=diff_title[:32],
                type="Related Condition",
                definition=differential_diagnoses[0],
                icdRelationship="Differential consideration",
                evidence="Rule-out criteria applied during multi-agent verification."
            )
            G.add_edge("n1", nid, relationship="differential_with")

        # Compute Spring Layout for 2D positioning
        pos = nx.spring_layout(G, seed=42, k=0.5)

        nodes = []
        for nid, data in G.nodes(data=True):
            coords = pos.get(nid, [0.0, 0.0])
            nodes.append({
                "id": nid,
                "label": data["label"],
                "type": data["type"],
                "definition": data["definition"],
                "icdRelationship": data["icdRelationship"],
                "evidence": data["evidence"],
                "x": round(float(coords[0]), 3),
                "y": round(float(coords[1]), 3),
            })

        links = []
        for u, v, data in G.edges(data=True):
            links.append({
                "source": u,
                "target": v,
                "relationship": data.get("relationship", "associated_with")
            })

        return {
            "nodes": nodes,
            "links": links
        }
