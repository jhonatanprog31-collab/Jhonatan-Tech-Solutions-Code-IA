# -*- coding: utf-8 -*-
"""
FASE 6 - SANDBOX EXECUTION ENVIRONMENT

Executa código gerado em ambientes isolados com:
- Docker containers
- Resource limits (CPU, RAM, Disk)
- Timeout management
- Real-time output streaming
- Error capturing
- Automatic cleanup
"""

from typing import Dict, List, Optional, Any, AsyncGenerator
import docker
import asyncio
import logging
import json
from datetime import datetime
from dataclasses import dataclass
import uuid

logger = logging.getLogger(__name__)


@dataclass
class ExecutionRequest:
    """Requisição de execução"""
    id: str
    language: str
    code: str
    timeout: int = 30
    memory_limit: str = "512m"
    cpu_quota: int = 100000
    cpu_period: int = 100000


@dataclass
class ExecutionResult:
    """Resultado da execução"""
    id: str
    status: str  # "success", "timeout", "error", "killed"
    output: str
    error: str
    exit_code: int
    execution_time: float
    memory_used: str
    timestamp: datetime


class DockerSandboxManager:
    """Gerencia sandbox com Docker"""
    
    def __init__(self):
        self.client = docker.from_env()
        self.logger = logging.getLogger("SandboxManager")
        self.containers: Dict[str, Any] = {}
    
    def _get_image_for_language(self, language: str) -> str:
        """Retorna imagem Docker para linguagem"""
        images = {
            "python": "python:3.11-slim",
            "javascript": "node:20-slim",
            "typescript": "node:20-slim",
            "go": "golang:1.21-alpine",
            "java": "openjdk:21-slim",
            "rust": "rust:latest",
            "csharp": "mcr.microsoft.com/dotnet/sdk:8.0",
            "php": "php:8.3-cli",
        }
        return images.get(language, "ubuntu:latest")
    
    async def execute(self, request: ExecutionRequest) -> AsyncGenerator[ExecutionResult, None]:
        """Executa código em sandbox"""
        container_id = str(uuid.uuid4())
        container = None
        start_time = datetime.utcnow()
        
        try:
            self.logger.info(f"Starting execution {request.id}")
            
            # Cria container com limites de recursos
            container = self.client.containers.create(
                image=self._get_image_for_language(request.language),
                command=self._build_command(request),
                stdin_open=True,
                stdout=True,
                stderr=True,
                mem_limit=request.memory_limit,
                cpu_quota=request.cpu_quota,
                cpu_period=request.cpu_period,
                remove=True,
                environment={"PYTHONUNBUFFERED": "1"},
            )
            
            self.containers[container_id] = container
            container.start()
            
            # Aguarda execução com timeout
            try:
                exit_code = container.wait(timeout=request.timeout)["StatusCode"]
            except docker.errors.APIError:
                exit_code = -1
                container.kill()
            
            # Coleta output
            output = container.logs(stdout=True, stderr=False).decode()
            error = container.logs(stdout=False, stderr=True).decode()
            
            # Coleta estatísticas
            stats = container.stats(stream=False)
            memory_used = f"{stats['memory_stats']['usage'] / (1024**2):.2f}MB"
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = ExecutionResult(
                id=request.id,
                status="success" if exit_code == 0 else "error",
                output=output,
                error=error,
                exit_code=exit_code,
                execution_time=execution_time,
                memory_used=memory_used,
                timestamp=datetime.utcnow()
            )
            
            yield result
            
        except asyncio.TimeoutError:
            if container:
                container.kill()
            
            result = ExecutionResult(
                id=request.id,
                status="timeout",
                output="",
                error=f"Execution timeout after {request.timeout}s",
                exit_code=-1,
                execution_time=request.timeout,
                memory_used="0MB",
                timestamp=datetime.utcnow()
            )
            yield result
            
        except Exception as e:
            self.logger.error(f"Execution error: {str(e)}")
            
            result = ExecutionResult(
                id=request.id,
                status="error",
                output="",
                error=str(e),
                exit_code=-1,
                execution_time=(datetime.utcnow() - start_time).total_seconds(),
                memory_used="0MB",
                timestamp=datetime.utcnow()
            )
            yield result
        
        finally:
            if container_id in self.containers:
                del self.containers[container_id]
            self.logger.info(f"Execution {request.id} completed")
    
    def _build_command(self, request: ExecutionRequest) -> str:
        """Constrói comando para executar código"""
        if request.language == "python":
            return f'python -c "{request.code}"'
        elif request.language in ["javascript", "typescript"]:
            return f'node -e "{request.code}"'
        elif request.language == "go":
            return f'go run - <<< "{request.code}"'
        elif request.language == "java":
            return f'java -e "{request.code}"'
        else:
            return f'sh -c "{request.code}"'


