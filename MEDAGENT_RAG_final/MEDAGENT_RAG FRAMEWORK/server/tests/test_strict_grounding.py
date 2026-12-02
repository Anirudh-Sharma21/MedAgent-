from server.services.clinical_safety_gate import confidence_label, evidence_gate

def test_confidence_labels():
    assert confidence_label(22)=="Low"
    assert confidence_label(50)=="Moderate"
    assert confidence_label(80)=="High"

def test_negative_asthma_is_blocked():
    r=evidence_gate(note="No known history of asthma. Clear breath sounds. No wheezing.", diagnosis="Asthma", confidence=90, verification_status="SUPPORTED", evidence_count=2, max_relevance=.9)
    assert r["recommend_code"] is False
    assert r["requires_review"] is True

def test_weak_evidence_is_blocked():
    r=evidence_gate(note="HbA1c 8.2%. Fasting glucose 168 mg/dL.", diagnosis="Type 2 diabetes mellitus", confidence=90, verification_status="SUPPORTED", evidence_count=1, max_relevance=.2)
    assert r["recommend_code"] is False
