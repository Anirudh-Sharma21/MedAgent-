import os
import re
import json
import logging
import threading
from pathlib import Path
from typing import List, Dict, Any, Optional
import numpy as np

try:
    import faiss  # type: ignore
except ImportError:  # pragma: no cover - exercised in minimal/offline environments
    faiss = None

from server.config import settings
from server.models import RetrievedEvidenceItem, ClaimTechnicalDetails

logger = logging.getLogger("medagent.retrieval_agent")

MIN_RELEVANCE_SCORE = 0.45
GENERIC_CLAIM_WORDS = {
    "diagnosis", "clinical", "note", "notes", "documents", "documented", "primary", "impression", "patient", "presentation",
    "finding", "findings", "with", "the", "and", "for", "that", "this", "from", "has", "was", "are", "supported", "support",
    "consistent", "requires", "diagnostic", "confirmation", "assessment", "evidence", "based", "shows", "show", "present",
    "presents", "presenting", "without", "acute", "chronic", "severe", "mild", "moderate", "disease", "syndrome", "disorder", "type", "unspecified", "recurrent", "infection", "primary", "secondary", "left", "right", "bilateral", "elevated", "normal", "abnormal", "tenderness", "pain", "his", "her", "days", "day", "year", "old", "male", "female", "man", "woman",
}


class _NumpyIndex:
    """Small FAISS-compatible surface used only when faiss-cpu is unavailable."""
    def __init__(self, embeddings: np.ndarray):
        self.embeddings = embeddings
        self.ntotal = int(len(embeddings))

    def search(self, query: np.ndarray, top_k: int):
        scores = (self.embeddings @ query[0]).astype(np.float32)
        order = np.argsort(-scores)[:top_k]
        return np.asarray([scores[order]], dtype=np.float32), np.asarray([order], dtype=np.int64)


