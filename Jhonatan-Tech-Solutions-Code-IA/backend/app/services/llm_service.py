# -*- coding: utf-8 -*-
"""
FASE 2 - LLM Services
"""

import os
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
import time
import json

logger = logging.getLogger(__name__)


class LLMService:
    """LLM Provider Integration Service"""
    
    @staticmethod
    def generate_with_openai(prompt: str, language: str, model: str = "gpt-4") -> Dict[str, Any]:
        """Generate code with OpenAI"""
        try:
            import openai
            
            openai.api_key = os.getenv("OPENAI_API_KEY")
            
            system_prompt = f"""
            You are an expert {language} developer. Generate production-ready code based on the user's request.
            Include:
            - Type hints/annotations
            - Docstrings/comments
            - Error handling
            - Best practices
            - Complete, runnable code
            """
            
            start_time = time.time()
            
            response = openai.ChatCompletion.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            generation_time = time.time() - start_time
            
            code = response['choices'][0]['message']['content']
            tokens_used = response['usage']['total_tokens']
            
            logger.info(f"OpenAI code generation: {language} ({tokens_used} tokens, {generation_time:.2f}s)")
            
            return {
                "code": code,
                "tokens_used": tokens_used,
                "generation_time": generation_time,
                "model_used": model,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"OpenAI error: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    @staticmethod
    def generate_with_claude(prompt: str, language: str, model: str = "claude-3-opus-20240229") -> Dict[str, Any]:
        """Generate code with Claude"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            
            system_prompt = f"""
            You are an expert {language} developer. Generate production-ready code.
            Include type hints, docstrings, error handling, and best practices.
            """
            
            start_time = time.time()
            
            response = client.messages.create(
                model=model,
                max_tokens=2000,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            generation_time = time.time() - start_time
            
            code = response.content[0].text
            tokens_used = response.usage.input_tokens + response.usage.output_tokens
            
            logger.info(f"Claude code generation: {language} ({tokens_used} tokens, {generation_time:.2f}s)")
            
            return {
                "code": code,
                "tokens_used": tokens_used,
                "generation_time": generation_time,
                "model_used": model,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Claude error: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    @staticmethod
    def generate_with_gemini(prompt: str, language: str, model: str = "gemini-pro") -> Dict[str, Any]:
        """Generate code with Google Gemini"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            
            system_prompt = f"You are an expert {language} developer. Generate production-ready code."
            full_prompt = f"{system_prompt}\n\n{prompt}"
            
            start_time = time.time()
            
            model_obj = genai.GenerativeModel(model)
            response = model_obj.generate_content(full_prompt)
            
            generation_time = time.time() - start_time
            
            code = response.text
            
            logger.info(f"Gemini code generation: {language} ({generation_time:.2f}s)")
            
            return {
                "code": code,
                "generation_time": generation_time,
                "model_used": model,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Gemini error: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    @staticmethod
    def generate_with_ollama(prompt: str, language: str, model: str = "mistral") -> Dict[str, Any]:
        """Generate code with Ollama (local)"""
        try:
            import requests
            
            system_prompt = f"You are an expert {language} developer. Generate production-ready code."
            
            start_time = time.time()
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": model,
                    "prompt": f"{system_prompt}\n\n{prompt}",
                    "stream": False,
                    "temperature": 0.7
                },
                timeout=300
            )
            
            generation_time = time.time() - start_time
            
            if response.status_code == 200:
                result = response.json()
                code = result.get("response", "")
                
                logger.info(f"Ollama code generation: {language} ({generation_time:.2f}s)")
                
                return {
                    "code": code,
                    "generation_time": generation_time,
                    "model_used": model,
                    "status": "success"
                }
            else:
                raise Exception(f"Ollama error: {response.text}")
                
        except Exception as e:
            logger.error(f"Ollama error: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    @staticmethod
    def generate_code(
        prompt: str,
        language: str,
        provider: str = "openai",
        complexity: str = "intermediate"
    ) -> Dict[str, Any]:
        """Generate code using specified provider"""
        
        # Add complexity context
        complexity_hints = {
            "beginner": "Write simple, easy-to-understand code with basic features.",
            "intermediate": "Write production-ready code with error handling and best practices.",
            "advanced": "Write optimized, advanced code with design patterns and performance considerations."
        }
        
        full_prompt = f"{complexity_hints.get(complexity, '')}\n\n{prompt}"
        
        providers = {
            "openai": LLMService.generate_with_openai,
            "claude": LLMService.generate_with_claude,
            "gemini": LLMService.generate_with_gemini,
            "ollama": LLMService.generate_with_ollama,
        }
        
        generator = providers.get(provider, LLMService.generate_with_openai)
        return generator(full_prompt, language)


class CodeAnalysisService:
    """Code Analysis Service"""
    
    @staticmethod
    def analyze_code(code: str, language: str) -> Dict[str, Any]:
        """Analyze code quality"""
        
        analysis = {
            "language": language,
            "complexity_score": 0.0,
            "quality_score": 0.0,
            "security_score": 0.0,
            "performance_score": 0.0,
            "issues": [],
            "suggestions": [],
            "best_practices": []
        }
        
        try:
            # Basic analysis
            lines = code.split('\n')
            analysis["lines_of_code"] = len([l for l in lines if l.strip()])
            analysis["functions"] = code.count('def ') + code.count('function ')
            analysis["classes"] = code.count('class ')
            
            # Check for documentation
            has_docstrings = '"""' in code or "'''" in code or '///' in code
            has_comments = '#' in code or '//' in code
            
            # Calculate scores
            analysis["quality_score"] = (
                (3 if has_docstrings else 0) +
                (2 if has_comments else 0) +
                (2 if 'error' in code.lower() or 'exception' in code.lower() else 0) +
                (2 if 'type' in code.lower() or 'Type' in code else 0) +
                (1 if len(lines) < 500 else 0)
            ) / 10.0
            
            analysis["complexity_score"] = min(len(lines) / 100, 1.0)
            
            # Security checks
            security_issues = []
            if 'eval(' in code or 'exec(' in code:
                security_issues.append("Unsafe eval/exec usage detected")
            if 'password' in code.lower() and 'hardcoded' not in code.lower():
                security_issues.append("Check for hardcoded credentials")
            if 'sql' in code.lower() and 'format' in code.lower():
                security_issues.append("Potential SQL injection vulnerability")
                
            analysis["security_score"] = max(0, 1.0 - (len(security_issues) * 0.3))
            analysis["issues"] = security_issues
            
            # Suggestions
            if not has_docstrings:
                analysis["suggestions"].append("Add docstrings/JSDoc comments")
            if not has_comments:
                analysis["suggestions"].append("Add inline comments for complex logic")
            if analysis["complexity_score"] > 0.8:
                analysis["suggestions"].append("Consider breaking into smaller functions")
                
            # Best practices
            analysis["best_practices"] = [
                "Keep functions focused and single-responsibility",
                "Use meaningful variable and function names",
                "Handle errors gracefully",
                "Write tests for critical code paths",
                "Use type hints/annotations"
            ]
            
            analysis["status"] = "success"
            
        except Exception as e:
            logger.error(f"Analysis error: {str(e)}")
            analysis["status"] = "failed"
            analysis["error"] = str(e)
        
        return analysis


class PromptEngineeringService:
    """Prompt Engineering & Template Service"""
    
    @staticmethod
    def optimize_prompt(prompt: str, language: str, framework: Optional[str] = None) -> str:
        """Optimize prompt for better results"""
        
        enhanced_prompt = f"""
        Generate a {language} implementation{f' using {framework}' if framework else ''}.
        
        Requirements:
        1. Complete, production-ready code
        2. Type hints and documentation
        3. Error handling
        4. Follows language best practices
        5. Is testable and maintainable
        
        User request: {prompt}
        """
        
        return enhanced_prompt.strip()
    
    @staticmethod
    def create_backend_prompt(description: str, framework: str = "FastAPI", language: str = "python") -> str:
        """Create prompt for backend generation"""
        
        return f"""
        Create a complete {language} backend application using {framework}.
        
        Description: {description}
        
        Include:
        1. Project structure
        2. Main application file with routes
        3. Models/Database schemas
        4. Validation schemas
        5. Error handling
        6. CORS configuration
        7. Logging
        8. Requirements.txt or equivalent
        9. Dockerfile
        10. docker-compose.yml
        11. Basic README
        
        Make it production-ready with best practices.
        """
    
    @staticmethod
    def create_frontend_prompt(description: str, framework: str = "React", language: str = "javascript") -> str:
        """Create prompt for frontend generation"""
        
        return f"""
        Create a complete {language} frontend application using {framework}.
        
        Description: {description}
        
        Include:
        1. Project structure
        2. Main components
        3. Pages/Routes
        4. Styling (Tailwind CSS or equivalent)
        5. State management
        6. API integration
        7. Error handling
        8. Responsive design
        9. package.json with all dependencies
        10. Basic README
        
        Make it modern and production-ready.
        """
    
    @staticmethod
    def create_mobile_prompt(description: str, framework: str = "React Native", language: str = "javascript") -> str:
        """Create prompt for mobile generation"""
        
        return f"""
        Create a complete mobile application using {framework}.
        
        Description: {description}
        
        Include:
        1. Project structure
        2. Screens/Components
        3. Navigation
        4. State management
        5. API integration
        6. Error handling
        7. Responsive for different screen sizes
        8. package.json with all dependencies
        9. Build configuration
        10. Basic README
        
        Make it functional and production-ready.
        """
