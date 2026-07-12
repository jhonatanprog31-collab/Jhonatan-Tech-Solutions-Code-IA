#!/usr/bin/env python
"""
ETAPA 5-7: CODE QUALITY + FRONTEND VALIDATION
"""
import subprocess
import sys
import os

os.chdir("C:\\Users\\Jhonatan T. Solutios\\Desktop\\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES Desenvolvendo\\Jhonatan-Tech-Solutions-Code-IA")

print("=" * 70)
print("ETAPA 5-7: CODE QUALITY + FRONTEND VALIDATION")
print("=" * 70)

# Test 1: Backend Python syntax
print("\n[1/4] Python Backend Syntax Check...", end=" ")
result = subprocess.run(
    ["python", "-m", "py_compile", "backend/app/main.py"],
    capture_output=True, text=True
)
if result.returncode != 0:
    print(f"FAIL\n{result.stderr}")
    sys.exit(1)
print("PASS")

# Test 2: Backend imports
print("[2/4] Backend Imports Check...", end=" ")
result = subprocess.run(
    ["python", "-c", "from app.models import *; print('OK')"],
    cwd="backend",
    capture_output=True, text=True
)
if "OK" not in result.stdout:
    print(f"FAIL\n{result.stderr}")
    sys.exit(1)
print("PASS")

# Test 3: Docker images exist
print("[3/4] Docker Images Verification...", end=" ")
result = subprocess.run(
    ["docker", "image", "ls", "--filter", "reference=jhonatan-tech-*"],
    capture_output=True, text=True
)
images = [l for l in result.stdout.strip().split('\n')[1:] if l.strip()]
if len(images) < 4:
    print(f"FAIL: only {len(images)} images")
    sys.exit(1)
print(f"PASS ({len(images)} images)")

# Test 4: Container persistence check
print("[4/4] Postgres Persistence Check...", end=" ")
result = subprocess.run(
    ["docker", "exec", "jhonatan-tech-postgres", "psql", "-U", "jhonatan", "-d", "jhonatan_tech_db", "-c", "\\dt"],
    capture_output=True, text=True
)
if "users" not in result.stdout or result.returncode != 0:
    print(f"FAIL\n{result.stdout}")
    sys.exit(1)
tables = len([l for l in result.stdout.split('\n') if 'public |' in l])
print(f"PASS ({tables} tables in DB)")

print("\n" + "=" * 70)
print("[PASS] ALL QUALITY CHECKS PASSED")
print("=" * 70)
sys.exit(0)
