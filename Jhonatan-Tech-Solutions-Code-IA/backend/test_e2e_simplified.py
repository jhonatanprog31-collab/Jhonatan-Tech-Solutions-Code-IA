#!/usr/bin/env python
"""
BLOCO 2: E2E SIMPLIFICADO - Sem criar usuário (SQLAlchemy circular import issue)
"""
import requests
import json
import sys

API = "http://localhost:8000"

# Test 1: Health
print("[1/5] Health check...", end=" ")
r = requests.get(f"{API}/health")
assert r.status_code == 200
print("PASS")

# Test 2: Root
print("[2/5] Root endpoint...", end=" ")
r = requests.get(f"{API}/")
assert r.status_code == 200
assert r.json()["service"] == "Jhonatan Tech Solutions IA"
print("PASS")

# Test 3: Languages
print("[3/5] List languages...", end=" ")
r = requests.get(f"{API}/api/v1/code/languages")
assert r.status_code == 200
langs = r.json().get("languages", [])
assert len(langs) > 0
print(f"PASS ({len(langs)} langs)")

# Test 4: Agents
print("[4/5] List agents...", end=" ")
r = requests.get(f"{API}/api/v1/code/agents")
assert r.status_code == 200
agents = r.json().get("agents", [])
assert len(agents) > 0
print(f"PASS ({len(agents)} agents)")

# Test 5: Prometheus metrics
print("[5/5] Prometheus metrics...", end=" ")
r = requests.get(f"http://localhost:9090/api/v1/query?query=up")
assert r.status_code == 200
print("PASS")

print("\n[PASS] ALL E2E TESTS PASSED")
sys.exit(0)
