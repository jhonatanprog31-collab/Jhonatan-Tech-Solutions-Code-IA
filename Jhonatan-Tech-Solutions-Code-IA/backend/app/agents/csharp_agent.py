# -*- coding: utf-8 -*-
"""C# Agent"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class CSharpAgent(BaseAgent):
    """Agente especializado en C#"""
    
    def __init__(self):
        super().__init__("CSharpAgent", "csharp", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        
        code = f'''using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;

namespace MyApplication
{{
    /// <summary>
    /// {prompt}
    /// </summary>
    public class Solution
    {{
        public static string MyFunction(int arg1, string arg2)
        {{
            if (arg1 == 0 || string.IsNullOrEmpty(arg2))
                throw new ArgumentException("Invalid arguments");
            
            return $"Result: {{arg1}}, {{arg2}}";
        }}
        
        public static async Task Main(string[] args)
        {{
            try
            {{
                var result = await Task.Run(() => MyFunction(42, "test"));
                Console.WriteLine(result);
            }}
            catch (ArgumentException ex)
            {{
                Console.Error.WriteLine($"Error: {{ex.Message}}");
            }}
        }}
    }}
}}
'''
        
        self.log_request(prompt, {"status": "success"})
        return {
            "code": code,
            "language": "csharp",
            "complexity": complexity,
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        return {
            "has_documentation": "///" in code,
            "has_async": "async" in code or "await" in code,
            "has_error_handling": "try" in code and "catch" in code,
            "classes_count": code.count("public class "),
            "methods_count": code.count("public "),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "method": "public static string Method(string arg) { return arg; }",
            "class": "public class MyClass { }",
            "property": "public string Property { get; set; }",
            "async": "public async Task<string> AsyncMethod() { return await Task.FromResult(\"result\"); }",
            "linq": "var result = list.Where(x => x.IsActive).ToList();"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Use PascalCase for class and method names",
            "Write XML documentation comments",
            "Use async/await for I/O operations",
            "Implement IDisposable for resource management",
            "Use LINQ for collection queries",
            "Prefer null-coalescing operator (??)",
            "Use string interpolation instead of concatenation",
            "Implement proper exception handling",
            "Use dependency injection",
            "Write unit tests with NUnit or xUnit"
        ]
