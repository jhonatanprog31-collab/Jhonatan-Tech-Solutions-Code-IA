# -*- coding: utf-8 -*-
"""
FASE 2 - Agent Manager (COMPLETO)

Gerencia todos os 8 agentes de linguagens especializadas.
Implementa factory pattern, registry pattern, e orchestration.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import json

from app.agents.base_agent import BaseAgent, AgentRegistry, GeneratedCode, ComplexityLevel

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates all language agents.
    Handles:
    - Agent selection and creation
    - Code generation coordination
    - Multi-language projects
    - Quality validation across languages
    """
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.generation_history: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {
            "total_generations": 0,
            "total_lines_generated": 0,
            "agents_used": set(),
            "average_quality": 0.0
        }
    
    def get_supported_languages(self) -> List[str]:
        """Get all supported languages"""
        return sorted(AgentRegistry.list_languages())
    
    def get_agent(self, language: str, framework: Optional[str] = None) -> BaseAgent:
        """Get or create agent for language"""
        key = f"{language}_{framework}" if framework else language
        
        if key not in self.agents:
            try:
                agent = AgentRegistry.get_agent(language, framework)
                self.agents[key] = agent
                logger.info(f"Loaded agent: {language}")
            except ValueError as e:
                logger.error(f"Failed to load agent: {str(e)}")
                raise
        
        return self.agents[key]
    
    def generate_code(
        self,
        prompt: str,
        language: str,
        framework: Optional[str] = None,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE,
        include_tests: bool = True,
        include_docs: bool = True
    ) -> GeneratedCode:
        """Generate code for specific language"""
        
        logger.info(f"Generating {language} code: {prompt[:50]}...")
        
        # Get agent
        agent = self.get_agent(language, framework)
        
        # Generate code
        try:
            generated = agent.generate_code(
                prompt=prompt,
                complexity=complexity,
                include_tests=include_tests,
                include_docs=include_docs
            )
        except Exception as e:
            logger.error(f"Code generation failed: {str(e)}")
            raise
        
        # Record in history
        self.generation_history.append({
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "language": language,
            "framework": framework,
            "complexity": complexity.value,
            "quality_score": generated.quality.overall_score,
            "lines_of_code": len(generated.code.split('\n'))
        })
        
        # Update metrics
        self._update_metrics(generated)
        
        logger.info(f"Generated code quality: {generated.quality.overall_score}/10")
        
        return generated
    
    def generate_multi_language_project(
        self,
        project_description: str,
        languages: List[str],
        frameworks: Optional[Dict[str, str]] = None,
        complexity: ComplexityLevel = ComplexityLevel.INTERMEDIATE
    ) -> Dict[str, GeneratedCode]:
        """Generate code in multiple languages for same project"""
        
        logger.info(f"Generating multi-language project: {languages}")
        
        frameworks = frameworks or {}
        results = {}
        
        for language in languages:
            try:
                framework = frameworks.get(language)
                generated = self.generate_code(
                    prompt=project_description,
                    language=language,
                    framework=framework,
                    complexity=complexity
                )
                results[language] = generated
                logger.info(f"Generated {language} code successfully")
            except Exception as e:
                logger.error(f"Failed to generate {language} code: {str(e)}")
                results[language] = None
        
        return results
    
    def analyze_code(
        self,
        code: str,
        language: str,
        framework: Optional[str] = None
    ) -> Tuple[Any, List[Any]]:
        """Analyze code quality"""
        
        agent = self.get_agent(language, framework)
        return agent.analyze_code(code)
    
    def refactor_code(
        self,
        code: str,
        language: str,
        target: str = "performance",
        framework: Optional[str] = None
    ) -> str:
        """Refactor code for optimization"""
        
        agent = self.get_agent(language, framework)
        return agent.refactor_code(code, target)
    
    def generate_tests(
        self,
        code: str,
        language: str,
        framework: Optional[str] = None
    ) -> str:
        """Generate tests for code"""
        
        agent = self.get_agent(language, framework)
        return agent.generate_tests(code)
    
    def generate_documentation(
        self,
        code: str,
        language: str,
        framework: Optional[str] = None
    ) -> str:
        """Generate documentation"""
        
        agent = self.get_agent(language, framework)
        return agent.generate_documentation(code)
    
    def get_best_practices(self, language: str) -> Dict[str, List[str]]:
        """Get language best practices"""
        
        try:
            agent = self.get_agent(language)
            return agent.get_best_practices()
        except:
            return {}
    
    def suggest_architecture(
        self,
        description: str,
        language: str
    ) -> Dict[str, Any]:
        """Suggest architecture for project"""
        
        agent = self.get_agent(language)
        return agent.suggest_architecture(description)
    
    def fix_common_issues(
        self,
        code: str,
        language: str,
        framework: Optional[str] = None
    ) -> str:
        """Fix common issues in code"""
        
        agent = self.get_agent(language, framework)
        return agent.fix_common_issues(code)
    
    def get_generation_metrics(self) -> Dict[str, Any]:
        """Get generation metrics"""
        
        if self.generation_history:
            total_quality = sum(h["quality_score"] for h in self.generation_history)
            avg_quality = total_quality / len(self.generation_history)
            self.metrics["average_quality"] = avg_quality
        
        return self.metrics
    
    def get_generation_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get generation history"""
        return self.generation_history[-limit:]
    
    def export_metrics(self, filepath: str) -> None:
        """Export metrics to file"""
        
        metrics = self.get_generation_metrics()
        metrics["history_count"] = len(self.generation_history)
        metrics["agents_used"] = list(metrics["agents_used"])
        
        with open(filepath, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        logger.info(f"Metrics exported to {filepath}")
    
    def _update_metrics(self, generated: GeneratedCode) -> None:
        """Update metrics after code generation"""
        
        self.metrics["total_generations"] += 1
        self.metrics["total_lines_generated"] += len(generated.code.split('\n'))
        self.metrics["agents_used"].add(generated.language)
    
    def validate_code_quality(
        self,
        code: str,
        language: str,
        min_quality: float = 7.0
    ) -> bool:
        """Validate code meets quality threshold"""
        
        quality, issues = self.analyze_code(code, language)
        
        if quality.overall_score < min_quality:
            logger.warning(f"Code quality {quality.overall_score} below threshold {min_quality}")
            return False
        
        critical_issues = [i for i in issues if i.severity == "critical"]
        if critical_issues:
            logger.warning(f"Found {len(critical_issues)} critical issues")
            return False
        
        return True
    
    def generate_api_documentation(self) -> Dict[str, Any]:
        """Generate API documentation for agents"""
        
        docs = {
            "title": "Jhonatan Tech Solutions Code IA - Agent API",
            "version": "3.0.0",
            "description": "Comprehensive code generation platform with 8 language agents",
            "supported_languages": self.get_supported_languages(),
            "endpoints": {
                "generate": {
                    "description": "Generate code for specific language",
                    "parameters": ["prompt", "language", "framework", "complexity", "include_tests", "include_docs"]
                },
                "analyze": {
                    "description": "Analyze code quality",
                    "parameters": ["code", "language"]
                },
                "refactor": {
                    "description": "Refactor code",
                    "parameters": ["code", "language", "target"]
                },
                "test": {
                    "description": "Generate tests",
                    "parameters": ["code", "language"]
                }
            }
        }
        
        return docs


class CodeGenerationPipeline:
    """
    Complete pipeline for code generation with validation and optimization.
    Implements: Generate → Analyze → Validate → Optimize → Document
    """
    
    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.logger = logging.getLogger("CodeGenerationPipeline")
    
    def execute_full_pipeline(
        self,
        prompt: str,
        language: str,
        framework: Optional[str] = None,
        quality_threshold: float = 8.0
    ) -> Dict[str, Any]:
        """Execute complete code generation pipeline"""
        
        self.logger.info("Starting code generation pipeline")
        
        result = {
            "status": "pending",
            "stages": {},
            "final_code": None,
            "quality_score": 0.0,
            "issues": []
        }
        
        try:
            # STAGE 1: Generate
            self.logger.info("Stage 1: Generating code...")
            generated = self.orchestrator.generate_code(
                prompt=prompt,
                language=language,
                framework=framework
            )
            result["stages"]["generation"] = {
                "status": "completed",
                "quality_score": generated.quality.overall_score
            }
            
            # STAGE 2: Analyze
            self.logger.info("Stage 2: Analyzing code...")
            quality, issues = self.orchestrator.analyze_code(generated.code, language, framework)
            result["stages"]["analysis"] = {
                "status": "completed",
                "quality_score": quality.overall_score,
                "issues_count": len(issues)
            }
            result["issues"] = [{"severity": i.severity, "message": i.message} for i in issues]
            
            # STAGE 3: Validate
            self.logger.info("Stage 3: Validating...")
            is_valid = quality.overall_score >= quality_threshold
            if not is_valid and len([i for i in issues if i.severity == "critical"]) > 0:
                # Try to fix
                self.logger.info("Stage 3b: Fixing issues...")
                fixed_code = self.orchestrator.fix_common_issues(generated.code, language, framework)
                result["stages"]["fix"] = {
                    "status": "applied",
                    "original_quality": quality.overall_score
                }
                generated.code = fixed_code
            
            result["stages"]["validation"] = {
                "status": "completed",
                "passed": is_valid
            }
            
            # STAGE 4: Optimize
            self.logger.info("Stage 4: Optimizing...")
            optimized_code = self.orchestrator.refactor_code(
                generated.code, 
                language, 
                "performance", 
                framework
            )
            result["stages"]["optimization"] = {"status": "completed"}
            generated.code = optimized_code
            
            # STAGE 5: Generate Tests
            self.logger.info("Stage 5: Generating tests...")
            tests = self.orchestrator.generate_tests(generated.code, language, framework)
            result["stages"]["testing"] = {"status": "completed", "tests_lines": len(tests.split('\n'))}
            
            # STAGE 6: Generate Documentation
            self.logger.info("Stage 6: Generating documentation...")
            docs = self.orchestrator.generate_documentation(generated.code, language, framework)
            result["stages"]["documentation"] = {"status": "completed", "docs_lines": len(docs.split('\n'))}
            
            # Final result
            result["status"] = "completed"
            result["final_code"] = generated.code
            result["tests"] = tests
            result["documentation"] = docs
            result["quality_score"] = quality.overall_score
            
            self.logger.info("Pipeline completed successfully")
            
        except Exception as e:
            self.logger.error(f"Pipeline failed: {str(e)}")
            result["status"] = "failed"
            result["error"] = str(e)
        
        return result


# Global instances
_orchestrator: Optional[AgentOrchestrator] = None
_pipeline: Optional[CodeGenerationPipeline] = None


def get_orchestrator() -> AgentOrchestrator:
    """Get global orchestrator instance"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator


def get_pipeline() -> CodeGenerationPipeline:
    """Get global pipeline instance"""
    global _pipeline
    if _pipeline is None:
        _pipeline = CodeGenerationPipeline()
    return _pipeline


# Export
__all__ = [
    "AgentOrchestrator",
    "CodeGenerationPipeline",
    "get_orchestrator",
    "get_pipeline"
]
