# -*- coding: utf-8 -*-
"""Java Agent"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class JavaAgent(BaseAgent):
    """Agente especializado en Java"""
    
    def __init__(self):
        super().__init__("JavaAgent", "java", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        
        code = f'''public class Solution {{
    /**
     * {prompt}
     */
    public static String myFunction(int arg1, String arg2) {{
        if (arg1 == 0 || arg2 == null || arg2.isEmpty()) {{
            throw new IllegalArgumentException("Invalid arguments");
        }}
        
        return String.format("Result: %d, %s", arg1, arg2);
    }}
    
    public static void main(String[] args) {{
        try {{
            String result = myFunction(42, "test");
            System.out.println(result);
        }} catch (IllegalArgumentException e) {{
            System.err.println("Error: " + e.getMessage());
        }}
    }}
}}
'''
        
        self.log_request(prompt, {"status": "success"})
        return {
            "code": code,
            "language": "java",
            "complexity": complexity,
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        return {
            "has_documentation": "/**" in code,
            "has_error_handling": "try" in code and "catch" in code,
            "classes_count": code.count("public class "),
            "methods_count": code.count("public "),
            "imports_count": code.count("import "),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "method": "public static String method(String arg) { return arg; }",
            "class": "public class MyClass { }",
            "interface": "public interface MyInterface { void method(); }",
            "exception": "throw new Exception(\"message\");",
            "array": "int[] array = new int[10];"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Use meaningful variable names",
            "Write JavaDoc for public methods",
            "Handle checked exceptions",
            "Use generics for type safety",
            "Follow Java naming conventions",
            "Use interfaces for abstraction",
            "Avoid null values (use Optional)",
            "Use StringBuilder for string concatenation",
            "Implement equals() and hashCode()",
            "Use try-with-resources for resource management"
        ]
