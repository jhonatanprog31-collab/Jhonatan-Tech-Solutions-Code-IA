# ⚡ QUICK START - AÇÕES IMEDIATAS
**Jhonatan Tech Solutions Code IA**

Guia de 7 dias para consolidação + início FASE 2.

---

## 📅 DIA 1-2: VALIDAÇÃO & TESTES

### Passo 1: Rebuild com Correções ✅
```bash
cd "C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES Desenvolvendo\Jhonatan-Tech-Solutions-Code-IA"

# Rebuild images com novo requirements
docker-compose build api

# Iniciar serviços
docker-compose up -d

# Aguardar 30-40 segundos
```

### Passo 2: Verificar Health ✅
```bash
# Ver status dos containers
docker-compose ps

# Deve mostrar algo como:
# NAME                    STATUS          PORTS
# jhonatan-postgres       Up 30s (healthy)
# jhonatan-redis          Up 30s (healthy)
# jhonatan-api            Up 20s (healthy)
# jhonatan-web            Up 20s (healthy)

# Testar API
curl http://localhost:8000/health

# Resposta esperada:
# {"status":"healthy","service":"Jhonatan Tech Solutions IA","version":"3.0.0"}
```

### Passo 3: Acessar Swagger Docs
```
Abrir browser:
http://localhost:8000/docs

Deve mostrar:
- GET /
- GET /health
- GET /ping
- /api/v1/auth/* endpoints
```

### Passo 4: Testar Frontend
```bash
# No browser:
http://localhost:3000

# Se não carregar:
docker-compose logs web

# Ver erro e corrigir conforme necessário
```

---

## 📋 DIA 3: CONSOLIDAÇÃO DE ROUTERS

### Problema
```
Arquivos duplicados/conflitantes:
├── routers/auth.py (antigo?)
├── routers/auth_routes.py (usado)
├── routers/code.py (antigo?)
├── routers/ide.py (antigo?)
└── routers/ide_routes.py (novo?)
```

### Checklist
```bash
# 1. Verificar quais estão em uso em main.py
grep "from app.routers" backend/app/main.py

# Saída esperada:
# from app.routers.auth_routes import router as auth_router
# from app.routers.llm_routes import router as llm_router
# from app.routers.ide_routes import router as ide_router
# ...

# 2. Verificar conteúdo dos arquivos "antigos"
cat backend/app/routers/auth.py      # Vazio ou código?
cat backend/app/routers/code.py      # Vazio ou código?
cat backend/app/routers/ide.py       # Vazio ou código?

# 3. Se estiverem vazios ou duplicados:
# DELETAR os "antigos" e manter os "novos"

# 4. Testar endpoints após limpeza
docker-compose restart api
docker-compose logs -f api
```

### Ação Recomendada
```
Se auth.py/code.py/ide.py estão VAZIOS:
  [ ] DELETE esses arquivos
  [ ] Commit no git (git rm)
  
Se têm CÓDIGO:
  [ ] MERGE no arquivo correspondente (_routes)
  [ ] Testar endpoints
  [ ] DELETE original
```

---

## 🧪 DIA 4: TESTES FASE 1

### Setup
```bash
cd backend

# Criar ou usar venv existente
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt

# Instalar dev dependencies
pip install pytest pytest-cov pytest-asyncio
```

### Executar Testes
```bash
# Se houver testes existentes
pytest tests/ -v --cov=app

# Se não houver, criar teste básico
# touch tests/test_auth_basic.py
```

### Exemplo de Teste (copie em `tests/test_auth.py`)
```python
# -*- coding: utf-8 -*-
"""Basic auth tests"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "service" in response.json()

def test_ping():
    """Test ping endpoint"""
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.json()["message"] == "pong"

# Run: pytest tests/test_auth.py -v
```

---

## 🔄 DIA 5: SETUP CI/CD BÁSICO

