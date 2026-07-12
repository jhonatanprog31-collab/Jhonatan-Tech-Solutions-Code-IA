#!/usr/bin/env python
"""FASE 3: LLM Real Integration Test"""
import os
import sys
import asyncio
import json
from typing import List, Tuple

def detect_llm_providers() -> List[Tuple[str, bool]]:
    """Detect available LLM providers from environment"""
    
    print("=" * 70)
    print("LLM PROVIDER DETECTION")
    print("=" * 70 + "\n")
    
    providers = [
        ("OpenAI (GPT-4/3.5)", "OPENAI_API_KEY"),
        ("Anthropic Claude", "ANTHROPIC_API_KEY"),
        ("Google Gemini", "GOOGLE_API_KEY"),
        ("Ollama (Local)", None),  # No env var needed
    ]
    
    available = []
    
    for provider_name, env_var in providers:
        if env_var is None:
            # Ollama - check if running
            print(f"[DETECT] {provider_name}...", end=" ")
            try:
                import requests
                response = requests.get("http://localhost:11434/api/tags", timeout=2)
                if response.status_code == 200:
                    print("OK (available locally)")
                    available.append((provider_name, True))
                else:
                    print("NOT RUNNING")
                    available.append((provider_name, False))
            except:
                print("NOT AVAILABLE")
                available.append((provider_name, False))
        else:
            # Cloud provider
            print(f"[DETECT] {provider_name}...", end=" ")
            if os.getenv(env_var):
                key_preview = os.getenv(env_var)[:10] + "..."
                print(f"OK (key: {key_preview})")
                available.append((provider_name, True))
            else:
                print("NO KEY CONFIGURED")
                available.append((provider_name, False))
    
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    active = [p for p, available_flag in available if available_flag]
    if active:
        print(f"\nAvailable LLM providers ({len(active)}):")
        for provider, _ in available:
            if os.getenv("OPENAI_API_KEY") if "OpenAI" in provider else os.getenv("ANTHROPIC_API_KEY") if "Claude" in provider else os.getenv("GOOGLE_API_KEY") if "Gemini" in provider else False:
                print(f"  ✓ {provider}")
        print(f"\nStatus: HUMAN_ACTION_REQUIRED")
        print(f"To proceed with FASE 3-6, configure at least one LLM provider:")
        print(f"\n  export OPENAI_API_KEY='sk-...'")
        print(f"  # or")
        print(f"  export ANTHROPIC_API_KEY='sk-ant-...'")
        print(f"  # or")
        print(f"  # Start Ollama locally: ollama run mistral")
    else:
        print(f"\nNo LLM providers configured.")
        print(f"\nStatus: HUMAN_ACTION_REQUIRED (External dependency)")
        print(f"\nConfigure one provider to enable:")
        print(f"  • Real code generation (FASE 3+)")
        print(f"  • End-to-end testing")
        print(f"  • Product validation")
    
    return available

if __name__ == "__main__":
    providers = detect_llm_providers()
    has_llm = any(available for _, available in providers)
    print(f"\nResult: {'AVAILABLE' if has_llm else 'BLOCKED_EXTERNAL'}")
    sys.exit(0)
