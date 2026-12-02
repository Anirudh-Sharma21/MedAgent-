"""Quick command-line check: python -m server.cli "your clinical note text"  (or pipe a note on stdin)."""
import sys
from server.orchestrator import SelfCorrectionOrchestrator


def main():
    note = " ".join(sys.argv[1:]) or sys.stdin.read()
    r = SelfCorrectionOrchestrator().process(note)
    i = r["icd11"]
    print(f"Diagnosis coded : {i.diagnosisQuery}")
    print(f"ICD-11 code     : {i.suggestedCode} - {i.title}")
    print(f"Status          : {i.status} (confidence {i.confidence}%, source: {i.codeSource})")
    print(f"Chapter         : {i.hierarchy.chapter}")
    for a in i.alternativeCodes or []:
        print(f"  alt {a.code:8s} {a.title}")


if __name__ == "__main__":
    main()
