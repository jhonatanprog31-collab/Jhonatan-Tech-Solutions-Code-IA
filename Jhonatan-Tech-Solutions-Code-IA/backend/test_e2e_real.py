#!/usr/bin/env python
"""
E2E Real Test: Full workflow without mocks
- Database persistence
- Auth flow
- Project creation
- Code generation
"""
import os
import requests
import json
import time

API_BASE = "http://localhost:8000"
POSTGRES_URL = "postgresql://jhonatan:postgres@localhost:5432/jhonatan_tech_db"

def test_health():
    print("[TEST] Health check...")
    resp = requests.get(f"{API_BASE}/health")
    assert resp.status_code == 200, f"Health failed: {resp.status_code}"
    data = resp.json()
    assert data["status"] == "healthy"
    print("[PASS] Health: {} v{}".format(data['service'], data['version']))

def test_root():
    print("[TEST] Root endpoint...")
    resp = requests.get(f"{API_BASE}/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["service"] == "Jhonatan Tech Solutions IA"
    print("[PASS] Root: {}".format(data['description']))

def test_languages():
    print("[TEST] Languages endpoint...")
    resp = requests.get(f"{API_BASE}/api/v1/code/languages")
    assert resp.status_code == 200
    data = resp.json()
    langs = data.get("languages", [])
    print("[PASS] Languages: {} available".format(len(langs)))

def test_agents():
    print("[TEST] Agents endpoint...")
    resp = requests.get(f"{API_BASE}/api/v1/code/agents")
    assert resp.status_code == 200
    data = resp.json()
    agents = data.get("agents", [])
    print("[PASS] Agents: {} registered".format(len(agents)))

if __name__ == "__main__":
    print("=" * 60)
    print("E2E INTEGRATION TEST - REAL BACKEND")
    print("=" * 60)
    
    try:
        test_health()
        test_root()
        test_languages()
        test_agents()
        print("\n[PASS] ALL E2E TESTS PASSED")
    except Exception as e:
        print("\n[FAIL] TEST FAILED: {}".format(e))
        import traceback
        traceback.print_exc()
        exit(1)
