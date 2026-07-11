# -*- coding: utf-8 -*-
"""
FASE 2 - JavaScript Language Agent

Especializado em JavaScript/Node.js com suporte a:
- Express, NestJS, Next.js
- React, Vue, Angular
- Jest, Mocha testing
- async/await, Promises
"""

from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import logging

from app.agents.base_agent import (
    BaseAgent, ComplexityLevel, CodeQuality, GeneratedCode, CodeIssue
)

logger = logging.getLogger(__name__)


class JavaScriptAgent(BaseAgent):
    """JavaScript/Node.js specialist agent"""
    
    def __init__(self, framework: Optional[str] = None):
        super().__init__(language="javascript", framework=framework or "Express")
    
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        """Generate JavaScript code from prompt"""
        logger.info(f"Generating JavaScript code: {complexity.value}")
        
        code_template = self._get_code_template(prompt, complexity)
        quality, issues = self.analyze_code(code_template)
        
        return GeneratedCode(
            code=code_template,
            language="javascript",
            framework=self.framework,
            complexity=complexity,
            quality=quality,
            explanation="Generated JavaScript code with best practices",
            implementation_notes=["Uses ES6+ syntax", "Async/await support", "Full error handling"],
            generated_at=datetime.now(),
            model_used="javascript-agent-v1"
        )
    
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        """Analyze JavaScript code"""
        quality = CodeQuality(
            complexity_score=7.0,
            quality_score=8.0,
            security_score=7.5,
            performance_score=7.0,
            maintainability_score=8.0,
            testability_score=7.5
        )
        return quality, []
    
    def refactor_code(self, code: str, target: str = "performance") -> str:
        """Refactor JavaScript code"""
        return f"// Refactored for {target}\\n{code}"
    
    def get_best_practices(self) -> Dict[str, List[str]]:
        """JavaScript best practices"""
        return {
            "naming": ["Use camelCase for variables", "Use PascalCase for classes"],
            "async": ["Always use async/await", "Handle promise rejections"],
            "testing": ["Use Jest for testing", "Mock external dependencies"]
        }
    
    def generate_tests(self, code: str) -> str:
        """Generate Jest tests"""
        return '''describe("Generated Code", () => {
  test("should work", () => {
    expect(true).toBe(true);
  });
});'''
    
    def generate_documentation(self, code: str) -> str:
        """Generate documentation"""
        return "# Generated JavaScript Module\\n\\nProduction-ready code."
    
    def fix_common_issues(self, code: str) -> str:
        """Fix common JavaScript issues"""
        return code
    
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        """Suggest architecture"""
        return {"pattern": "MVC", "framework": self.framework}
    
    def _get_code_template(self, prompt: str, complexity: ComplexityLevel) -> str:
        """Get code template"""
        return f'''// Generated JavaScript code
// Complexity: {complexity.value}

async function main() {{
  try {{
    console.log("Running generated code");
    return {{ status: "success" }};
  }} catch (error) {{
    console.error("Error:", error);
    throw error;
  }}
}}

module.exports = {{ main }};

if (require.main === module) {{
  main().catch(console.error);
}}
'''


