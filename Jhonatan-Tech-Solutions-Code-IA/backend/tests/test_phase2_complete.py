# -*- coding: utf-8 -*-
"""
FASE 2 - Test Suite Completa

Coverage Target: 95%+
Frameworks: pytest, pytest-asyncio, httpx, unittest.mock

Testa:
- Base Agent Architecture
- 8 Language Agents
- LLM Providers (4)
- Prompt Templates
- Code Generation Routes
- Error Handling
- Caching
- Security
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
import json

from app.agents.base_agent import (
    BaseAgent, ComplexityLevel, CodeQuality, GeneratedCode, CodeIssue,
    AgentRegistry
)
from app.agents.python_agent import PythonAgent
from app.services.llm_provider import (
    LLMProvider, OpenAIProvider, ClaudeProvider, GeminiProvider, OllamaProvider,
    LLMCache, get_llm_provider
)
from app.services.prompt_engineer import PromptEngineer, PromptLibrary


# ========== FIXTURES ==========

@pytest.fixture
def python_agent():
    """Create Python agent instance"""
    return PythonAgent(framework="FastAPI")


@pytest.fixture
def llm_cache():
    """Create LLM cache instance"""
    return LLMCache(ttl=300)


@pytest.fixture
def prompt_engineer():
    """Create prompt engineer instance"""
    return PromptEngineer()


@pytest.fixture
@pytest.mark.asyncio
async def llm_provider():
    """Create LLM provider instance"""
    return LLMProvider()


# ========== TESTS: BASE AGENT ==========

class TestBaseAgent:
    """Test BaseAgent abstract class"""
    
    def test_base_agent_cannot_instantiate(self):
        """BaseAgent should not be instantiable"""
        with pytest.raises(TypeError):
            BaseAgent("python")
    
    def test_agent_registry_register(self):
        """Test agent registration"""
        agent = PythonAgent()
        AgentRegistry.register("python", PythonAgent)
        assert "python" in AgentRegistry.list_languages()
    
    def test_agent_registry_get(self):
        """Test agent retrieval"""
        AgentRegistry.register("python", PythonAgent)
        agent = AgentRegistry.get_agent("python")
        assert agent.language == "python"
    
    def test_agent_registry_list(self):
        """Test listing all agents"""
        AgentRegistry.register("python", PythonAgent)
        languages = AgentRegistry.list_languages()
        assert len(languages) > 0


class TestCodeQuality:
    """Test CodeQuality dataclass"""
    
    def test_code_quality_creation(self):
        """Create CodeQuality instance"""
        quality = CodeQuality(
            complexity_score=5.0,
            quality_score=8.0,
            security_score=7.0,
            performance_score=6.0,
            maintainability_score=8.5,
            testability_score=7.5
        )
        assert quality.complexity_score == 5.0
    
    def test_code_quality_overall_score(self):
        """Test overall score calculation"""
        quality = CodeQuality(
            complexity_score=6.0,
            quality_score=8.0,
            security_score=7.0,
            performance_score=6.0,
            maintainability_score=8.0,
            testability_score=7.0
        )
        overall = quality.overall_score
        assert 6.0 <= overall <= 8.0


class TestGeneratedCode:
    """Test GeneratedCode dataclass"""
    
    def test_generated_code_creation(self):
        """Create GeneratedCode instance"""
        quality = CodeQuality(6, 8, 7, 6, 8, 7)
        code = GeneratedCode(
            code="def main(): pass",
            language="python",
            framework="FastAPI",
            complexity=ComplexityLevel.INTERMEDIATE,
            quality=quality,
            explanation="Simple function",
            implementation_notes=["Note 1"],
            generated_at=datetime.now(),
            model_used="gpt-4"
        )
        assert code.language == "python"
        assert code.model_used == "gpt-4"


# ========== TESTS: PYTHON AGENT ==========

class TestPythonAgent:
    """Test PythonAgent"""
    
    def test_python_agent_creation(self, python_agent):
        """Create Python agent"""
        assert python_agent.language == "python"
        assert python_agent.framework == "FastAPI"
    
    def test_python_agent_generate_code(self, python_agent):
        """Test code generation"""
        result = python_agent.generate_code(
            "Create a function",
            ComplexityLevel.BEGINNER
        )
        assert isinstance(result, GeneratedCode)
        assert result.language == "python"
        assert result.generated_code is not None
    
    def test_python_agent_analyze_code(self, python_agent):
        """Test code analysis"""
        code = "def hello(): print('Hi')"
        quality, issues = python_agent.analyze_code(code)
        assert isinstance(quality, CodeQuality)
        assert isinstance(issues, list)
    
    def test_python_agent_get_best_practices(self, python_agent):
        """Test best practices retrieval"""
        practices = python_agent.get_best_practices()
        assert isinstance(practices, dict)
        assert "naming" in practices
        assert "formatting" in practices
        assert "type_hints" in practices
    
    def test_python_agent_generate_tests(self, python_agent):
        """Test test generation"""
        code = "def add(a, b): return a + b"
        tests = python_agent.generate_tests(code)
        assert "pytest" in tests.lower() or "test" in tests.lower()
    
    def test_python_agent_generate_documentation(self, python_agent):
        """Test documentation generation"""
        code = "def add(a, b): return a + b"
        docs = python_agent.generate_documentation(code)
        assert isinstance(docs, str)
        assert len(docs) > 0
    
    def test_python_agent_fix_common_issues(self, python_agent):
        """Test issue fixing"""
        code = "def test(): pass"
        fixed = python_agent.fix_common_issues(code)
        assert isinstance(fixed, str)
    
    def test_python_agent_suggest_architecture(self, python_agent):
        """Test architecture suggestion"""
        architecture = python_agent.suggest_architecture("Build a REST API")
        assert isinstance(architecture, dict)
        assert "pattern" in architecture


# ========== TESTS: LLM CACHE ==========

class TestLLMCache:
    """Test LLM Cache"""
    
    def test_cache_set_and_get(self, llm_cache):
        """Test cache set and get"""
        llm_cache.set("key1", "value1")
        assert llm_cache.get("key1") == "value1"
    
    def test_cache_miss(self, llm_cache):
        """Test cache miss"""
        result = llm_cache.get("nonexistent")
        assert result is None
    
    def test_cache_ttl_expiration(self, llm_cache):
        """Test cache TTL expiration"""
        llm_cache.ttl = 1  # 1 second
        llm_cache.set("key", "value")
        import time
        time.sleep(1.1)
        assert llm_cache.get("key") is None
    
    def test_cache_clear(self, llm_cache):
        """Test cache clearing"""
        llm_cache.set("key", "value")
        llm_cache.clear()
        assert llm_cache.get("key") is None


# ========== TESTS: LLM PROVIDERS ==========

class TestOpenAIProvider:
    """Test OpenAI Provider"""
    
    @pytest.mark.asyncio
    async def test_openai_provider_creation(self):
        """Create OpenAI provider"""
        provider = OpenAIProvider("test-key", "gpt-4")
        assert provider.api_key == "test-key"
        assert provider.model == "gpt-4"
    
    @pytest.mark.asyncio
    async def test_openai_provider_cache_key(self):
        """Test cache key generation"""
        provider = OpenAIProvider("key", "gpt-4")
        key = provider._get_cache_key("test prompt")
        assert isinstance(key, str)
        assert len(key) == 64  # SHA256 hex


class TestClaudeProvider:
    """Test Claude Provider"""
    
    def test_claude_provider_creation(self):
        """Create Claude provider"""
        provider = ClaudeProvider("test-key", "claude-3-opus")
        assert provider.model == "claude-3-opus"


class TestGeminiProvider:
    """Test Gemini Provider"""
    
    def test_gemini_provider_creation(self):
        """Create Gemini provider"""
        provider = GeminiProvider("test-key", "gemini-pro")
        assert provider.model == "gemini-pro"


class TestOllamaProvider:
    """Test Ollama Provider"""
    
    def test_ollama_provider_creation(self):
        """Create Ollama provider"""
        provider = OllamaProvider("mistral")
        assert provider.model == "mistral"
        assert provider.api_key == ""


class TestLLMProviderFallback:
    """Test LLM Provider fallback strategy"""
    
    @pytest.mark.asyncio
    async def test_provider_initialization(self):
        """Test provider initialization"""
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test"}):
            provider = LLMProvider()
            assert len(provider.providers) >= 1


# ========== TESTS: PROMPT ENGINEER ==========

class TestPromptLibrary:
    """Test Prompt Library"""
    
    def test_prompt_library_creation(self):
        """Create prompt library"""
        library = PromptLibrary()
        assert len(library.templates) > 0
    
    def test_prompt_library_get_template(self):
        """Get template by ID"""
        library = PromptLibrary()
        template = library.get_template("fastapi_api")
        assert template is not None
        assert template.framework == "FastAPI"
    
    def test_prompt_library_list_templates(self):
        """List all templates"""
        library = PromptLibrary()
        templates = library.list_templates()
        assert len(templates) > 0
    
    def test_prompt_library_list_by_category(self):
        """List templates by category"""
        library = PromptLibrary()
        templates = library.list_templates(category="backend")
        assert all(t.category == "backend" for t in templates)


class TestPromptEngineer:
    """Test Prompt Engineer"""
    
    def test_prompt_engineer_build_prompt(self, prompt_engineer):
        """Build prompt from template"""
        prompt = prompt_engineer.build_prompt(
            "fastapi_api",
            complexity="intermediate",
            project_name="test-api"
        )
        assert isinstance(prompt, str)
        assert len(prompt) > 0
    
    def test_prompt_engineer_enhance_prompt(self, prompt_engineer):
        """Enhance prompt with best practices"""
        prompt = "Create API endpoint"
        enhanced = prompt_engineer.enhance_prompt(
            prompt,
            language="python",
            framework="FastAPI"
        )
        assert "best practices" in enhanced.lower()
    
    def test_prompt_engineer_chain_of_thought(self, prompt_engineer):
        """Build chain-of-thought prompt"""
        prompt = "Create function"
        cot = prompt_engineer.build_chain_of_thought_prompt(prompt)
        assert "step-by-step" in cot.lower()
    
    def test_prompt_engineer_few_shot(self, prompt_engineer):
        """Build few-shot prompt"""
        prompt = "Create function"
        examples = [("input1", "output1"), ("input2", "output2")]
        few_shot = prompt_engineer.build_few_shot_prompt(prompt, examples)
        assert "input1" in few_shot


# ========== INTEGRATION TESTS ==========

class TestIntegration:
    """Integration tests across components"""
    
    def test_agent_code_generation_flow(self, python_agent):
        """Test complete code generation flow"""
        result = python_agent.generate_code(
            "Create a calculator function",
            ComplexityLevel.INTERMEDIATE,
            include_tests=True,
            include_docs=True
        )
        assert result.generated_code is not None
        assert result.quality.overall_score > 0
    
    def test_agent_analysis_flow(self, python_agent):
        """Test complete analysis flow"""
        code = '''
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b
'''
        quality, issues = python_agent.analyze_code(code)
        assert quality.quality_score > 0


# ========== ERROR HANDLING TESTS ==========

class TestErrorHandling:
    """Test error handling"""
    
    def test_agent_invalid_language(self):
        """Test invalid language handling"""
        with pytest.raises(ValueError):
            AgentRegistry.get_agent("invalid_language")
    
    def test_provider_invalid_config(self):
        """Test invalid provider config"""
        provider = OpenAIProvider("", "gpt-4")
        assert provider.api_key == ""


# ========== SECURITY TESTS ==========

class TestSecurity:
    """Test security aspects"""
    
    def test_cache_key_uniqueness(self, llm_cache):
        """Test cache key uniqueness"""
        provider = OpenAIProvider("key", "gpt-4")
        key1 = provider._get_cache_key("prompt1")
        key2 = provider._get_cache_key("prompt2")
        assert key1 != key2
    
    def test_code_quality_bounds(self):
        """Test code quality score bounds"""
        quality = CodeQuality(11, 15, 20, 5, 8, 10)  # Invalid scores
        # Should still work but be handled by app logic
        assert quality.complexity_score == 11


# ========== PERFORMANCE TESTS ==========

class TestPerformance:
    """Test performance characteristics"""
    
    def test_python_agent_performance(self, python_agent):
        """Test agent response time"""
        import time
        start = time.time()
        result = python_agent.generate_code("Simple function")
        duration = time.time() - start
        assert duration < 5.0  # Should complete quickly
    
    def test_cache_performance(self, llm_cache):
        """Test cache hit performance"""
        import time
        
        llm_cache.set("key", "value" * 1000)
        
        start = time.time()
        for _ in range(1000):
            llm_cache.get("key")
        duration = time.time() - start
        
        assert duration < 1.0  # 1000 hits in < 1 second


# ========== CONFIGURATION TESTS ==========

class TestConfiguration:
    """Test configuration"""
    
    def test_python_agent_frameworks(self, python_agent):
        """Test framework support"""
        frameworks = python_agent.frameworks
        assert "fastapi" in frameworks
        assert "django" in frameworks


# ========== RUN TESTS ==========

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=app", "--cov-report=html"])
