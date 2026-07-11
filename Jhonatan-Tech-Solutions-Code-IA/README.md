# Jhonatan Tech Solutions IA - v2.0

**AI-Powered Software Engineering Platform with Multi-Language Code Generation**

[![Status](https://img.shields.io/badge/Status-Active-green)](https://github.com/jhonatan-tech/code-ai)
[![Version](https://img.shields.io/badge/Version-2.0.0-blue)](https://github.com/jhonatan-tech/code-ai/releases)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)

---

## 🚀 Visão Geral

**Jhonatan Tech Solutions IA** é uma plataforma completa de engenharia de software alimentada por inteligência artificial, especializada em geração de código em múltiplas linguagens de programação.

### Para Quem?
- 👨‍💻 **Desenvolvedores Junior** - Aprenda padrões e melhores práticas
- 🔧 **Desenvolvedores Pleno** - Acelere desenvolvimento com geração de código
- 🎓 **Desenvolvedores Senior** - Automatize tarefas repetitivas
- 🏢 **Empresas** - Aumente produtividade e qualidade de código

### Linguagens Suportadas (8)

| Linguagem | Agent | Frameworks | Nível |
|-----------|-------|-----------|-------|
| **Python** | PythonAgent | FastAPI, Django, Flask | ⭐⭐⭐ |
| **JavaScript** | JavaScriptAgent | React, Vue, Node.js, Express | ⭐⭐⭐ |
| **TypeScript** | TypeScriptAgent | React, Angular, Node.js | ⭐⭐⭐ |
| **Go** | GoAgent | Gin, Echo | ⭐⭐ |
| **Java** | JavaAgent | Spring, Quarkus | ⭐⭐ |
| **C#** | CSharpAgent | .NET, ASP.NET Core | ⭐⭐ |
| **Rust** | RustAgent | Tokio, Axum | ⭐⭐ |
| **PHP** | PHPAgent | Laravel, Symfony | ⭐⭐ |

---

## 🌟 Características Principais

### 🤖 8 Agentes Especializados
- Cada linguagem com seu próprio agent especializado
- Geração de código adaptada ao contexto e complexidade
- Análise automática de código gerado
- Templates customizados por linguagem

### 💻 Suporte Multi-Nível
```
├── Beginner    - Código simples com estrutura básica
├── Intermediate - Código com boas práticas e tratamento de erros
└── Advanced    - Código com padrões avançados e otimizações
```

### 📊 Funcionalidades Avançadas
- ✅ Geração de código inteligente
- ✅ Análise e validação de código
- ✅ Templates por linguagem
- ✅ Melhores práticas por linguagem
- ✅ Suporte a frameworks específicos
- ✅ API REST completa com documentação
- ✅ Histórico de gerações
- ✅ Analytics em tempo real

### 🏗️ Arquitetura Escalável
```
┌─────────────────────────────────────┐
│     Frontend (Next.js/React)        │
└──────────────┬──────────────────────┘
               │
┌──────────────┴──────────────────────┐
│     FastAPI Backend + Agents         │
│  ┌─────────────────────────────────┐ │
│  │   AgentManager                  │ │
│  │  ┌──────────────────────────────┤ │
│  │  │ Python │ JS │ Go │ Java ...  │ │
│  │  └──────────────────────────────┤ │
│  └─────────────────────────────────┘ │
└──────────────┬──────────────────────┘
               │
    ┌──────────┼──────────┐
    ▼          ▼          ▼
PostgreSQL  Redis      Celery
(Data)      (Cache)    (Queue)
```

---

## 📦 Pré-requisitos

- Python 3.11+
- Node.js 18+
- Docker Desktop 4.0+
- Git
- 8GB RAM
- 20GB espaço em disco

---

## 🚀 Instalação Rápida

### 1️⃣ Clone o Repositório
```bash
git clone https://github.com/jhonatan-tech/code-ai.git
cd code-ai
```

### 2️⃣ Configure Ambiente
```bash
cp .env.example .env
# Edite .env com suas configurações
```

### 3️⃣ Inicie com Docker
```bash
docker-compose up -d
```

### 4️⃣ Acesse a Aplicação
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

---

## 📚 Exemplos de Uso

### Gerar Código Python
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a function to parse JSON and validate schema",
    "language": "python",
    "complexity": "intermediate",
    "framework": "FastAPI"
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

### Listar Linguagens Suportadas
```bash
curl http://localhost:8000/api/languages
```

### Obter Informações de um Agent
```bash
curl http://localhost:8000/api/agents/python
```

---

## 🎯 Endpoints da API

### 🏥 Health & Status
```
GET /              - Root endpoint
GET /health        - Health check
GET /ping          - Ping endpoint
GET /api/status    - System status
```

### 💻 Code Generation
```
POST /api/generate              - Generate code from prompt
POST /api/analyze               - Analyze generated code
GET  /api/generated-code        - List all generated codes
GET  /api/generated-code/{id}   - Get specific code
DELETE /api/generated-code/{id} - Delete generated code
```

### 🗣️ Languages & Agents
```
GET /api/languages              - List supported languages
GET /api/languages/{language}   - Get language info
GET /api/agents                 - List all agents
GET /api/agents/{language}      - Get agent info
```

### 📱 Applications
```
POST /api/apps              - Create application
GET  /api/apps              - List applications
GET  /api/apps/{app_id}     - Get specific app
DELETE /api/apps/{app_id}   - Delete app
```

### 📊 Analytics
```
GET /api/analytics - Get analytics data
```

---

## 🧪 Testes

### Executar Todos os Testes
```bash
cd backend
pytest tests/ -v --cov=app
```

### Executar Teste Específico
```bash
pytest tests/test_api.py::TestCodeGeneration::test_generate_python_code -v
```

### Ver Cobertura
```bash
pytest tests/ --cov=app --cov-report=html
```

---

## 🛠️ Desenvolvimento

### Setup Local
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt

# Frontend
cd apps/web
npm install
npm run dev
```

### Executar Backend
```bash
cd backend
uvicorn app.main:app --reload
```

### Executar Frontend
```bash
cd apps/web
npm run dev
```

---

## 📖 Documentação da API

Acesse a documentação interativa em:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🔧 Configuração Avançada

### Variáveis de Ambiente (.env)
```bash
# Aplicação
DEBUG=False
ENVIRONMENT=production
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/jhonatan_db
DB_USER=postgres
DB_PASSWORD=secure_password
DB_NAME=jhonatan_db
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379

# API
API_PORT=8000
WEB_PORT=3000

# Security
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Node
NODE_ENV=production
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 🚢 Deployment

### Docker Compose (Local/Dev)
```bash
docker-compose up -d
docker-compose logs -f
docker-compose down
```

### Production
```bash
# Build images
docker-compose -f docker-compose.yml build

# Deploy
docker-compose -f docker-compose.yml up -d

# Monitor
docker-compose -f docker-compose.yml logs -f
```

---

## 🤝 Contribuindo

1. Fork o repositório
2. Crie uma branch (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

---

## 📝 Estrutura do Projeto

```
jhonatan-code-ai/
├── backend/
│   ├── app/
│   │   ├── agents/                 # 8 Agentes especializados
│   │   │   ├── base_agent.py
│   │   │   ├── python_agent.py
│   │   │   ├── javascript_agent.py
│   │   │   ├── go_agent.py
│   │   │   ├── java_agent.py
│   │   │   ├── csharp_agent.py
│   │   │   ├── rust_agent.py
│   │   │   ├── php_agent.py
│   │   │   ├── typescript_agent.py
│   │   │   └── agent_manager.py    # Gerenciador central
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── security.py
│   │   ├── routers/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── utils/
│   │   └── main.py                 # FastAPI App
│   ├── tests/
│   │   └── test_api.py             # Testes completos
│   ├── Dockerfile
│   └── requirements.txt
│
├── apps/
│   ├── web/                        # Next.js Frontend
│   ├── desktop/                    # Electron Desktop
│   └── mobile/                     # React Native Mobile
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
└── LICENSE
```

---

## 🐛 Troubleshooting

### Porta já em uso
```bash
docker-compose down
docker system prune
docker-compose up
```

### Erro de conexão com banco
```bash
docker-compose logs db
docker-compose restart db
```

### Cache corrompido
```bash
rm -rf apps/web/.next
docker-compose rebuild web
```

---

## 📊 Performance

- **Frontend**: ~95 Lighthouse score
- **Backend**: <100ms average response time
- **API**: Documentação Swagger gerada automaticamente
- **Docker**: Imagens otimizadas ~200MB

---

## 🔐 Segurança

- ✅ JWT Authentication
- ✅ Password hashing com bcrypt
- ✅ CORS configurado
- ✅ Security headers
- ✅ Input validation com Pydantic
- ✅ Security scanning (Bandit)
- ✅ CodeQL analysis

---

## 📞 Suporte

- 📧 Email: contact@jhonatan.tech
- 🌐 Website: https://jhonatan.tech
- 🐙 GitHub: @jhonatan-tech
- 💬 Issues: https://github.com/jhonatan-tech/code-ai/issues

---

## 📄 Licença

Este projeto está licenciado sob a MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

## 👏 Agradecimentos

- FastAPI community
- OpenAI/Claude for inspiration
- Docker ecosystem
- GitHub Actions
- Comunidade open source

---

**Desenvolvido com ❤️ por Jhonatan Tech Solutions**

⭐ Se este projeto foi útil, considere dar uma estrela!

---

*Versão: 2.0.0 | Status: Production Ready ✅ | Última atualização: 2024*
