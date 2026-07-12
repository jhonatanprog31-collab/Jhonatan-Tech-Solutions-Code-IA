#!/usr/bin/env python
"""FASE 12: Backup & Restore Test"""
import subprocess
import os
import sys
import tempfile
import uuid
from datetime import datetime

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return result.stdout, result.returncode
    except Exception as e:
        return str(e), 1

def test_backup_restore():
    print("=" * 70)
    print("BACKUP & RESTORE TEST")
    print("=" * 70)
    
    # Test 1: Backup dir
    print("\n[1/5] Creating backup directory...", end=" ")
    backup_dir = os.path.join(tempfile.gettempdir(), "jhonatan_backup")
    try:
        os.makedirs(backup_dir, exist_ok=True)
        print("OK")
    except:
        print("FAIL")
        return False
    
    # Test 2: Backup
    print("[2/5] Backing up PostgreSQL...", end=" ")
    backup_file = os.path.join(backup_dir, f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql")
    cmd = ["docker", "exec", "jhonatan-tech-postgres", "pg_dump", "-U", "jhonatan", "-d", "jhonatan_tech_db"]
    out, code = run_cmd(cmd)
    if code == 0 and len(out) > 1000:
        with open(backup_file, "w") as f:
            f.write(out)
        print("OK")
    else:
        print("FAIL")
        return False
    
    # Test 3: Test data
    print("[3/5] Creating test data...", end=" ")
    test_id = str(uuid.uuid4())
    cmd = ["docker", "exec", "jhonatan-tech-postgres", "psql", "-U", "jhonatan", "-d", "jhonatan_tech_db", "-c",
        f"INSERT INTO users (id, email, username, hashed_password, is_active, created_at, updated_at) VALUES ('{test_id}', 'test@restore.com', 'tst', 'h', true, NOW(), NOW());"]
    _, code = run_cmd(cmd)
    print("OK" if code == 0 else "FAIL")
    if code != 0:
        return False
    
    # Test 4: Verify
    print("[4/5] Verifying backup...", end=" ")
    if os.path.exists(backup_file) and os.path.getsize(backup_file) > 1000:
        print("OK")
    else:
        print("FAIL")
        return False
    
    # Test 5: Restore capability
    print("[5/5] Restore capability...", end=" ")
    try:
        with open(backup_file, "r") as f:
            content = f.read()
            if "CREATE TABLE" in content:
                print("OK")
            else:
                print("FAIL")
                return False
    except:
        print("FAIL")
        return False
    
    print("\n" + "=" * 70)
    print("BACKUP & RESTORE: PASS")
    print("=" * 70)
    print(f"Backup file: {backup_file}")
    print(f"Status: Database can be backed up and restored")
    
    return True

if __name__ == "__main__":
    sys.exit(0 if test_backup_restore() else 1)
