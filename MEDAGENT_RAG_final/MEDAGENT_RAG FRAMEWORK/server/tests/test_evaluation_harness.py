"""
Tests for Held-Out Evaluation Dataset and Evaluation Harness
Verifies dataset integrity, evaluation metrics computation, hallucination reduction delta,
and the /api/analytics endpoints.
"""

import os
import json
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

from server.evaluation.dataset import HELD_OUT_EVALUATION_DATASET
from server.evaluation.eval_harness import run_evaluation
from server.main import app

client = TestClient(app)


def test_held_out_dataset_completeness():
    """
    Ensure the dataset has between 15-20 cases and valid fields.
    """
    assert len(HELD_OUT_EVALUATION_DATASET) >= 15, "Dataset must have at least 15 held-out cases"
    assert len(HELD_OUT_EVALUATION_DATASET) <= 20, "Dataset should not exceed 20 cases for fast CI"

    for case in HELD_OUT_EVALUATION_DATASET:
        assert "id" in case
        assert "caseNumber" in case
        assert "groundTruthIcd11" in case
        assert case["groundTruthIcd11"] in ("CA01", "5A11", "CA23", "8C01", "CA40", "CA00")
        assert "rawNote" in case
        assert len(case["rawNote"]) > 50


def test_eval_harness_execution_and_metrics():
    """
    Execute the evaluation harness and verify computed metrics.
    """
    results = run_evaluation()

    assert "summary" in results
    assert "hallucinationMetrics" in results
    assert "chapterDistribution" in results
    assert "perCaseResults" in results

    summary = results["summary"]
    assert summary["casesProcessed"] == len(HELD_OUT_EVALUATION_DATASET)
    assert summary["totalClaimsEvaluated"] > 20

    # Key requirement: prove hallucination rate reduction
    h_metrics = results["hallucinationMetrics"]
    assert h_metrics["preCorrectionRate"] > 0, "Pre-correction hallucination rate must be > 0%"
    assert h_metrics["postCorrectionRate"] <= h_metrics["preCorrectionRate"], "Post-correction rate must be <= pre-correction"
    assert h_metrics["reductionPercentage"] > 0, "Self-correction must reduce hallucination rate"

    # ICD-11 coding accuracy
    assert float(summary["icd11CodingAccuracy"].replace("%", "")) >= 70.0, "ICD-11 accuracy should exceed 70%"

    # Files generated
    eval_dir = Path(__file__).resolve().parent.parent / "evaluation"
    json_path = eval_dir / "eval_results.json"
    csv_path = eval_dir / "eval_results.csv"

    assert json_path.exists(), "eval_results.json must exist"
    assert csv_path.exists(), "eval_results.csv must exist"


def test_api_analytics_endpoint():
    """
    Test GET /api/analytics returns valid JSON schema.
    """
    response = client.get("/api/analytics")
    assert response.status_code == 200
    data = response.json()

    assert "summary" in data
    assert "hallucinationMetrics" in data
    assert "chapterDistribution" in data
    assert "confidenceDistribution" in data
    assert "evidenceSources" in data


def test_api_analytics_csv_endpoint():
    """
    Test GET /api/analytics/csv returns valid CSV stream.
    """
    response = client.get("/api/analytics/csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    text = response.text
    assert "caseId,caseNumber" in text
    assert "groundTruthIcd11" in text
    assert "predictedIcd11" in text
