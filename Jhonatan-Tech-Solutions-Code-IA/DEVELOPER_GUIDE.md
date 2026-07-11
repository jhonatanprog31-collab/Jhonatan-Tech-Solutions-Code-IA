# Guia do Desenvolvedor - Jhonatan Tech Solutions IA

## 🎯 Objetivo

Este guia fornece instruções detalhadas para desenvolvedores que desejam trabalhar com a plataforma **Jhonatan Tech Solutions IA**.

---

## 📋 Índice

1. [Setup Local](#setup-local)
2. [Estrutura do Projeto](#estrutura-do-projeto)
3. [Desenvolvendo Agents](#desenvolvendo-agents)
4. [Testando](#testando)
5. [Debugging](#debugging)
6. [Deployment](#deployment)
7. [Boas Práticas](#boas-práticas)

---

## 🚀 Setup Local

### Pré-requisitos
- Python 3.11+
- Node.js 18+
- Docker Desktop
- Git

### 1. Clonar Repositório
```bash
git clone https://github.com/jhonatan-tech/code-ai.git
cd code-ai
```

### 2. Setup Backend
```bash
# Criar virtual environment
cd backend
python -m venv venv

# Ativar ambiente
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt

# Criar diretórios necessários
mkdir -p logs
```

### 3. Setup Frontend
```bash
cd ../apps/web
npm install
```

### 4. Configurar Ambiente
```bash
cd ../..
cp .env.example .env

# Editar .env com suas configurações
# Windows: notepad .env
# Mac/Linux: nano .env
```

### 5. Iniciar com Docker
```bash
docker-compose up -d

# Verificar status
docker-compose logs -f
```

---

## 📁 Estrutura do Projeto

### Backend (FastAPI)
```
backend/
├── app/
│   ├── agents/                 # Agentes especializados
│   │   ├── __init__.py
│   │   ├── base_agent.py       # Classe base abstrata
│   │   ├── python_agent.py     # Agente Python
│   │   ├── javascript_agent.py # Agente JavaScript
│   │   ├── go_agent.py         # Agente Go
│   │   ├── java_agent.py       # Agente Java
│   │   ├── csharp_agent.py     # Agente C#
│   │   ├── rust_agent.py       # Agente Rust
│   │   ├── php_agent.py        # Agente PHP
│   │   ├── typescript_agent.py # Agente TypeScript
│   │   └── agent_manager.py    # Gerenciador central
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # Configurações
│   │   ├── database.py         # Database setup
│   │   └── security.py         # Segurança JWT
│   │
│   ├── routers/                # Endpoints (será expandido)
│   ├── models/                 # SQLAlchemy models
│   ├── schemas/                # Pydantic schemas
│   ├── utils/                  # Utilidades
│   └── main.py                 # Aplicação FastAPI
│
├── tests/
│   ├── test_api.py             # Testes da API
│   └── conftest.py             # Configuração pytest
│
├── Dockerfile
├── requirements.txt
└── pytest.ini
```

### Frontend (Next.js)
```
apps/web/
├── pages/
├── components/
├── styles/
├── public/
├── package.json
└── next.config.js
```

---

## 🤖 Desenvolvendo Agents

### Estrutura de um Agent

Todos os agents herdam de `BaseAgent`:

```python
from app.agents.base_agent import BaseAgent
from typing import Dict, List, Optional, Any

class MyLanguageAgent(BaseAgent):
    def __init__(self):
        super().__init__("MyLanguageAgent", "mylang", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        """Validar entrada"""
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Gerar código"""
        # Implementar lógica de geração
        code = "// generated code"
        return {
            "code": code,
            "language": "mylang",
            "complexity": context.get("complexity", "beginner"),
            "status": "success"
        }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        """Analisar código"""
        return {
            "functions_count": code.count("function"),
            "lines_of_code": len(code.split("\n"))
        }
    
    def get_templates(self) -> Dict[str, str]:
        """Templates disponíveis"""
        return {
            "function": "template code",
            "class": "template code"
        }
    
    def get_best_practices(self) -> List[str]:
        """Melhores práticas"""
        return [
            "Use descriptive names",
            "Add documentation"
        ]
```

### Registrar um Agent

1. Criar arquivo `my_language_agent.py` em `backend/app/agents/`
2. Implementar a classe herdando de `BaseAgent`
3. Adicionar ao `__init__.py`:
```python
from .my_language_agent import MyLanguageAgent
__all__ = [..., "MyLanguageAgent"]
```

4. Registrar em `agent_manager.py`:
```python
self.agents["mylang"] = MyLanguageAgent()
```

---

## 🧪 Testando

### Executar Todos os Testes
```bash
cd backend
pytest tests/ -v
```

### Executar com Cobertura
```bash
pytest tests/ --cov=app --cov-report=html
```

### Teste Específico
```bash
pytest tests/test_api.py::TestCodeGeneration::test_generate_python_code -v
```

### Modo Watch (auto-reload)
```bash
pytest-watch tests/
```

### Estrutura de Testes
```python
class TestMyFeature:
    """Grupo de testes relacionados"""
    
    def test_something_works(self):
        """Teste individual"""
        response = client.get("/endpoint")
        assert response.status_code == 200
```

---

## 🐛 Debugging

### Backend com VS Code

1. Criar `.vscode/launch.json`:
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": ["app.main:app", "--reload"],
            "cwd": "${workspaceFolder}/backend",
            "jinja": true,
            "justMyCode": true
        }
    ]
}
```

2. Pressionar F5 para iniciar debugging

### Logs

```bash
# Ver logs em tempo real
docker-compose logs -f api

# Ver logs de um serviço específico
docker-compose logs -f postgres

# Logs do arquivo
tail -f backend/logs/api.log
```

### Testar Endpoints

```bash
# Python
python -m pdb script.py

# cURL
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt":"test","language":"python"}'

# HTTPie
http POST http://localhost:8000/api/generate \
  prompt="test" language="python"

# Insomnia/Postman
# Interface gráfica - importar collection em docs/
```

---

## 🚢 Deployment

### Docker Compose
```bash
# Build
docker-compose build

# Deploy
docker-compose up -d

# Monitor
docker-compose logs -f

# Stop
docker-compose down
```

### Environment Variables
```bash
# .env para production
DEBUG=False
ENVIRONMENT=production
LOG_LEVEL=INFO
SECRET_KEY=super_secret_key_here_change_this
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379
```

### Verificação pós-deployment
```bash
# Health check
curl http://localhost:8000/health

# API disponível?
curl http://localhost:8000/docs

# Database conectado?
curl http://localhost:8000/api/status
```

---

## ✅ Boas Práticas

### Código Python
- Seguir PEP 8
- Type hints em todas as funções
- Docstrings em todas as classes e métodos
- Testes para cada nova funcionalidade
- Logging ao invés de print()

### Commits
```bash
# Usar mensagens descritivas
git commit -m "feat: add new agent for Kotlin"
git commit -m "fix: handle edge case in code generation"
git commit -m "docs: update README with new endpoints"
git commit -m "test: add tests for agent manager"

# Tipos de commit
feat:    Nova funcionalidade
fix:     Correção de bug
docs:    Documentação
style:   Formatação/style
test:    Testes
refactor: Refatoração
perf:    Performance
chore:   Tarefas diversas
```

### Pull Requests
1. Criar branch: `git checkout -b feature/my-feature`
2. Fazer commits frequentes
3. Push: `git push origin feature/my-feature`
4. Abrir PR no GitHub
5. Aguardar revisão
6. Merge após aprovação

### Code Quality
```bash
# Linting
flake8 backend/app --max-line-length=100

# Formatting
black backend/app

# Type checking
mypy backend/app

# Security
bandit -r backend/app

# Todos
# Rodá antes de commit:
bash scripts/quality-check.sh
```

---

## 🔄 Workflow Típico

### 1. Adicionar Novo Agent
```bash
# Branch
git checkout -b feat/add-kotlin-agent

# Criar arquivo
touch backend/app/agents/kotlin_agent.py

# Implementar agent
# ... código ...

# Testar
pytest tests/test_api.py -v

# Commit
git add .
git commit -m "feat: add Kotlin agent"

# Push
git push origin feat/add-kotlin-agent

# PR no GitHub
```

### 2. Corrigir Bug
```bash
# Branch
git checkout -b fix/code-generation-error

# Localizar e consertar bug
# ... edições ...

# Testar
pytest tests/ -v

# Commit
git commit -m "fix: handle invalid prompt in code generation"

# Push & PR
```

### 3. Melhorar Documentação
```bash
# Branch
git checkout -b docs/update-api-docs

# Editar documentação
# ... edições ...

# Commit
git commit -m "docs: update API documentation"

# Push & PR
```

---

## 📚 Recursos Úteis

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Pydantic](https://docs.pydantic.dev/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Python Testing](https://docs.pytest.org/)
- [Docker Docs](https://docs.docker.com/)
- [Next.js Docs](https://nextjs.org/docs)

---

## 🆘 Problemas Comuns

### "ModuleNotFoundError: No module named 'app'"
```bash
# Solução: executar do diretório correto
cd backend
python -m uvicorn app.main:app --reload
```

### "Port 8000 already in use"
```bash
# Encontrar processo
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Matar processo
kill -9 PID  # macOS/Linux
taskkill /PID PID /F  # Windows
```

### "Database connection refused"
```bash
# Verificar se PostgreSQL está rodando
docker-compose ps

# Reiniciar serviço
docker-compose restart postgres
```

---

## 📞 Suporte

- 💬 Issues: https://github.com/jhonatan-tech/code-ai/issues
- 📧 Email: dev@jhonatan.tech
- 🐙 GitHub: @jhonatan-tech

---

**Happy Coding! 🚀**