class MedicalKnowledgeRetrievalAgent:
    """
    Medical Knowledge Retrieval Agent (MKRA)
    Embeds curated WHO ICD-11 definitions and PubMed clinical abstracts using
    SentenceTransformers and indexes them in a high-performance FAISS FlatIP index.
    Given any clinical claim, retrieves top-k evidence passages with cosine similarity,
    token overlap, and technical telemetry conforming to ClaimVerification types.
    """

    def __init__(self, corpus_path: Optional[str] = None):
        if corpus_path is None:
            corpus_path = str(
                Path(__file__).resolve().parent.parent / "data" / "corpus" / "medical_corpus.json"
            )
        self.corpus_path = corpus_path
        self.documents: List[Dict[str, Any]] = []
        self.model_name = settings.EMBEDDING_MODEL
        self.model = None
        self.index = None
        self.embeddings = None
        self._fallback_mode = False
        self._numpy_index = None
        self._dyn_lock = threading.Lock()
        self._dyn_ids: set = set()

        self._load_corpus()
        self._init_embedder_and_index()

    def _load_corpus(self):
        """Loads curated documents from JSON corpus file."""
        if not os.path.exists(self.corpus_path):
            raise FileNotFoundError(f"Corpus file not found at {self.corpus_path}")

        with open(self.corpus_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        logger.info(f"Loaded {len(self.documents)} medical knowledge passages from {self.corpus_path}")

    def _init_embedder_and_index(self):
        """
        Initializes SentenceTransformer, computes L2-normalized embeddings for corpus,
        and constructs a FAISS IndexFlatIP.
        """
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self.model_name} ...")
            self.model = SentenceTransformer(self.model_name)
            logger.info("Embedding model loaded successfully.")

            texts = [f"{doc.get('title', '')}: {doc['text']}" for doc in self.documents]
            raw_embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
            self.embeddings = np.ascontiguousarray(raw_embeddings, dtype=np.float32)

            # L2 normalize embeddings so Inner Product equals Cosine Similarity
            self.embeddings = self._normalize(self.embeddings)
            dimension = self.embeddings.shape[1]
            if faiss is not None:
                self.index = faiss.IndexFlatIP(dimension)
                self.index.add(self.embeddings)
                logger.info(f"FAISS IndexFlatIP created with {self.index.ntotal} vectors of dimension {dimension}")
            else:
                self._numpy_index = self.embeddings
                self.index = _NumpyIndex(self.embeddings)
                logger.info("FAISS is unavailable; using NumPy cosine-similarity index.")

        except Exception as e:
            logger.warning(f"Failed to initialize SentenceTransformer ({e}). Initializing deterministic fallback embedder.")
            self._init_fallback_embedder()

    MAX_DYNAMIC_DOCS = 300

    def add_documents(self, docs: List[Dict[str, Any]]) -> int:
        """Add on-demand evidence passages (see services/evidence_service.py) and refresh the index."""
        with self._dyn_lock:
            new = [d for d in docs if d.get("id") not in self._dyn_ids and d.get("text")]
            if not new:
                return 0
            room = self.MAX_DYNAMIC_DOCS - len(self._dyn_ids)
            if room <= 0:  # drop oldest dynamic docs
                keep = [d for d in self.documents if d.get("id") not in self._dyn_ids]
                self.documents, self._dyn_ids = keep, set()
            for d in new:
                self.documents.append(d)
                self._dyn_ids.add(d["id"])
            if self._fallback_mode or self.model is None:
                self._init_fallback_embedder()
            else:
                self._init_embedder_and_index()
            return len(new)

    def _init_fallback_embedder(self):
        """
        Deterministic TF-IDF/n-gram embedder for offline test environments
        or when Hugging Face hub is unreachable.
        """
        self._fallback_mode = True
        texts = [f"{doc.get('title', '')}: {doc['text']}" for doc in self.documents]

        # Extract unique terms
        vocab = {}
        for text in texts:
            for word in re.findall(r"\b[a-z0-9]{3,}\b", text.lower()):
                if word not in vocab:
                    vocab[word] = len(vocab)

        self._vocab = vocab
        dim = max(len(vocab), 1)

        vecs = []
        for text in texts:
            v = np.zeros(dim, dtype=np.float32)
            words = re.findall(r"\b[a-z0-9]{3,}\b", text.lower())
            for w in words:
                if w in self._vocab:
                    v[self._vocab[w]] += 1.0
            norm = np.linalg.norm(v)
            if norm > 0:
                v /= norm
            vecs.append(v)

        self.embeddings = self._normalize(np.ascontiguousarray(np.array(vecs), dtype=np.float32))
        if faiss is not None:
            self.index = faiss.IndexFlatIP(dim)
            self.index.add(self.embeddings)
            logger.info(f"Fallback FAISS index created with dimension {dim}")
        else:
            self._numpy_index = self.embeddings
            self.index = _NumpyIndex(self.embeddings)
            logger.info(f"Fallback NumPy index created with dimension {dim}")

    @staticmethod
    def _normalize(matrix: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        return matrix / np.where(norms == 0, 1.0, norms)

    def _encode_query(self, query: str) -> np.ndarray:
        """Encodes single query string into L2-normalized float32 numpy vector."""
        if not self._fallback_mode and self.model is not None:
            raw_vec = self.model.encode([query], convert_to_numpy=True, show_progress_bar=False)
            vec = np.ascontiguousarray(raw_vec, dtype=np.float32)
            return self._normalize(vec)
        else:
            dim = self.embeddings.shape[1]
            v = np.zeros((1, dim), dtype=np.float32)
            words = re.findall(r"\b[a-z0-9]{3,}\b", query.lower())
            for w in words:
                if hasattr(self, "_vocab") and w in self._vocab:
                    v[0, self._vocab[w]] += 1.0
            norm = np.linalg.norm(v)
            if norm > 0:
                v /= norm
            return v

    def _compute_token_overlap(self, claim: str, passage: str) -> str:
        """
        Calculates Jaccard word-token overlap percentage between claim and retrieved passage.
        """
        def tokenize(text: str):
            return set(re.findall(r"\b[a-z0-9]{3,}\b", text.lower()))

        claim_tokens = tokenize(claim)
        passage_tokens = tokenize(passage)

        if not claim_tokens or not passage_tokens:
            return "0.0%"

        intersection = claim_tokens.intersection(passage_tokens)
        union = claim_tokens.union(passage_tokens)

        overlap = (len(intersection) / len(union)) * 100.0 if union else 0.0
        return f"{overlap:.1f}%"

    def retrieve(self, claim: str, top_k: int = 5) -> List[RetrievedEvidenceItem]:
        """
        Retrieves top-k evidence passages for a clinical claim string.
        Returns a list of RetrievedEvidenceItem matching the ClaimVerification fields.
        """
        if not claim or not claim.strip():
            raise ValueError("Claim string cannot be empty")

        if top_k <= 0:
            top_k = 5
        top_k = min(top_k, len(self.documents))

        query_vec = self._encode_query(claim.strip())
        distances, indices = self.index.search(query_vec, top_k)

        results: List[RetrievedEvidenceItem] = []

        for rank, (score, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < 0 or idx >= len(self.documents):
                continue

            doc = self.documents[idx]
            # Since vectors are L2-normalized, inner product equals cosine similarity.
            # In offline fallback mode, long clinical claims can have modest cosine
            # similarity even when the decisive diagnostic terms are present. Combine
            # semantic similarity with deterministic lexical/diagnostic anchors.
            cosine_score = float(score)
            cosine_bounded = max(0.0, min(1.0, round(cosine_score, 4)))
            claim_tokens = set(re.findall(r"\b[a-z0-9]{3,}\b", claim.lower()))
            evidence_tokens = set(re.findall(r"\b[a-z0-9]{3,}\b", doc["text"].lower()))
            lexical_overlap = len(claim_tokens & evidence_tokens) / max(len(claim_tokens), 1)
            key_terms = ["pneumonia", "consolidation", "asthma", "wheezing", "diabetes", "hba1c", "glucose", "hypertension"]
            key_hits = sum(term in claim.lower() and term in doc["text"].lower() for term in key_terms)
            lexical_score = 0.45 * lexical_overlap + 0.55 * min(key_hits / 2.0, 1.0) if key_hits else lexical_overlap
            normalized_claim = re.sub(r"[^a-z0-9 ]", " ", claim.lower())
            normalized_title = re.sub(r"[^a-z0-9 ]", " ", str(doc.get("title", "")).lower())
            if normalized_title.strip() and normalized_title.strip() in normalized_claim:
                lexical_score = max(lexical_score, 0.78)
            # Match clinically meaningful concept phrases even when the corpus title
            # contains a source prefix such as "WHO ICD-11".
            for phrase in ("type 2 diabetes mellitus", "community acquired pneumonia", "bacterial pneumonia", "viral pneumonia", "diabetic polyneuropathy", "diabetic nephropathy", "bronchial asthma", "acute bronchitis"):
                if phrase in normalized_claim and phrase in normalized_title + " " + re.sub(r"[^a-z0-9 ]", " ", doc["text"].lower()):
                    lexical_score = max(lexical_score, 0.78)
            # On-demand passages carry the diagnosis terms they were built for.
            for dterm in doc.get("dynamicTerms", []) or []:
                if dterm and re.search(rf"(?<![a-z0-9]){re.escape(dterm)}s?(?![a-z0-9])", claim.lower()):
                    lexical_score = max(lexical_score, 0.78)
                    break
            relevance_score = round(max(cosine_bounded, min(1.0, lexical_score)), 3)
            # Topical guard: a passage that shares none of the claim's clinical content words is not evidence for it,
            # however generic wording ("diagnosis", "clinical", "patient") inflates the embedding similarity.
            content_claim = {t for t in claim_tokens - GENERIC_CLAIM_WORDS if not t.isdigit()}
            # The bag-of-words fallback embedder is not semantic: without a decisive lexical anchor it must not
            # push a passage over the evidence threshold.
            if self._fallback_mode and lexical_score < 0.6:
                relevance_score = min(relevance_score, 0.44)
            if content_claim and not (content_claim & evidence_tokens) and not (content_claim & set(re.findall(r"\b[a-z0-9]{3,}\b", str(doc.get("title", "")).lower()))):
                relevance_score = min(relevance_score, 0.30)

            token_overlap_str = self._compute_token_overlap(claim, doc["text"])

            tech_details = ClaimTechnicalDetails(
                cosineSimilarity=cosine_bounded,
                tokenOverlap=token_overlap_str,
                model=self.model_name if not self._fallback_mode else "fallback-bow-faiss",
                faissIndexScore=round(float(score), 4)
            )

            item = RetrievedEvidenceItem(
                id=f"ev-{doc['id']}",
                claim=claim.strip(),
                retrievedEvidence=doc["text"],
                source=doc["source"],
                sourceType=doc.get("sourceType", "WHO ICD-11"),
                relevanceScore=relevance_score,
                technicalDetails=tech_details,
                category=doc.get("category"),
                icdCode=doc.get("icdCode")
            )
            results.append(item)

        return results