class ResourceLimiter:
    """Gerencia limites de recursos"""
    
    @staticmethod
    def get_limits_for_tier(tier: str) -> Dict[str, Any]:
        """Retorna limites para tier"""
        tiers = {
            "free": {
                "memory": "256m",
                "cpu": 50000,
                "timeout": 10,
                "executions_per_hour": 10
            },
            "pro": {
                "memory": "1g",
                "cpu": 200000,
                "timeout": 60,
                "executions_per_hour": 100
            },
            "enterprise": {
                "memory": "4g",
                "cpu": 800000,
                "timeout": 300,
                "executions_per_hour": -1  # unlimited
            }
        }
        return tiers.get(tier, tiers["free"])


class CodeExecutor:
    """Executor de código"""
    
    def __init__(self):
        self.sandbox = DockerSandboxManager()
        self.limiter = ResourceLimiter()
        self.logger = logging.getLogger("CodeExecutor")
    
    async def execute_code(
        self,
        code: str,
        language: str,
        user_tier: str = "free"
    ) -> ExecutionResult:
        """Executa código com limites do usuário"""
        
        limits = self.limiter.get_limits_for_tier(user_tier)
        
        request = ExecutionRequest(
            id=str(uuid.uuid4()),
            language=language,
            code=code,
            timeout=limits["timeout"],
            memory_limit=limits["memory"],
            cpu_quota=limits["cpu"]
        )
        
        async for result in self.sandbox.execute(request):
            return result


class ProcessMonitor:
    """Monitora processos em execução"""
    
    def __init__(self):
        self.active_processes: Dict[str, Dict[str, Any]] = {}
    
    def register_process(self, execution_id: str, process_info: Dict[str, Any]):
        """Registra processo"""
        self.active_processes[execution_id] = {
            "info": process_info,
            "start_time": datetime.utcnow(),
            "status": "running"
        }
    
    def get_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Obtém status do processo"""
        return self.active_processes.get(execution_id)
    
    def cleanup(self, execution_id: str):
        """Limpa processo"""
        if execution_id in self.active_processes:
            del self.active_processes[execution_id]


class OutputStreamer:
    """Streaming de output em tempo real"""
    
    def __init__(self):
        self.streams: Dict[str, asyncio.Queue] = {}
    
    async def stream_output(
        self,
        execution_id: str,
        generator: AsyncGenerator[ExecutionResult, None]
    ) -> AsyncGenerator[str, None]:
        """Stream output em tempo real"""
        
        queue = asyncio.Queue()
        self.streams[execution_id] = queue
        
        try:
            async for result in generator:
                # Envia output linha por linha
                for line in result.output.split("\n"):
                    if line:
                        yield json.dumps({
                            "type": "output",
                            "data": line,
                            "timestamp": datetime.utcnow().isoformat()
                        }) + "\n"
                
                # Envia erros
                for line in result.error.split("\n"):
                    if line:
                        yield json.dumps({
                            "type": "error",
                            "data": line,
                            "timestamp": datetime.utcnow().isoformat()
                        }) + "\n"
                
                # Envia resultado final
                yield json.dumps({
                    "type": "complete",
                    "status": result.status,
                    "exit_code": result.exit_code,
                    "execution_time": result.execution_time,
                    "memory_used": result.memory_used
                }) + "\n"
        
        finally:
            if execution_id in self.streams:
                del self.streams[execution_id]


# ========== EXPORT ==========

__all__ = [
    "DockerSandboxManager",
    "ResourceLimiter",
    "CodeExecutor",
    "ProcessMonitor",
    "OutputStreamer",
    "ExecutionRequest",
    "ExecutionResult"
]
