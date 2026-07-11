# -*- coding: utf-8 -*-
"""Go Agent - Especialista en generación de código Go"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class GoAgent(BaseAgent):
    """Agente especializado en Go"""
    
    def __init__(self):
        super().__init__("GoAgent", "go", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        
        code = f'''package main

import (
    "fmt"
    "log"
    "context"
)

// {prompt}
func myFunction(arg1 int, arg2 string) (string, error) {{
    if arg1 == 0 || arg2 == "" {{
        return "", fmt.Errorf("invalid arguments")
    }}
    result := fmt.Sprintf("Result: %d, %s", arg1, arg2)
    return result, nil
}}

func main() {{
    result, err := myFunction(42, "test")
    if err != nil {{
        log.Fatal(err)
    }}
    fmt.Println(result)
}}
'''
        
        self.log_request(prompt, {"status": "success"})
        return {
            "code": code,
            "language": "go",
            "complexity": complexity,
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        return {
            "has_error_handling": "error" in code,
            "has_goroutines": "go " in code or "goroutine" in code,
            "has_channels": "chan " in code,
            "functions_count": code.count("func "),
            "imports_count": code.count("import"),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "function": "func myFunc(arg int) string { return \"result\" }",
            "struct": "type MyStruct struct { Field string }",
            "interface": "type MyInterface interface { Method() error }",
            "goroutine": "go myFunc()",
            "channel": "ch := make(chan int)"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Handle errors explicitly",
            "Use interfaces for abstraction",
            "Follow naming conventions (camelCase)",
            "Use goroutines for concurrency",
            "Close channels when done",
            "Use defer for cleanup",
            "Avoid global variables",
            "Write clear comments",
            "Use sync.WaitGroup for goroutine coordination",
            "Test with table-driven tests"
        ]
