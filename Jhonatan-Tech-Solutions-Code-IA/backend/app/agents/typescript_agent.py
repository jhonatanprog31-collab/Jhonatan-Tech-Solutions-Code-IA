# -*- coding: utf-8 -*-
"""TypeScript Agent"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class TypeScriptAgent(BaseAgent):
    """Agente especializado en TypeScript"""
    
    def __init__(self):
        super().__init__("TypeScriptAgent", "typescript", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        
        code = f'''/**
 * {prompt}
 */

interface IResult {{
    success: boolean;
    data?: string;
    error?: string;
}}

class Solution {{
    public static myFunction(arg1: number, arg2: string): IResult {{
        if (!arg1 || !arg2) {{
            return {{ success: false, error: 'Invalid arguments' }};
        }}
        
        return {{
            success: true,
            data: `Result: ${{arg1}}, ${{arg2}}`
        }};
    }}
}}

async function main(): Promise<void> {{
    try {{
        const result = Solution.myFunction(42, 'test');
        if (result.success) {{
            console.log(result.data);
        }} else {{
            console.error(result.error);
        }}
    }} catch (error) {{
        console.error('Error:', error);
    }}
}}

main();

export default Solution;
'''
        
        self.log_request(prompt, {"status": "success"})
        return {
            "code": code,
            "language": "typescript",
            "complexity": complexity,
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        return {
            "has_documentation": "/**" in code,
            "has_interfaces": "interface " in code,
            "has_types": ":" in code,
            "has_async": "async" in code or "Promise" in code,
            "classes_count": code.count("class "),
            "functions_count": code.count("function ") + code.count("=>"),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "function": "function myFunc(arg: string): string { return arg; }",
            "interface": "interface IMyInterface { method(): void; }",
            "class": "class MyClass { }",
            "async": "async function myFunc(): Promise<string> { return 'result'; }",
            "generic": "function identity<T>(arg: T): T { return arg; }"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Use strict mode with tsconfig.json",
            "Define interfaces for data structures",
            "Use proper type annotations",
            "Leverage generics for reusable code",
            "Use async/await for asynchronous operations",
            "Implement error handling with try-catch",
            "Use enums for fixed values",
            "Follow naming conventions (camelCase)",
            "Use decorators for cross-cutting concerns",
            "Write tests with Jest or Mocha"
        ]