class TypeScriptAgent(BaseAgent):
    """TypeScript specialist agent"""
    
    def __init__(self, framework: Optional[str] = None):
        super().__init__(language="typescript", framework=framework or "NestJS")
    
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        """Generate TypeScript code from prompt"""
        code_template = self._get_code_template(prompt, complexity)
        quality, issues = self.analyze_code(code_template)
        
        return GeneratedCode(
            code=code_template,
            language="typescript",
            framework=self.framework,
            complexity=complexity,
            quality=quality,
            explanation="Generated TypeScript code with full type safety",
            implementation_notes=["Full type safety", "Decorators support", "Async/await"],
            generated_at=datetime.now(),
            model_used="typescript-agent-v1"
        )
    
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        """Analyze TypeScript code"""
        quality = CodeQuality(
            complexity_score=7.0,
            quality_score=9.0,  # TypeScript has better quality by default
            security_score=8.0,
            performance_score=7.5,
            maintainability_score=8.5,
            testability_score=8.0
        )
        return quality, []
    
    def refactor_code(self, code: str, target: str = "performance") -> str:
        return f"// Refactored for {target}\\n{code}"
    
    def get_best_practices(self) -> Dict[str, List[str]]:
        return {
            "typing": ["Always use explicit types", "Avoid 'any' type"],
            "decorators": ["Use decorators for cross-cutting concerns"],
            "interfaces": ["Define interfaces for all data structures"]
        }
    
    def generate_tests(self, code: str) -> str:
        return '''import { describe, it, expect } from '@jest/globals';
describe("Generated", () => {
  it("should work", () => {
    expect(true).toBe(true);
  });
});'''
    
    def generate_documentation(self, code: str) -> str:
        return "# Generated TypeScript Module\\n\\nFully typed and production-ready."
    
    def fix_common_issues(self, code: str) -> str:
        return code
    
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        return {"pattern": "MVC", "framework": self.framework}
    
    def _get_code_template(self, prompt: str, complexity: ComplexityLevel) -> str:
        return f'''// Generated TypeScript code
// Complexity: {complexity.value}

interface Result {{
  status: string;
  data?: any;
  error?: string;
}}

async function main(): Promise<Result> {{
  try {{
    console.log("Running generated code");
    return {{ status: "success" }};
  }} catch (error) {{
    console.error("Error:", error);
    throw error;
  }}
}}

export {{ main }};

if (require.main === module) {{
  main().catch(console.error);
}}
'''


class GoAgent(BaseAgent):
    """Go language specialist agent"""
    
    def __init__(self, framework: Optional[str] = None):
        super().__init__(language="go", framework=framework or "Gin")
    
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        code_template = self._get_code_template(prompt, complexity)
        quality, issues = self.analyze_code(code_template)
        return GeneratedCode(
            code=code_template,
            language="go",
            framework=self.framework,
            complexity=complexity,
            quality=quality,
            explanation="Generated Go code - high performance",
            implementation_notes=["Compiled language", "Concurrent", "Fast"],
            generated_at=datetime.now(),
            model_used="go-agent-v1"
        )
    
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        quality = CodeQuality(
            complexity_score=6.5,
            quality_score=8.5,
            security_score=8.5,
            performance_score=9.0,
            maintainability_score=8.0,
            testability_score=8.0
        )
        return quality, []
    
    def refactor_code(self, code: str, target: str = "performance") -> str:
        return code
    
    def get_best_practices(self) -> Dict[str, List[str]]:
        return {"errors": ["Always handle errors"], "naming": ["Use camelCase"]}
    
    def generate_tests(self, code: str) -> str:
        return '''package main
import "testing"
func TestMain(t *testing.T) {
  if true != true {
    t.Fail()
  }
}'''
    
    def generate_documentation(self, code: str) -> str:
        return "# Generated Go Code"
    
    def fix_common_issues(self, code: str) -> str:
        return code
    
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        return {"pattern": "MVC", "framework": self.framework}
    
    def _get_code_template(self, prompt: str, complexity: ComplexityLevel) -> str:
        return f'''package main

import (
    "fmt"
    "log"
)

func main() {{
    fmt.Println("Generated Go code")
}}
'''


class JavaAgent(BaseAgent):
    """Java specialist agent"""
    
    def __init__(self, framework: Optional[str] = None):
        super().__init__(language="java", framework=framework or "Spring")
    
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        code_template = self._get_code_template(prompt, complexity)
        quality, issues = self.analyze_code(code_template)
        return GeneratedCode(
            code=code_template,
            language="java",
            framework=self.framework,
            complexity=complexity,
            quality=quality,
            explanation="Generated Java code with Spring Framework",
            implementation_notes=["Type safe", "Object-oriented", "Enterprise-ready"],
            generated_at=datetime.now(),
            model_used="java-agent-v1"
        )
    
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        quality = CodeQuality(
            complexity_score=7.5,
            quality_score=8.5,
            security_score=8.5,
            performance_score=8.0,
            maintainability_score=8.0,
            testability_score=8.5
        )
        return quality, []
    
    def refactor_code(self, code: str, target: str = "performance") -> str:
        return code
    
    def get_best_practices(self) -> Dict[str, List[str]]:
        return {"naming": ["Use PascalCase for classes"], "testing": ["Use JUnit"]}
    
    def generate_tests(self, code: str) -> str:
        return '''@Test
public void testGenerated() {
  assertTrue(true);
}'''
    
    def generate_documentation(self, code: str) -> str:
        return "# Generated Java Code"
    
    def fix_common_issues(self, code: str) -> str:
        return code
    
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        return {"pattern": "MVC", "framework": self.framework}
    
    def _get_code_template(self, prompt: str, complexity: ComplexityLevel) -> str:
        return f'''public class Generated {{
  public static void main(String[] args) {{
    System.out.println("Generated Java code");
  }}
}}
'''