### GitHub Actions Setup
```bash
cd .github/workflows/

# Criar arquivo ci.yml
touch ci.yml
```

### Conteúdo (`ci.yml`)
```yaml
name: CI/CD

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install pytest pytest-cov
      
      - name: Lint with flake8
        run: |
          flake8 backend/app --count --select=E9,F63,F7,F82 --show-source --statistics
      
      - name: Run tests
        run: |
          cd backend
          pytest tests/ -v --cov=app
      
      - name: Build Docker images
        run: docker-compose build
```

### Commit & Push
```bash
git add .github/workflows/ci.yml
git commit -m "Add CI/CD pipeline"
git push origin main
```

---

## 🎯 DIA 6: ENDPOINT VALIDATION

### Manual Testing
```bash
# 1. HEALTH
curl -X GET http://localhost:8000/health
# Esperado: {"status":"healthy",...}

# 2. ROOT
curl -X GET http://localhost:8000/
# Esperado: {"service":"Jhonatan Tech Solutions IA",...}

# 3. SWAGGER DOCS
curl -X GET http://localhost:8000/docs
# Esperado: HTML page

# 4. OPENAPI JSON
curl -X GET http://localhost:8000/openapi.json | jq .
# Esperado: OpenAPI spec JSON
```

### Swagger UI Testing (via browser)
```
1. Abrir: http://localhost:8000/docs
2. Expandir: /api/v1/auth
3. Tentar: POST /api/v1/auth/register
   {
     "email": "test@example.com",
     "username": "testuser",
     "full_name": "Test User",
     "password": "SecurePass123"
   }
4. Verificar: Status 200 + user_id retornado
```

### Checklist
```
[ ] GET / - OK
[ ] GET /health - OK
[ ] GET /ping - OK
[ ] GET /docs - OK
[ ] POST /api/v1/auth/register - OK
[ ] POST /api/v1/auth/login - OK (se user registrado)
[ ] GET /api/v1/auth/me - OK (com token)
[ ] POST /api/v1/auth/refresh - OK (com refresh token)
[ ] POST /api/v1/auth/logout - OK
```

---

## 📊 DIA 7: PLANEJAMENTO FASE 2

### Revisar ADR-004 (LLM)
```bash
cat ADR_DECISIONS.md | grep -A 50 "ADR-004"
```

**Resumo:**
- ✅ OpenAI GPT-4 como primário
- ✅ Claude Opus como backup
- ✅ Ollama para offline

### Criar API Key OpenAI
```
1. Ir para: https://platform.openai.com/api-keys
2. Login com conta (criar se necessário)
3. Click: "Create new secret key"
4. COPIAR a chave
5. SALVAR em local seguro
6. Adicionar a .env:
   OPENAI_API_KEY=sk-...
```

### Estrutura para FASE 2
```bash
mkdir -p backend/app/services/llm
mkdir -p backend/app/agents

# Arquivos principais
touch backend/app/services/llm/base_llm_service.py
touch backend/app/services/llm/openai_service.py
touch backend/app/services/llm/anthropic_service.py
touch backend/app/services/llm/ollama_service.py
touch backend/app/agents/base_agent.py
touch backend/app/agents/python_agent.py
# ... mais agents

# Routers
touch backend/app/routers/llm_routes_impl.py  # Implementation
```

### Spec Inicial (copie para `backend/app/agents/base_agent.py`)
```python
# -*- coding: utf-8 -*-
"""Base Agent"""
from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgent(ABC):
    """Abstract base agent"""
    
    def __init__(self, language: str, framework: str = None):
        self.language = language
        self.framework = framework
    
    @abstractmethod
    def generate_code(self, prompt: str, complexity: str = "intermediate") -> str:
        """Generate code from prompt"""
        pass
    
    @abstractmethod
    def get_best_practices(self) -> Dict[str, Any]:
        """Get language best practices"""
        pass
    
    @abstractmethod
    def validate_code(self, code: str) -> Dict[str, Any]:
        """Validate generated code"""
        pass

# Implementação específica
class PythonAgent(BaseAgent):
    def __init__(self, framework: str = "fastapi"):
        super().__init__(language="python", framework=framework)
    
    def generate_code(self, prompt: str, complexity: str = "intermediate") -> str:
        # TODO: Implementar com OpenAI
        pass
    
    # ... implementar outros métodos
```

