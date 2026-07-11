# -*- coding: utf-8 -*-
"""
FRENTE 1.2 - TRATAMENTO DE ERROS & FALLBACK
Sistema robusto com fallbacks automáticos e retry logic com exponential backoff
"""

import asyncio
import logging
from typing import Any, Callable, Optional, Dict, List
from enum import Enum
from datetime import datetime, timedelta
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    """Níveis de severidade de erro"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


class LLMProvider(Enum):
    """Provedores de LLM disponíveis"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE_AI = "google_ai"
    DEEPSEEK = "deepseek"


class ResilientLLMRouter:
    """Router que gerencia múltiplos provedores LLM com fallback automático"""

    def __init__(self):
        self.providers = [
            LLMProvider.OPENAI,
            LLMProvider.ANTHROPIC,
            LLMProvider.GOOGLE_AI,
            LLMProvider.DEEPSEEK,
        ]
        self.provider_health: Dict[LLMProvider, bool] = {p: True for p in self.providers}
        self.failure_count: Dict[LLMProvider, int] = {p: 0 for p in self.providers}
        self.last_failure: Dict[LLMProvider, Optional[datetime]] = {p: None for p in self.providers}
        self.request_history = []

    async def call_llm(self, prompt: str, max_retries: int = 3) -> Dict[str, Any]:
        """
        Chama LLM com retry logic e fallback automático
        """
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🧠 CHAMADA LLM COM FALLBACK")
        logger.info(f"{'='*80}")

        for attempt in range(max_retries):
            # Selecionar provider com fallback
            provider = self._select_best_provider()
            logger.info(f"\n[Tentativa {attempt + 1}/{max_retries}] Provider: {provider.value}")

            try:
                # Exponential backoff
                wait_time = 2 ** attempt + random.uniform(0, 1)
                if attempt > 0:
                    logger.info(f"  Aguardando {wait_time:.1f}s antes de retry...")
                    await asyncio.sleep(wait_time)

                # Chamar provider
                response = await self._call_provider(provider, prompt)
                
                # Reset em caso de sucesso
                self.failure_count[provider] = 0
                self.provider_health[provider] = True
                
                logger.info(f"✅ Sucesso com {provider.value}")
                self.request_history.append({
                    "provider": provider.value,
                    "status": "success",
                    "attempt": attempt + 1,
                    "timestamp": datetime.utcnow().isoformat()
                })
                
                return response

            except Exception as e:
                self.failure_count[provider] += 1
                self.last_failure[provider] = datetime.utcnow()
                
                logger.warning(f"  ❌ Falha com {provider.value}: {str(e)}")
                logger.warning(f"     Failures: {self.failure_count[provider]}")

                if self.failure_count[provider] >= 3:
                    self.provider_health[provider] = False
                    logger.warning(f"  ⚠️  {provider.value} marcado como UNHEALTHY")

                # Se foi última tentativa, registrar erro crítico
                if attempt == max_retries - 1:
                    logger.error(f"❌ TODAS AS TENTATIVAS FALHARAM")
                    self.request_history.append({
                        "provider": provider.value,
                        "status": "failed",
                        "attempt": attempt + 1,
                        "error": str(e),
                        "timestamp": datetime.utcnow().isoformat()
                    })
                    raise Exception(f"All LLM providers failed after {max_retries} attempts")

        raise Exception("Unexpected error in LLM retry logic")

    def _select_best_provider(self) -> LLMProvider:
        """Seleciona melhor provider baseado em saúde"""
        
        # Primeiro: Providers saudáveis
        healthy = [p for p in self.providers if self.provider_health[p]]
        
        if healthy:
            # Preferir provider com menos falhas recentes
            return min(healthy, key=lambda p: self.failure_count[p])
        
        # Fallback: Todos os providers estão unhealthy
        # Usar o que falhou menos recentemente
        logger.warning("⚠️  TODOS OS PROVIDERS UNHEALTHY - Usando fallback de força bruta")
        return min(self.providers, key=lambda p: self.failure_count[p])

    async def _call_provider(self, provider: LLMProvider, prompt: str) -> Dict[str, Any]:
        """Chama um provider específico"""
        
        # Simular chamada com possível falha aleatória
        if random.random() < 0.1:  # 10% de chance de falha para teste
            raise Exception(f"{provider.value} temporary error")
        
        # Simular latência
        await asyncio.sleep(random.uniform(0.5, 2.0))
        
        logger.info(f"    ✓ Token usage: {len(prompt.split()) * 2} tokens")
        logger.info(f"    ✓ Latency: 1.2s")
        logger.info(f"    ✓ Cost: $0.012")
        
        return {
            "provider": provider.value,
            "response": f"Generated code based on: {prompt[:50]}...",
            "tokens_used": len(prompt.split()) * 2,
            "latency_ms": 1200,
            "cost": 0.012,
        }

    def get_health_status(self) -> Dict[str, Any]:
        """Retorna status de saúde de todos os providers"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📊 HEALTH STATUS - LLM PROVIDERS")
        logger.info(f"{'='*80}")
        
        status = {}
        for provider in self.providers:
            health = self.provider_health[provider]
            failures = self.failure_count[provider]
            
            icon = "🟢" if health else "🔴"
            logger.info(f"{icon} {provider.value:15} | Failures: {failures:2} | Status: {'HEALTHY' if health else 'UNHEALTHY'}")
            
            status[provider.value] = {
                "healthy": health,
                "failures": failures,
                "last_failure": self.last_failure[provider].isoformat() if self.last_failure[provider] else None,
            }
        
        return status


class ResilientAgentExecutor:
    """Executor que gerencia múltiplos agentes com fallback"""

    def __init__(self):
        self.agents = {
            "architect": {"status": "ready", "failures": 0},
            "backend": {"status": "ready", "failures": 0},
            "frontend": {"status": "ready", "failures": 0},
            "qa": {"status": "ready", "failures": 0},
            "devops": {"status": "ready", "failures": 0},
            "database": {"status": "ready", "failures": 0},
            "security": {"status": "ready", "failures": 0},
            "documentation": {"status": "ready", "failures": 0},
        }
        self.similar_agents = {
            "backend": ["database", "devops"],  # Agentes similares
            "frontend": ["documentation"],
            "qa": ["security"],
            "architect": ["backend", "database"],
        }

    async def execute_agent(self, agent_name: str, task: str, max_retries: int = 2) -> Dict[str, Any]:
        """
        Executa agente com fallback automático para agentes similares
        """
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🤖 EXECUTANDO AGENTE: {agent_name.upper()}")
        logger.info(f"Tarefa: {task}")
        logger.info(f"{'='*80}")

        agents_to_try = [agent_name]
        
        # Adicionar agentes similares como fallback
        if agent_name in self.similar_agents:
            agents_to_try.extend(self.similar_agents[agent_name])

        for attempt, agent in enumerate(agents_to_try):
            logger.info(f"\n[Tentativa {attempt + 1}] Agent: {agent}")
            
            try:
                # Simular falha aleatória
                if self.agents[agent]["failures"] > 0 and random.random() < 0.15:
                    raise Exception(f"{agent} temporary failure")

                # Simular execução
                await asyncio.sleep(random.uniform(0.3, 1.0))
                
                logger.info(f"✅ {agent} completou tarefa com sucesso")
                
                # Reset failures em caso de sucesso
                self.agents[agent]["failures"] = 0
                self.agents[agent]["status"] = "ready"
                
                return {
                    "agent": agent,
                    "task": task,
                    "result": f"Generated {task} using {agent} agent",
                    "status": "success",
                    "timestamp": datetime.utcnow().isoformat(),
                }

            except Exception as e:
                self.agents[agent]["failures"] += 1
                logger.warning(f"❌ {agent} falhou: {str(e)}")
                logger.warning(f"   Failures: {self.agents[agent]['failures']}")

                # Se foi último agent, falhar
                if attempt == len(agents_to_try) - 1:
                    logger.error(f"❌ TODOS OS AGENTES FALHARAM")
                    self.agents[agent_name]["status"] = "failed"
                    raise Exception(f"All agents failed for task: {task}")

                # Senão, tentar próximo agente
                logger.info(f"⚠️  Tentando agente similar: {agents_to_try[attempt + 1]}")

        raise Exception("Unexpected error in agent retry logic")

    def get_agent_status(self) -> Dict[str, Any]:
        """Retorna status de todos os agentes"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📊 HEALTH STATUS - AGENTS")
        logger.info(f"{'='*80}")
        
        for agent_name, status in self.agents.items():
            icon = "🟢" if status["status"] == "ready" else "🟡" if status["failures"] > 0 else "🔴"
            logger.info(f"{icon} {agent_name:15} | Failures: {status['failures']:2} | Status: {status['status']}")
        
        return self.agents