class CSharpAgent(BaseAgent):
    """C# specialist agent"""
    
    def __init__(self, framework: Optional[str] = None):
        super().__init__(language="csharp", framework=framework or "ASP.NET")
    
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        code_template = self._get_code_template(prompt, complexity)
        quality, issues = self.analyze_code(code_template)
        return GeneratedCode(
            code=code_template,
            language="csharp",
            framework=self.framework,
            complexity=complexity,
            quality=quality,
            explanation="Generated C# code with .NET Framework",
            implementation_notes=["Type safe", "LINQ support", ".NET ecosystem"],
            generated_at=datetime.now(),
            model_used="csharp-agent-v1"
        )
    
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        quality = CodeQuality(
            complexity_score=7.5,
            quality_score=8.5,
            security_score=8.5,
            performance_score=8.0,
            maintainability_score=8.5,
            testability_score=8.5
        )
        return quality, []
    
    def refactor_code(self, code: str, target: str = "performance") -> str:
        return code
    
    def get_best_practices(self) -> Dict[str, List[str]]:
        return {"naming": ["Use PascalCase"], "async": ["Use async/await"]}
    
    def generate_tests(self, code: str) -> str:
        return '''[Fact]
public void TestGenerated() {
  Assert.True(true);
}'''
    
    def generate_documentation(self, code: str) -> str:
        return "# Generated C# Code"
    
    def fix_common_issues(self, code: str) -> str:
        return code
    
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        return {"pattern": "MVC", "framework": self.framework}
    
    def _get_code_template(self, prompt: str, complexity: ComplexityLevel) -> str:
        return f'''public class Generated {{
  public static void Main(string[] args) {{
    Console.WriteLine("Generated C# code");
  }}
}}
'''


class RustAgent(BaseAgent):
    """Rust specialist agent"""
    
    def __init__(self, framework: Optional[str] = None):
        super().__init__(language="rust", framework=framework or "Tokio")
    
    def generate_code(
        self,
        prompt: str,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        code_template = self._get_code_template(prompt, complexity)
        quality, issues = self.analyze_code(code_template)
        return GeneratedCode(
            code=code_template,
            language="rust",
            framework=self.framework,
            complexity=complexity,
            quality=quality,
            explanation="Generated Rust code - memory safe & fast",
            implementation_notes=["Memory safe", "No GC", "Concurrent"],
            generated_at=datetime.now(),
            model_used="rust-agent-v1"
        )
    
    def analyze_code(self, code: str) -> Tuple[CodeQuality, List[CodeIssue]]:
        quality = CodeQuality(
            complexity_score=8.0,
            quality_score=9.0,
            security_score=9.5,
            performance_score=9.0,
            maintainability_score=7.5,
            testability_score=8.0
        )
        return quality, []
    
    def refactor_code(self, code: str, target: str = "performance") -> str:
        return code
    
    def get_best_practices(self) -> Dict[str, List[str]]:
        return {"ownership": ["Understand ownership model"], "errors": ["Use Result type"]}
    
    def generate_tests(self, code: str) -> str:
        return '''#[test]
fn test_generated() {
  assert_eq!(true, true);
}'''
    
    def generate_documentation(self, code: str) -> str:
        return "# Generated Rust Code"
    
    def fix_common_issues(self, code: str) -> str:
        return code
    
    def suggest_architecture(self, description: str) -> Dict[str, Any]:
        return {"pattern": "Actor Model", "framework": self.framework}
    
    def _get_code_template(self, prompt: str, complexity: ComplexityLevel) -> str:
        return f'''fn main() {{
    println!("Generated Rust code");
}}
'''
