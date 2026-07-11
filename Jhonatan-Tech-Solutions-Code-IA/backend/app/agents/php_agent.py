# -*- coding: utf-8 -*-
"""PHP Agent"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class PHPAgent(BaseAgent):
    """Agente especializado en PHP"""
    
    def __init__(self):
        super().__init__("PHPAgent", "php", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        
        code = f'''<?php
/**
 * {prompt}
 */

namespace MyApplication;

class Solution {{
    /**
     * My function
     *
     * @param int $arg1 First argument
     * @param string $arg2 Second argument
     * @return string Result
     * @throws \\InvalidArgumentException
     */
    public static function myFunction(int $arg1, string $arg2): string {{
        if ($arg1 === 0 || empty($arg2)) {{
            throw new \\InvalidArgumentException('Invalid arguments');
        }}
        
        return sprintf('Result: %d, %s', $arg1, $arg2);
    }}
}}

// Usage
try {{
    $result = Solution::myFunction(42, 'test');
    echo $result;
}} catch (\\InvalidArgumentException $e) {{
    error_log("Error: " . $e->getMessage());
}}
?>
'''
        
        self.log_request(prompt, {"status": "success"})
        return {
            "code": code,
            "language": "php",
            "complexity": complexity,
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        return {
            "has_documentation": "/**" in code,
            "has_type_hints": ":" in code,
            "has_error_handling": "try" in code and "catch" in code,
            "classes_count": code.count("class "),
            "methods_count": code.count("function "),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "function": "function myFunc($arg) { return $arg; }",
            "class": "class MyClass { }",
            "method": "public function method($arg) { return $arg; }",
            "namespace": "namespace MyNamespace;",
            "trait": "trait MyTrait { }"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Use type hints for parameters and return types",
            "Write PHPDoc comments for all public methods",
            "Use namespaces to organize code",
            "Follow PSR-12 coding standard",
            "Implement proper error handling",
            "Use prepared statements for database queries",
            "Sanitize and validate user input",
            "Use dependency injection",
            "Use modern PHP 8+ features",
            "Write unit tests with PHPUnit"
        ]
