"""
FASE 2 - Integrações DeepSeek e Mistral
Arquivo: backend/app/services/llm_advanced_service.py
"""

import os
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
import httpx
import json

logger = logging.getLogger(__name__)


class DeepSeekService:
    """Serviço de integração com DeepSeek API"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = "https://api.deepseek.com/v1"
        self.model = "deepseek-chat"
        
        if not self.api_key:
            logger.warning("DEEPSEEK_API_KEY não configurada")
    
    async def generate_code(
        self,
        prompt: str,
        language: str = "python",
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> Dict[str, Any]:
        """
        Gerar código usando DeepSeek
        
        Args:
            prompt: Descrição do código a gerar
            language: Linguagem de programação
            temperature: Criatividade (0-1)
            max_tokens: Máximo de tokens
            
        Returns:
            dict com código gerado
        """
        try:
            if not self.api_key:
                return {
                    "success": False,
                    "error": "DEEPSEEK_API_KEY não configurada"
                }
            
            # Preparar prompt
            full_prompt = f"""
Você é um especialista em programação.
Gere um código completo e funcional em {language} para:

{prompt}

Requisitos:
- Código limpo e bem comentado
- Seguir boas práticas
- Ser pronto para produção
- Incluir tratamento de erros
- Incluir docstrings/comentários

Retorne APENAS o código, sem explicações.
"""
            
            # Fazer requisição
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "user", "content": full_prompt}
                        ],
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "stream": False
                    },
                    timeout=30.0
                )
            
            if response.status_code == 200:
                data = response.json()
                code = data["choices"][0]["message"]["content"]
                
                return {
                    "success": True,
                    "provider": "deepseek",
                    "model": self.model,
                    "code": code,
                    "language": language,
                    "tokens_used": data.get("usage", {}).get("total_tokens", 0),
                    "generated_at": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "success": False,
                    "error": f"DeepSeek API error: {response.status_code}",
                    "details": response.text
                }
                
        except Exception as e:
            logger.error(f"Erro DeepSeek: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "provider": "deepseek"
            }
    
    async def analyze_code(self, code: str) -> Dict[str, Any]:
        """
        Analisar código com DeepSeek
        
        Args:
            code: Código para análise
            
        Returns:
            dict com análise
        """
        try:
            if not self.api_key:
                return {"success": False, "error": "DEEPSEEK_API_KEY não configurada"}
            
            prompt = f"""
Analise o seguinte código e forneça:
1. Qualidade geral (0-100)
2. Problemas de segurança
3. Problemas de performance
4. Melhorias sugeridas
5. Complexidade (O(n), etc)

Código:
```
{code}
```

Forneça a resposta em JSON.
"""
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.5,
                        "max_tokens": 1024
                    },
                    timeout=30.0
                )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                try:
                    analysis = json.loads(content)
                except:
                    analysis = {"raw_analysis": content}
                
                return {
                    "success": True,
                    "provider": "deepseek",
                    "analysis": analysis
                }
            else:
                return {
                    "success": False,
                    "error": f"DeepSeek API error: {response.status_code}"
                }
                
        except Exception as e:
            logger.error(f"Erro ao analisar com DeepSeek: {str(e)}")
            return {"success": False, "error": str(e)}


class MistralService:
    """Serviço de integração com Mistral AI"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        self.base_url = "https://api.mistral.ai/v1"
        self.model = "mistral-large"
        
        if not self.api_key:
            logger.warning("MISTRAL_API_KEY não configurada")
    
    async def generate_code(
        self,
        prompt: str,
        language: str = "python",
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> Dict[str, Any]:
        """
        Gerar código usando Mistral
        
        Args:
            prompt: Descrição do código
            language: Linguagem de programação
            temperature: Criatividade
            max_tokens: Máximo de tokens
            
        Returns:
            dict com código gerado
        """
        try:
            if not self.api_key:
                return {
                    "success": False,
                    "error": "MISTRAL_API_KEY não configurada"
                }
            
            full_prompt = f"""
Você é um especialista em programação.
Gere um código completo e funcional em {language} para:

{prompt}

Requisitos:
- Código limpo e bem comentado
- Seguir boas práticas
- Ser pronto para produção
- Incluir tratamento de erros
- Incluir docstrings/comentários

Retorne APENAS o código, sem explicações.
"""
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "user", "content": full_prompt}
                        ],
                        "temperature": temperature,
                        "max_tokens": max_tokens
                    },
                    timeout=30.0
                )
            
            if response.status_code == 200:
                data = response.json()
                code = data["choices"][0]["message"]["content"]
                
                return {
                    "success": True,
                    "provider": "mistral",
                    "model": self.model,
                    "code": code,
                    "language": language,
                    "tokens_used": data.get("usage", {}).get("total_tokens", 0),
                    "generated_at": datetime.utcnow().isoformat()
                }
            else:
                return {
                    "success": False,
                    "error": f"Mistral API error: {response.status_code}",
                    "details": response.text
                }
                
        except Exception as e:
            logger.error(f"Erro Mistral: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "provider": "mistral"
            }
    
    async def analyze_code(self, code: str) -> Dict[str, Any]:
        """Analisar código com Mistral"""
        try:
            if not self.api_key:
                return {"success": False, "error": "MISTRAL_API_KEY não configurada"}
            
            prompt = f"""
Analise o seguinte código fornecendo:
1. Score de qualidade (0-100)
2. Problemas encontrados
3. Melhorias sugeridas
4. Estimativa de complexidade

Código:
```
{code}
```

Responda em JSON.
"""
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.5,
                        "max_tokens": 1024
                    },
                    timeout=30.0
                )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                try:
                    analysis = json.loads(content)
                except:
                    analysis = {"raw_analysis": content}
                
                return {
                    "success": True,
                    "provider": "mistral",
                    "analysis": analysis
                }
            else:
                return {
                    "success": False,
                    "error": f"Mistral API error: {response.status_code}"
                }
                
        except Exception as e:
            logger.error(f"Erro ao analisar com Mistral: {str(e)}")
            return {"success": False, "error": str(e)}


class AdvancedLLMService:
    """Serviço agregador de LLMs avançados"""
    
    def __init__(self):
        self.deepseek = DeepSeekService()
        self.mistral = MistralService()
    
    async def generate_code_with_best_provider(
        self,
        prompt: str,
        language: str = "python",
        preferred_provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Gerar código usando o melhor provedor disponível
        
        Ordem de preferência:
        1. Provedor preferido (se configurado)
        2. OpenAI
        3. Claude
        4. Mistral
        5. DeepSeek
        6. Gemini
        7. Ollama (local)
        """
        providers_to_try = []
        
        if preferred_provider:
            providers_to_try.append(preferred_provider)
        
        # Adicionar provedores restantes na ordem de preferência
        all_providers = ["openai", "claude", "mistral", "deepseek", "gemini", "ollama"]
        for provider in all_providers:
            if provider != preferred_provider and provider not in providers_to_try:
                providers_to_try.append(provider)
        
        results = []
        
        for provider in providers_to_try:
            if provider == "mistral":
                result = await self.mistral.generate_code(prompt, language)
            elif provider == "deepseek":
                result = await self.deepseek.generate_code(prompt, language)
            else:
                continue  # Skip outros provedores aqui
            
            if result.get("success"):
                return result
            
            results.append(result)
        
        return {
            "success": False,
            "error": "Nenhum provedor disponível",
            "tried_providers": providers_to_try,
            "errors": results
        }
