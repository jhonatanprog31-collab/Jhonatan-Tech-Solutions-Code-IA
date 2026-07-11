# -*- coding: utf-8 -*-
"""
Agents Package - Initialize all agents
"""

import logging

logger = logging.getLogger(__name__)

# Import base classes
from app.agents.base_agent import (
    BaseAgent,
    AgentRegistry,
    GeneratedCode,
    CodeQuality,
    CodeIssue,
    ComplexityLevel
)

# Import all agent implementations
try:
    from app.agents.python_agent_complete import PythonAgent
    logger.info("[OK] Python Agent loaded")
except Exception as e:
    logger.error(f"[FAIL] Failed to load Python Agent: {e}")

try:
    from app.agents.javascript_agent_complete import JavaScriptAgent
    logger.info("[OK] JavaScript Agent loaded")
except Exception as e:
    logger.error(f"[FAIL] Failed to load JavaScript Agent: {e}")

try:
    from app.agents.remaining_agents_complete import (
        GoAgent,
        JavaAgent,
        CSharpAgent,
        PHPAgent,
        RustAgent,
        TypeScriptAgent
    )
    logger.info("[OK] Go, Java, C#, PHP, Rust, TypeScript Agents loaded")
except Exception as e:
    logger.error(f"[FAIL] Failed to load remaining agents: {e}")

# Import orchestrator
try:
    from app.agents.agent_orchestrator_complete import (
        AgentOrchestrator,
        CodeGenerationPipeline,
        get_orchestrator,
        get_pipeline
    )
    logger.info("[OK] Agent Orchestrator loaded")
except Exception as e:
    logger.error(f"[FAIL] Failed to load Agent Orchestrator: {e}")

# Export public API
__all__ = [
    "BaseAgent",
    "AgentRegistry",
    "GeneratedCode",
    "CodeQuality",
    "CodeIssue",
    "ComplexityLevel",
    "PythonAgent",
    "JavaScriptAgent",
    "GoAgent",
    "JavaAgent",
    "CSharpAgent",
    "PHPAgent",
    "RustAgent",
    "TypeScriptAgent",
    "AgentOrchestrator",
    "CodeGenerationPipeline",
    "get_orchestrator",
    "get_pipeline"
]

logger.info(f"Agents package initialized - {len(__all__)} exports available")
