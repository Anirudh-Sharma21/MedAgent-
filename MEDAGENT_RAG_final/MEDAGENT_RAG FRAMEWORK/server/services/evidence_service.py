"""Dynamic evidence for ANY diagnosis.

The bundled corpus only covers a handful of conditions, so for every other diagnosis the pipeline would have no
sources. This provider builds passages on demand:
  1. WHO ICD-11 category entry for the resolved code (always available, offline).
  2. PubMed guideline/review abstracts via NCBI E-utilities (no key; used when the network is reachable; cached).
The passages are added to the retrieval index so retrieval, NLI verification and the coding gate work unchanged.
"""
import json
import logging
import re
import threading
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from server.config import settings
from server.services.icd11_online import online_enabled

logger = logging.getLogger("medagent.evidence_service")
_CACHE = Path(__file__).resolve().parent.parent / "data" / "corpus" / ".pubmed_cache.json"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


class DynamicEvidenceProvider:
    def __init__(self, icd_service, cache_path: Optional[Path] = None, pubmed: Optional[bool] = None, max_articles: int = 3):
        self.icd = icd_service
        self.cache_path = Path(cache_path) if cache_path else _CACHE
        self.pubmed_flag = pubmed
        self.max_articles = max_articles
        self._cache: Dict[str, Any] = {}
        self._lock = threading.Lock()
        self._down_until = 0.0
        try:
            if self.cache_path.exists():
                self._cache = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except Exception:
            self._cache = {}

    # ------------------------------------------------------------ ICD entry
    def icd_entry_passage(self, diagnosis: str) -> Optional[Dict[str, Any]]:
        hits = self.icd.search_codes(diagnosis, limit=3)
        hits = [h for h in hits if h["matchScore"] >= settings.ICD_MIN_TERMINOLOGY_MATCH]
        if not hits:
            return None
        ent = self.icd.get_code(hits[0]["code"])
        if not ent:
            return None
        code, title = ent["code"], ent["title"]
        chapter = (ent.get("hierarchy") or {}).get("chapter", "")
        syns = [s for s in (ent.get("inclusion") or []) if s.lower() != title.lower()][:8]
        definition = ent.get("definition", "")
        if str(definition).startswith("ICD-11 MMS category"):
            definition = ""
        text = (f"Diagnosis of {title}: {title} is classified in the WHO ICD-11 Mortality and Morbidity Statistics (MMS) "
                f"under code {code}, {chapter}. {definition} "
                + (f"Equivalent terms classified here: {', '.join(syns)}. " if syns else "")
                + f"A documented diagnosis of {title} is coded {code}.").strip()
        terms = [title.lower(), diagnosis.lower()] + [s.lower() for s in syns]
        return {
            "id": f"dyn-icd-{_slug(code)}", "title": f"WHO ICD-11 {code} {title}", "text": text,
            "source": f"WHO ICD-11 MMS ({code} {title})", "sourceType": "WHO ICD-11",
            "category": chapter or "ICD-11", "icdCode": code, "dynamicTerms": terms,
        }

    # -------------------------------------------------------------- PubMed
    def _pubmed_enabled(self) -> bool:
        if self.pubmed_flag is not None:
            return self.pubmed_flag
        return online_enabled()

    def _fetch_pubmed(self, diagnosis: str) -> List[Dict[str, Any]]:
        timeout = settings.ICD_ONLINE_TIMEOUT
        ids: List[str] = []
        for term in (f'"{diagnosis}"[Title/Abstract] AND (guideline[pt] OR practice guideline[pt] OR review[pt]) AND hasabstract',
                     f'"{diagnosis}"[Title/Abstract] AND hasabstract'):
            r = requests.get(f"{EUTILS}/esearch.fcgi", params={"db": "pubmed", "term": term, "retmax": self.max_articles,
                                                                "retmode": "json", "sort": "relevance"}, timeout=timeout)
            r.raise_for_status()
            ids = r.json().get("esearchresult", {}).get("idlist", [])
            if ids:
                break
        if not ids:
            return []
        r = requests.get(f"{EUTILS}/efetch.fcgi", params={"db": "pubmed", "id": ",".join(ids), "retmode": "xml"}, timeout=timeout)
        r.raise_for_status()
        return self._parse_pubmed_xml(r.text)

    @staticmethod
    def _parse_pubmed_xml(xml_text: str) -> List[Dict[str, Any]]:
        out = []
        root = ET.fromstring(xml_text)
        for art in root.iter("PubmedArticle"):
            pmid = (art.findtext(".//MedlineCitation/PMID") or "").strip()
            title = "".join(art.find(".//ArticleTitle").itertext()).strip() if art.find(".//ArticleTitle") is not None else ""
            abstract = " ".join("".join(a.itertext()).strip() for a in art.findall(".//Abstract/AbstractText")).strip()
            journal = (art.findtext(".//Journal/Title") or "PubMed").strip()
            year = (art.findtext(".//JournalIssue/PubDate/Year") or art.findtext(".//ArticleDate/Year") or "").strip()
            if pmid and abstract:
                out.append({"pmid": pmid, "title": title, "abstract": abstract[:1400], "journal": journal, "year": year})
        return out

    def pubmed_passages(self, diagnosis: str) -> List[Dict[str, Any]]:
        if not self._pubmed_enabled() or time.time() < self._down_until:
            return []
        key = diagnosis.lower().strip()
        articles = self._cache.get(key)
        if articles is None:
            try:
                articles = self._fetch_pubmed(diagnosis)
            except Exception as exc:
                logger.info("PubMed evidence lookup unavailable: %s", exc)
                self._down_until = time.time() + 60
                return []
            with self._lock:
                self._cache[key] = articles
                try:
                    self.cache_path.parent.mkdir(parents=True, exist_ok=True)
                    self.cache_path.write_text(json.dumps(self._cache), encoding="utf-8")
                except Exception:
                    pass
        docs = []
        for a in articles:
            docs.append({
                "id": f"dyn-pmid-{a['pmid']}", "title": a["title"] or f"PubMed {a['pmid']}",
                "text": f"{a['title']}. {a['abstract']}",
                "source": f"PubMed PMID:{a['pmid']} ({a['journal']}{', ' + a['year'] if a['year'] else ''})",
                "sourceType": "PubMed", "category": "Literature", "icdCode": None,
                "dynamicTerms": [diagnosis.lower()],
            })
        return docs

    # --------------------------------------------------------------- public
    def build(self, diagnosis: str) -> List[Dict[str, Any]]:
        diagnosis = (diagnosis or "").strip()
        if not diagnosis:
            return []
        docs: List[Dict[str, Any]] = []
        entry = self.icd_entry_passage(diagnosis)
        if entry:
            docs.append(entry)
        docs.extend(self.pubmed_passages(diagnosis))
        return docs
