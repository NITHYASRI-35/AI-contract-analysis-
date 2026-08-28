"""
End-to-End Test for the Contract Analysis System.

Tests the full flow:
  1. Health check
  2. Upload contract v1 (JSON)
  3. Extract clauses for v1
  4. Upload contract v2 (JSON, same name → new version)
  5. Extract clauses for v2
  6. Compare v1 vs v2
"""

import sys
import os
import json

# Add backend directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set environment before importing app
os.environ.setdefault("LLM_PROVIDER", "mock")

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Resolve test data paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V1_PATH = os.path.join(BASE_DIR, "test_data", "contract_v1.json")
V2_PATH = os.path.join(BASE_DIR, "test_data", "contract_v2.json")

def separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def run_tests():
    separator("End-to-End Test — Contract Analysis System")

    import uuid
    test_contract_name = f"MSA Contract {uuid.uuid4().hex[:8]}"

    # ── Step 1: Health Check ──────────────────────────────────────
    separator("Step 1: Health Check")
    resp = client.get("/api/health")
    print(f"  Status: {resp.status_code}")
    print(f"  Body:   {resp.json()}")
    assert resp.status_code == 200, f"Health check failed: {resp.text}"
    print("  ✅ Health check passed")

    # ── Step 2: Upload Contract V1 ────────────────────────────────
    separator("Step 2: Upload Contract V1")
    with open(V1_PATH, "rb") as f:
        resp = client.post(
            "/api/contracts/upload",
            data={
                "name": test_contract_name,
                "doc_type": "standalone",
                "version_label": "v1.0",
            },
            files={"file": ("contract_v1.json", f, "application/json")},
        )
    print(f"  Status: {resp.status_code}")
    data = resp.json()
    print(f"  Body:   {json.dumps(data, indent=2)}")
    assert resp.status_code == 200, f"Upload V1 failed: {resp.text}"
    contract_id = data["contract_id"]
    version_id_v1 = data["version_id"]
    print(f"  ✅ V1 uploaded — contract={contract_id}, version={version_id_v1}")

    # ── Step 3: Extract Clauses for V1 ────────────────────────────
    separator("Step 3: Extract Clauses for V1")
    resp = client.post(f"/api/analysis/extract/{version_id_v1}")
    print(f"  Status: {resp.status_code}")
    data = resp.json()
    print(f"  Body:   {json.dumps(data, indent=2)}")
    assert resp.status_code == 200, f"Extraction V1 failed: {resp.text}"
    clause_count_v1 = data["clause_count"]
    print(f"  ✅ V1 extraction done — {clause_count_v1} clauses extracted")

    # Verify we can retrieve clauses
    resp = client.get(f"/api/analysis/clauses/{version_id_v1}")
    clauses_v1 = resp.json()
    print(f"  Retrieved {clauses_v1['total']} clauses via GET")

    # ── Step 4: Upload Contract V2 ────────────────────────────────
    separator("Step 4: Upload Contract V2 (same name → new version)")
    with open(V2_PATH, "rb") as f:
        resp = client.post(
            "/api/contracts/upload",
            data={
                "name": test_contract_name,
                "doc_type": "standalone",
                "version_label": "v2.0",
            },
            files={"file": ("contract_v2.json", f, "application/json")},
        )
    print(f"  Status: {resp.status_code}")
    data = resp.json()
    print(f"  Body:   {json.dumps(data, indent=2)}")
    assert resp.status_code == 200, f"Upload V2 failed: {resp.text}"
    version_id_v2 = data["version_id"]
    assert data["version_number"] == 2, f"Expected version 2, got {data['version_number']}"
    print(f"  ✅ V2 uploaded — version={version_id_v2}, version_number=2")

    # ── Step 5: Extract Clauses for V2 ────────────────────────────
    separator("Step 5: Extract Clauses for V2")
    resp = client.post(f"/api/analysis/extract/{version_id_v2}")
    print(f"  Status: {resp.status_code}")
    data = resp.json()
    print(f"  Body:   {json.dumps(data, indent=2)}")
    assert resp.status_code == 200, f"Extraction V2 failed: {resp.text}"
    clause_count_v2 = data["clause_count"]
    print(f"  ✅ V2 extraction done — {clause_count_v2} clauses extracted")

    # ── Step 6: Compare V1 vs V2 ──────────────────────────────────
    separator("Step 6: Compare V1 vs V2")
    resp = client.post(
        "/api/comparison/compare",
        json={
            "version_a_id": version_id_v1,
            "version_b_id": version_id_v2,
        },
    )
    print(f"  Status: {resp.status_code}")
    data = resp.json()
    print(f"  Body:   {json.dumps(data, indent=2)}")
    assert resp.status_code == 200, f"Comparison failed: {resp.text}"

    print(f"\n  📊 Comparison Summary:")
    print(f"     Total Changes:      {data['total_changes']}")
    print(f"     Substantive:        {data['substantive_changes']}")
    print(f"     Cosmetic:           {data['cosmetic_changes']}")
    print(f"     Additions:          {data.get('additions', 0)}")
    print(f"     Deletions:          {data.get('deletions', 0)}")
    print(f"     Modifications:      {data.get('modifications', 0)}")

    if data.get("changes"):
        print(f"\n  📝 Change Details:")
        for i, change in enumerate(data["changes"], 1):
            print(f"     {i}. [{change['change_type'].upper()}] "
                  f"{'⚠️ Substantive' if change.get('is_substantive') else '✨ Cosmetic'}")
            if change.get("explanation"):
                print(f"        → {change['explanation'][:100]}")

    print(f"\n  ✅ Comparison completed successfully!")

    # ── Step 7: List Contracts ────────────────────────────────────
    separator("Step 7: Verify — List All Contracts")
    resp = client.get("/api/contracts/")
    data = resp.json()
    print(f"  Total contracts: {data['total']}")
    for c in data["contracts"]:
        print(f"    • {c['name']} ({c['file_type']}) — {len(c['versions'])} version(s)")

    separator("🎉 ALL E2E TESTS PASSED!")

if __name__ == "__main__":
    run_tests()
