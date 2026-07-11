# -*- coding: utf-8 -*-
"""
Agent Manager - Gerencia todos os agentes especializados
"""

from typing import Dict, List, Optional, Any
import logging
from .python_agent import PythonAgent
from .javascript_agent import JavaScriptAgent
from .go_agent import GoAgent
from .java_agent import JavaAgent
from .csharp_agent import CSharpAgent
from .rust_agent import RustAgent
from .php_agent import PHPAgent
from .typescript_agent import TypeScriptAgent

logger = logging.getLogger(__name__)


class AgentManager:
    """Gerenciador central de agentes"""
    
    def __init__(self):
        """Inicializa o gerenciador com todos os agents"""
        self.agents: Dict[str, Any] = {
            "python": PythonAgent(),
            "javascript": JavaScriptAgent(),
            "typescript": TypeScriptAgent(),
            "go": GoAgent(),
            "java": JavaAgent(),
            "csharp": CSharpAgent(),
            "rust": RustAgent(),
            "php": PHPAgent(),
        }
        self.request_count = 0
        logger.info(f"AgentManager initialized with {len(self.agents)} agents")
    
    def get_agent(self, language: str):
        """Obtém um agente específico"""
        agent = self.agents.get(language.lower())
        if not agent:
            logger.warning(f"Agent not found for language: {language}")
            raise ValueError(f"Unsupported language: {language}")
        return agent
    
    def get_supported_languages(self) -> List[str]:
        """Retorna linguagens suportadas"""
        return list(self.agents.keys())
    
    def generate_code(
        self,
        prompt: str,
        language: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Gera código usando o agent apropriado
        
        Args:
            prompt: Descrição do código
            language: Linguagem de programação
            context: Contexto adicional
            
        Returns:
            Resultado da geração de código
        """
        try:
            self.request_count += 1
            agent = self.get_agent(language)
            
            logger.info(f"Generating code for {language}: {prompt[:50]}...")
            
            result = agent.generate_code(prompt, context)
            result["agent"] = agent.name
            result["request_id"] = self.request_count
            
            logger.info(f"Code generation successful for {language}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating code: {str(e)}")
            return {
                "error": str(e),
                "language": language,
                "status": "failed"
            }
    
    def analyze_code(self, code: str, language: str) -> Dict[str, Any]:
        """Analisa código gerado"""
        try:
            agent = self.get_agent(language)
            analysis = agent.analyze_code(code)
            analysis["language"] = language
            analysis["agent"] = agent.name
            return analysis
        except Exception as e:
            logger.error(f"Error analyzing code: {str(e)}")
            return {"error": str(e), "language": language}
    
    def get_templates(self, language: str) -> Dict[str, str]:
        """Obtém templates disponíveis para uma linguagem"""
        try:
            agent = self.get_agent(language)
            return agent.get_templates()
        except Exception as e:
            logger.error(f"Error getting templates: {str(e)}")
            return {}
    
    def get_best_practices(self, language: str) -> List[str]:
        """Obtém melhores práticas para uma linguagem"""
        try:
            agent = self.get_agent(language)
            return agent.get_best_practices()
        except Exception as e:
            logger.error(f"Error getting best practices: {str(e)}")
            return []
    
    def get_all_agents_info(self) -> List[Dict[str, Any]]:
        """Retorna informações de todos os agents"""
        return [agent.get_info() for agent in self.agents.values()]
    
    def get_agent_info(self, language: str) -> Dict[str, Any]:
        """Retorna informações de um agent específico"""
        try:
            agent = self.get_agent(language)
            return agent.get_info()
        except Exception as e:
            logger.error(f"Error getting agent info: {str(e)}")
            return {}
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do gerenciador"""
        return {
            "total_agents": len(self.agents),
            "supported_languages": self.get_supported_languages(),
            "total_requests": self.request_count,
            "agents_info": self.get_all_agents_info()
        }
