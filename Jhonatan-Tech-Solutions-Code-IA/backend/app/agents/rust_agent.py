# -*- coding: utf-8 -*-
"""Rust Agent"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class RustAgent(BaseAgent):
    """Agente especializado en Rust"""
    
    def __init__(self):
        super().__init__("RustAgent", "rust", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        
        code = f'''/// {prompt}
use std::result::Result;

fn my_function(arg1: i32, arg2: &str) -> Result<String, String> {{
    if arg1 == 0 || arg2.is_empty() {{
        return Err("Invalid arguments".to_string());
    }}
    
    Ok(format!("Result: {{}}, {{}}", arg1, arg2))
}}

#[tokio::main]
async fn main() {{
    match my_function(42, "test") {{
        Ok(result) => println!("{{}}", result),
        Err(e) => eprintln!("Error: {{}}", e),
    }}
}}

#[cfg(test)]
mod tests {{
    use super::*;
    
    #[test]
    fn test_my_function() {{
        let result = my_function(42, "test");
        assert!(result.is_ok());
    }}
}}
'''
        
        self.log_request(prompt, {"status": "success"})
        return {
            "code": code,
            "language": "rust",
            "complexity": complexity,
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        return {
            "has_documentation": "///" in code,
            "has_error_handling": "Result" in code or "Option" in code,
            "has_tests": "#[test]" in code,
            "functions_count": code.count("fn "),
            "modules_count": code.count("mod "),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "function": "fn my_func(arg: i32) -> i32 { arg }",
            "struct": "struct MyStruct { field: String }",
            "trait": "trait MyTrait { fn method(&self); }",
            "result": "Result<T, E>",
            "option": "Option<T>"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Use snake_case for function names",
            "Leverage Rust's type system",
            "Use Result and Option instead of null",
            "Follow the ownership rules",
            "Use iterators instead of loops",
            "Write doc tests",
            "Use pattern matching",
            "Prefer immutability by default",
            "Use cargo for package management",
            "Follow Rust naming conventions"
        ]
