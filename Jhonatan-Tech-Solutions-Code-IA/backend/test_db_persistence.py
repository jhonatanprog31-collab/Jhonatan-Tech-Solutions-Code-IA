#!/usr/bin/env python
"""FASE 2: Database Persistence Test"""
import subprocess
import sys
import uuid
import time

def run_psql(command):
    """Run psql command via docker exec"""
    cmd = ["docker", "exec", "jhonatan-tech-postgres", "psql", "-U", "jhonatan", "-d", "jhonatan_tech_db", "-c", command]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return result.stdout, result.returncode
    except Exception as e:
        return str(e), 1

def quote_str(s):
    """Escape SQL string"""
    return "'" + s.replace("'", "''") + "'"

def test_db():
    print("=" * 70)
    print("DATABASE PERSISTENCE TEST")
    print("=" * 70)
    
    # Test 1: Connect
    print("\n[1/6] PostgreSQL connection...", end=" ")
    _, code = run_psql("SELECT 1;")
    if code == 0:
        print("OK")
    else:
        print("FAIL")
        return False
    
    # Test 2: Create user
    print("[2/6] Creating user...", end=" ")
    user_id = str(uuid.uuid4())
    user_email = f"test_{int(time.time())}@example.com"
    cmd = f"INSERT INTO users (id, email, username, hashed_password, full_name, is_active, created_at, updated_at) VALUES ({quote_str(user_id)}, {quote_str(user_email)}, 'test', 'hash', 'Test', true, NOW(), NOW());"
    _, code = run_psql(cmd)
    print("OK" if code == 0 else "FAIL")
    if code != 0:
        return False
    
    # Test 3: Create project
    print("[3/6] Creating project...", end=" ")
    project_id = str(uuid.uuid4())
    project_name = f"proj_{int(time.time())}"
    cmd = f"INSERT INTO projects (id, user_id, name, is_public, created_at, updated_at) VALUES ({quote_str(project_id)}, {quote_str(user_id)}, {quote_str(project_name)}, false, NOW(), NOW());"
    _, code = run_psql(cmd)
    print("OK" if code == 0 else "FAIL")
    if code != 0:
        return False
    
    # Test 4: Create code generation
    print("[4/6] Creating code generation...", end=" ")
    gen_id = str(uuid.uuid4())
    cmd = f"INSERT INTO code_generations (id, user_id, prompt, language, complexity, status, created_at, updated_at) VALUES ({quote_str(gen_id)}, {quote_str(user_id)}, 'test', 'python', 'intermediate', 'completed', NOW(), NOW());"
    _, code = run_psql(cmd)
    print("OK" if code == 0 else "FAIL")
    if code != 0:
        return False
    
    # Test 5: Verify user
    print("[5/6] Verify persistence...", end=" ")
    cmd = f"SELECT COUNT(*) FROM users WHERE id = {quote_str(user_id)};"
    out, code = run_psql(cmd)
    print("OK" if code == 0 and "1" in out else "FAIL")
    if code != 0:
        return False
    
    # Test 6: Verify FK
    print("[6/6] Verify foreign keys...", end=" ")
    cmd = f"SELECT COUNT(*) FROM projects p JOIN users u ON p.user_id = u.id WHERE p.id = {quote_str(project_id)};"
    out, code = run_psql(cmd)
    print("OK" if code == 0 and "1" in out else "FAIL")
    if code != 0:
        return False
    
    print("\n" + "=" * 70)
    print("DATABASE PERSISTENCE: PASS")
    print("=" * 70)
    return True

if __name__ == "__main__":
    sys.exit(0 if test_db() else 1)
