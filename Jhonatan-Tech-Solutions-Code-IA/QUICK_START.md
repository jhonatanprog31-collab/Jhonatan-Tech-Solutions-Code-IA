# ⚡ INÍCIO RÁPIDO - Jhonatan Tech Solutions IA v2.0

## 🚀 5 Minutos para Começar

### 1️⃣ Pré-requisitos (Verificar)
```bash
# Python 3.11+
python --version

# Docker Desktop
docker --version
docker-compose --version

# Git
git --version
```

### 2️⃣ Configuração (1 minuto)
```bash
# Entrar no diretório do projeto
cd /path/to/jhonatan-code-ai

# Copiar arquivo de ambiente
cp .env.example .env
```

### 3️⃣ Iniciar Sistema (2 minutos)
```bash
# Iniciar com Docker Compose
docker-compose up -d

# Aguardar 30 segundos para inicialização
# Pode verificar com:
docker-compose logs
```

### 4️⃣ Testar (1 minuto)
```bash
# Health check
curl http://localhost:8000/health

# Listar linguagens suportadas
curl http://localhost:8000/api/languages
```

### 5️⃣ Acessar Aplicação
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

---

## 📋 Exemplos de API

### Gerar Código Python
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a function to parse JSON",
    "language": "python",
    "complexity": "beginner"
  }'
```

### Gerar Código JavaScript React
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a React component with state management",
    "language": "javascript",
    "complexity": "intermediate",
    "framework": "React"
  }'
```

### Gerar Código Go
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a concurrent goroutine function",
    "language": "go",
    "complexity": "advanced"
  }'
```

### Analisar Código
```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def my_function(x):\n    return x * 2",
    "language": "python"
  }'
```

### Obter Melhores Práticas
```bash
curl http://localhost:8000/api/languages/python
```

### Criar Aplicação
```bash
curl -X POST http://localhost:8000/api/apps \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My AI App",
    "description": "An intelligent application",
    "primary_language": "python"
  }'
```

---

## 🔥 Usar com Insomnia/Postman

### Importar Collection
1. Abra Insomnia ou Postman
2. Clique em "Import"
3. Cole a URL: `http://localhost:8000/openapi.json`
4. Pronto! Todos os endpoints carregados

---

## 🧪 Rodar Testes

```bash
# Todos os testes
cd backend
pytest tests/test_api.py -v

# Teste específico
pytest tests/test_api.py::TestCodeGeneration::test_generate_python_code -v

# Com cobertura
pytest tests/ --cov=app

# Ver resultado HTML
pytest tests/ --cov=app --cov-report=html
# Abra: htmlcov/index.html
```

---

## 📚 Linguagens Suportadas

```
✓ Python        - Funções, Classes, APIs
✓ JavaScript    - Funções, Componentes React
✓ TypeScript    - Interfaces, Generics
✓ Go            - Goroutines, Channels
✓ Java          - Classes, Exception Handling
✓ C#            - Async/await, LINQ
✓ Rust          - Result, Ownership
✓ PHP           - Classes, Type Hints
```

---

## 📊 Endpoints Principais

### Health Check
```
GET /health
GET /ping
```

### Linguagens
```
GET /api/languages
GET /api/languages/python
```

### Agents
```
GET /api/agents
GET /api/agents/python
```

### Code Generation
```
POST /api/generate
POST /api/analyze
GET /api/generated-code
```

### Applications
```
POST /api/apps
GET /api/apps
```

---

## 🐛 Troubleshooting Rápido

### "Porta 8000 em uso"
```bash
docker-compose down
docker system prune
docker-compose up -d
```

### "Erro de conexão"
```bash
docker-compose logs
docker-compose restart
```

### "Frontend não carrega"
```bash
docker-compose restart web
```

### "API não responde"
```bash
docker-compose restart api
```

---

## 📖 Documentação

| Arquivo | Descrição |
|---------|-----------|
| `README.md` | Guia completo |
| `DEVELOPER_GUIDE.md` | Setup para dev |
| `IMPLEMENTATION_CHECKLIST.md` | Status completo |
| `TRANSFORMATION_SUMMARY.md` | O que foi mudado |

---

## 🎯 Fluxo de Desenvolvimento

1. **Fazer mudança**
   ```bash
   # Editar código
   nano backend/app/agents/python_agent.py
   ```

2. **Hot reload**
   ```bash
   # Backend reinicia automaticamente
   docker-compose logs -f api
   ```

3. **Testar**
   ```bash
   pytest backend/tests/test_api.py -v
   ```

4. **Commit**
   ```bash
   git add .
   git commit -m "feat: melhorar agent Python"
   git push
   ```

---

## 💡 Dicas Rápidas

### Limpar Tudo
```bash
docker-compose down
docker system prune
docker-compose up -d
```

### Ver Logs
```bash
docker-compose logs -f api      # API
docker-compose logs -f web      # Frontend
docker-compose logs -f postgres # Database
```

### Executar Comando no Container
```bash
docker-compose exec api pytest tests/ -v
```

### Acessar Shell do Container
```bash
docker-compose exec api bash
```

---

## 🚀 Deploy Rápido

### Variáveis de Ambiente
```bash
# Editar .env
DEBUG=False
ENVIRONMENT=production
SECRET_KEY=seu-super-secret-key
```

### Build e Deploy
```bash
docker-compose build
docker-compose up -d
docker-compose logs
```

---

## 📞 Ajuda Rápida

- 📖 Leia `README.md` - Documentação completa
- 🔧 Veja `DEVELOPER_GUIDE.md` - Como desenvolverd
- ✅ Consulte `IMPLEMENTATION_CHECKLIST.md` - Features
- 🎉 Veja `TRANSFORMATION_SUMMARY.md` - O que mudou

---

## 🎊 Você Está Pronto!

```bash
# 1. Sistema rodando
docker-compose up -d

# 2. Gerar código
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Hello world function",
    "language": "python"
  }'

# 3. Ver documentação
open http://localhost:8000/docs

# 4. Explorar!
```

---

**🚀 Divirta-se desenvolvendo! 🚀**

*Jhonatan Tech Solutions IA - v2.0*
