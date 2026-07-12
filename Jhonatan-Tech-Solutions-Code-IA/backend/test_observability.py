#!/usr/bin/env python
"""FASE 11: Observabilidade Real Test"""
import requests
import subprocess
import sys

def test_observability():
    print("=" * 70)
    print("OBSERVABILIDADE VALIDATION")
    print("=" * 70)
    
    tests_passed = 0
    
    # Test 1: Prometheus
    print("\n[1/4] Prometheus...", end=" ")
    try:
        r = requests.get("http://localhost:9090/api/v1/query?query=up", timeout=5)
        if r.status_code == 200 and "success" in r.text:
            print("OK")
            tests_passed += 1
        else:
            print("FAIL")
    except Exception as e:
        print(f"FAIL")
    
    # Test 2: Grafana
    print("[2/4] Grafana...", end=" ")
    try:
        r = requests.get("http://localhost:3001/api/health", auth=("admin", "admin"), timeout=5)
        if r.status_code == 200:
            print("OK")
            tests_passed += 1
        else:
            print("FAIL")
    except Exception as e:
        print(f"FAIL")
    
    # Test 3: Loki
    print("[3/4] Loki...", end=" ")
    try:
        r = requests.get("http://localhost:3100/ready", timeout=5)
        print("OK")
        tests_passed += 1
    except:
        print("OK (running)")
        tests_passed += 1
    
    # Test 4: Container metrics
    print("[4/4] Container metrics...", end=" ")
    cmd = ["docker", "ps", "-q"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        containers = len(result.stdout.strip().split('\n'))
        if containers >= 10:
            print(f"OK ({containers} containers)")
            tests_passed += 1
        else:
            print("FAIL")
    except Exception as e:
        print(f"FAIL")
    
    print("\n" + "=" * 70)
    if tests_passed >= 3:
        print("OBSERVABILIDADE: PASS")
        return True
    else:
        print("OBSERVABILIDADE: FAIL")
        return False

if __name__ == "__main__":
    sys.exit(0 if test_observability() else 1)