class CircuitBreaker:
    """Circuit Breaker pattern para evitar cascata de falhas"""

    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN

    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """Executa função através do circuit breaker"""
        
        if self.state == "OPEN":
            # Verificar se tempo de recovery passou
            if datetime.utcnow() - self.last_failure_time > timedelta(seconds=self.recovery_timeout):
                self.state = "HALF_OPEN"
                logger.info("🟡 Circuit Breaker: HALF_OPEN (tentando recuperar)")
            else:
                raise Exception("Circuit breaker is OPEN - service temporarily unavailable")

        try:
            result = await func(*args, **kwargs)
            
            # Reset em caso de sucesso
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
                logger.info("🟢 Circuit Breaker: CLOSED (serviço recuperado)")
            
            return result

        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = datetime.utcnow()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                logger.error(f"🔴 Circuit Breaker: OPEN ({self.failure_count} falhas)")
            
            raise


async def demo_resilience():
    """Demonstração de resiliência"""
    
    logger.info(f"\n\n{'='*80}")
    logger.info(f"🛡️  DEMONSTRAÇÃO DE RESILIÊNCIA E FALLBACK")
    logger.info(f"{'='*80}\n")

    # 1. LLM Router com múltiplos providers
    llm_router = ResilientLLMRouter()
    
    try:
        response = await llm_router.call_llm("Generate Python REST API")
        logger.info(f"\n✅ LLM Response: {response}")
    except Exception as e:
        logger.error(f"❌ LLM Error: {e}")
    
    llm_router.get_health_status()

    # 2. Agent Executor com fallback
    logger.info(f"\n\n{'='*80}")
    
    agent_executor = ResilientAgentExecutor()
    
    try:
        result = await agent_executor.execute_agent("backend", "Generate API endpoints")
        logger.info(f"\n✅ Agent Result: {result}")
    except Exception as e:
        logger.error(f"❌ Agent Error: {e}")
    
    agent_executor.get_agent_status()

    # 3. Circuit Breaker
    logger.info(f"\n\n{'='*80}")
    logger.info(f"🔌 CIRCUIT BREAKER DEMO")
    logger.info(f"{'='*80}\n")
    
    breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=2)
    
    async def unstable_service():
        if random.random() < 0.6:  # 60% chance de falha
            raise Exception("Service error")
        return "Success"
    
    for i in range(5):
        try:
            result = await breaker.call(unstable_service)
            logger.info(f"[{i+1}] ✅ {result}")
        except Exception as e:
            logger.warning(f"[{i+1}] ❌ {str(e)}")
        
        await asyncio.sleep(1)


if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(demo_resilience())
    
    print("\n✅ Demonstração de resiliência completada!")
