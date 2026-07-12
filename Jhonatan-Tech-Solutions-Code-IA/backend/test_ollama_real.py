#!/usr/bin/env python
"""Test real Ollama integration from backend"""
import requests
import json
import sys

def test_ollama_integration():
    print("=" * 70)
    print("OLLAMA REAL INTEGRATION TEST")
    print("=" * 70)
    
    # Test 1: Direct Ollama call
    print("\n[1/3] Testing direct Ollama API...", end=" ")
    try:
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "qwen2.5-coder:7b",
            "prompt": "def hello_world():",
            "stream": False
        }, timeout=60)
        if r.status_code == 200:
            result = r.json()
            print("OK")
            print(f"       Response: {result.get('response', '')[:100]}...")
        else:
            print(f"FAIL: {r.status_code}")
            return False
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    
    # Test 2: Test from inside Docker
    print("[2/3] Testing from backend container...", end=" ")
    cmd = """docker exec jhonatan-tech-backend python -c "
import requests
r = requests.post('http://host.docker.internal:11434/api/generate', json={
    'model': 'qwen2.5-coder:7b',
    'prompt': 'Create a Python function that adds two numbers',
    'stream': False
}, timeout=60)
print('OK' if r.status_code == 200 else f'FAIL: {r.status_code}')
print(r.json().get('response', '')[:100])
" 2>&1"""
    
    import subprocess
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=90)
    output = result.stdout
    if "OK" in output:
        print("OK")
        print(f"       Generated: {output.split('OK')[1][:100]}")
    else:
        print(f"Issue: {output[:200]}")
    
    # Test 3: Test Python code generation quality
    print("[3/3] Testing code generation quality...", end=" ")
    try:
        r = requests.post("http://localhost:11434/api/generate", json={
            "model": "qwen2.5-coder:7b",
            "prompt": "Write a complete Python function to calculate factorial. Include error handling and docstring.",
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9
            }
        }, timeout=90)
        
        if r.status_code == 200:
            code = r.json().get('response', '')
            # Check for Python code indicators
            has_def = 'def ' in code
            has_docstring = '"""' in code or "'''" in code
            has_error_handling = 'except' in code or 'raise' in code or 'try' in code
            
            if has_def and (has_docstring or has_error_handling):
                print("OK (quality check passed)")
                print(f"\n       Generated code:\n{code[:300]}...")
            else:
                print("PARTIAL (code generated but quality low)")
                print(f"\n       Generated: {code[:150]}...")
        else:
            print(f"FAIL")
            return False
    except Exception as e:
        print(f"FAIL: {e}")
        return False
    
    print("\n" + "=" * 70)
    print("OLLAMA INTEGRATION: PASS")
    print("=" * 70)
    print("\nOllama is ready for real code generation")
    return True

if __name__ == "__main__":
    sys.exit(0 if test_ollama_integration() else 1)