### TODO List para FASE 2
```
Week 1:
  [ ] OpenAI service implementation
  [ ] Prompt template framework
  [ ] Base agent class
  
Week 2:
  [ ] Implement 8 language agents
  [ ] Code generation pipeline
  [ ] Validation service
  
Week 3:
  [ ] API endpoints
  [ ] Integration tests
  [ ] Documentation
  
Week 4:
  [ ] Performance optimization
  [ ] Cost tracking
  [ ] Release v3.1.0
```

---

## 📈 PROGRESSO ESPERADO

```
Dia 1-2: ██████░░░░░░ 30% (Validação)
Dia 3-4: ████████░░░░ 50% (Consolidação)
Dia 5-6: ██████████░░ 75% (CI/CD + Testes)
Dia 7:   ████████████ 100% (Planejamento)

Após Dia 7: Iniciar FASE 2 com confiança ✅
```

---

## 🆘 TROUBLESHOOTING

### "Docker não conecta"
```bash
# Solução 1: Reiniciar Docker
docker-compose down
docker system prune -f
docker-compose up -d

# Solução 2: Ver logs
docker-compose logs -f

# Solução 3: Verificar portas
netstat -an | grep 8000
netstat -an | grep 3000
```

### "Import errors no código"
```bash
# Solução: Reinstalar requirements
docker-compose exec api pip install -r requirements.txt

# Ou rebuild
docker-compose build api --no-cache
```

### "Frontend não carrega"
```bash
# Ver logs
docker-compose logs web

# Se erro de build:
docker-compose build web --no-cache

# Se erro de startup:
docker-compose restart web
```

### "Database connection failed"
```bash
# Verificar PostgreSQL
docker-compose logs postgres

# Testar conexão
docker-compose exec api python -c "import psycopg; psycopg.connect('postgresql://...')"

# Reset database
docker volume rm jhonatan_postgres_data
docker-compose up -d postgres
```

---

## ✅ CHECKLIST FINAL (DIA 7)

- [ ] docker-compose up funciona
- [ ] Todos endpoints testados
- [ ] Routers consolidados
- [ ] Testes básicos criados
- [ ] CI/CD pipeline setup
- [ ] GitHub Actions running
- [ ] Frontend validado
- [ ] FASE 2 spec criada
- [ ] OpenAI API key obtida
- [ ] Estrutura LLM criada
- [ ] Documentação atualizada

---

## 🚀 PRÓXIMA SEMANA: FASE 2

```
Se todos os checkboxes acima ✅:
  
Week 2-4: 60 horas desenvolvendo FASE 2
├─ OpenAI GPT-4 integration
├─ 8 Language Agents
├─ Code generation
├─ API endpoints
└─ Testes

Resultado: v3.1.0 com IA funcional! 🎉
```

---

## 📞 SUPORTE

**Logs:**
```bash
docker-compose logs -f api    # Backend
docker-compose logs -f web    # Frontend
docker-compose logs -f postgres # Database
```

**Database:**
```bash
docker-compose exec postgres psql -U postgres -d jhonatan_db -c "SELECT * FROM users;"
```

**Shell Access:**
```bash
docker-compose exec api bash
docker-compose exec web bash
```

---

**Status:** 🟡 PRÓXIMOS 7 DIAS DEFINIDOS  
**Tempo Estimado:** 40 horas de desenvolvimento  
**Objetivo:** v3.1.0 com FASE 2 complete  

**Começar agora!** 🚀

