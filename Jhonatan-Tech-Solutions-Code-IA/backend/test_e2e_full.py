#!/usr/bin/env python
"""
BLOCO 2: E2E REAL TEST - Full workflow
"""
import requests
import json
import time
import sys

API = "http://localhost:8000"

# Test 1: Health
print("[1/7] Health check...", end=" ")
r = requests.get(f"{API}/health")
assert r.status_code == 200, f"FAIL: {r.status_code}"
print("PASS")

# Test 2: Register user
print("[2/7] User registration...", end=" ")
r = requests.post(f"{API}/api/v1/auth/register", json={
    "email": "test@example.com",
    "username": "testuser123",
    "password": "Test12345!",
    "full_name": "Test User"
})
if r.status_code != 201:
    print(f"FAIL: {r.status_code} - {r.text[:100]}")
    sys.exit(1)
user_id = r.json().get("id")
print("PASS")

# Test 3: Login
print("[3/7] User login...", end=" ")
r = requests.post(f"{API}/api/v1/auth/login", json={
    "email": "test@example.com",
    "password": "Test12345!"
})
if r.status_code != 200:
    print(f"FAIL: {r.status_code}")
    sys.exit(1)
token = r.json().get("access_token")
headers = {"Authorization": f"Bearer {token}"}
print("PASS")

# Test 4: Get profile
print("[4/7] Get user profile...", end=" ")
r = requests.get(f"{API}/api/v1/auth/me", headers=headers)
assert r.status_code == 200, f"FAIL: {r.status_code}"
print("PASS")

# Test 5: List languages
print("[5/7] List languages...", end=" ")
r = requests.get(f"{API}/api/v1/code/languages")
assert r.status_code == 200, f"FAIL: {r.status_code}"
langs = r.json().get("languages", [])
assert len(langs) > 0, "FAIL: No languages"
print(f"PASS ({len(langs)} langs)")

# Test 6: List agents
print("[6/7] List agents...", end=" ")
r = requests.get(f"{API}/api/v1/code/agents")
assert r.status_code == 200, f"FAIL: {r.status_code}"
agents = r.json().get("agents", [])
assert len(agents) > 0, "FAIL: No agents"
print(f"PASS ({len(agents)} agents)")

# Test 7: Code generation
print("[7/7] Initiate code generation...", end=" ")
r = requests.post(f"{API}/api/v1/code/generate", 
    json={
        "prompt": "Create a simple hello world function",
        "language": "python",
        "complexity": "beginner"
    },
    headers=headers
)
if r.status_code != 202:
    print(f"FAIL: {r.status_code} - {r.text[:100]}")
    sys.exit(1)
generation_id = r.json().get("id")
print("PASS")

print("\n✓ ALL E2E TESTS PASSED")
print(f"  - User: {user_id}")
print(f"  - Generation: {generation_id}")
sys.exit(0)
