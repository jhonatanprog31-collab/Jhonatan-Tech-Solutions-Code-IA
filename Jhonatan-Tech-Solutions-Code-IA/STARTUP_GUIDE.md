# 🚀 GUIA COMPLETO DE INICIALIZAÇÃO

## ⚡ 1 Minuto - Começar Imediatamente (Linux/Mac)

```bash
# Clone (já feito)
cd jhonatan-code-ai

# Configure
cp .env.example .env

# Inicie
bash setup.sh

# Acesse
# Frontend: http://localhost:3000
# API: http://localhost:8000/docs
```

---

## 🪟 1 Minuto - Começar Imediatamente (Windows)

```bash
# Clone (já feito)
cd jhonatan-code-ai

# Configure
copy .env.example .env

# Inicie
setup.bat

# Acesse
# Frontend: http://localhost:3000
# API: http://localhost:8000/docs
```

---

## 📋 5 Minutos - Setup Manual

### 1. Pré-requisitos
```bash
# Verificar Docker
docker --version
docker-compose --version

# Ou instale:
# Mac:   brew install docker
# Linux: apt-get install docker.io docker-compose
# Windows: https://www.docker.com/products/docker-desktop
```

### 2. Configurar Ambiente
```bash
cp .env.example .env
# Editar .env com suas configurações (opcional)
```

### 3. Build e Start
```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Aguardar 30 segundos
sleep 30

# Verificar status
docker-compose ps
```

### 4. Testar
```bash
# API Health
curl http://localhost:8000/health

# Frontend
open http://localhost:3000

# API Docs
open http://localhost:8000/docs
```

---

## 🧪 10 Minutos - Setup com Testes

```bash
# 1. Setup (5 min)
bash setup.sh

# 2. Rodar testes backend (2 min)
docker-compose exec api pytest tests/test_api.py -v

# 3. Explorar API (3 min)
curl http://localhost:8000/docs
```

---

## 📊 Estrutura de Serviços

```
┌─────────────────────────────────────────┐
│   Frontend (Next.js - Port 3000)       │
├─────────────────────────────────────────┤
│   Backend API (FastAPI - Port 8000)    │
├─────────────────────────────────────────┤
│   PostgreSQL (Port 5432)                │
│   Redis (Port 6379)                     │
└─────────────────────────────────────────┘
```

---

## 🔧 Comandos Úteis

### Iniciar/Parar
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart specific service
docker-compose restart api

# View logs
docker-compose logs -f api
```

### Desenvolvimento
```bash
# Backend shell
docker-compose exec api bash

# Run migrations
docker-compose exec api alembic upgrade head

# Create migration
docker-compose exec api alembic revision --autogenerate -m "message"

# Frontend shell
docker-compose exec web bash
```

### Limpeza
```bash
# Remove stopped containers
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Clean Docker system
docker system prune
```

---

## 🚀 URLs Importantes

| Serviço | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| API Docs (ReDoc) | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/health |
| Database (psql) | localhost:5432 |
| Cache (redis-cli) | localhost:6379 |

---

## 🔐 Credenciais Padrão

| Serviço | Usuário | Senha |
|---------|---------|-------|
| PostgreSQL | postgres | postgres123 |
| Redis | (none) | redis123 |
| API | (token-based) | - |

---

## 📝 Primeiros Passos na Aplicação

### 1. Explorar API Docs
1. Acesse: http://localhost:8000/docs
2. Expanda "Languages": GET /api/languages
3. Clique "Try it out"
4. Observe as linguagens suportadas

### 2. Gerar Código via Frontend
1. Acesse: http://localhost:3000/generate
2. Digite um prompt (ex: "Create a Python function to parse JSON")
3. Selecione linguagem: Python
4. Selecione complexidade: Intermediate
5. Clique "Generate Code"
6. Veja o código gerado

### 3. Analisar Código
1. Acesse: http://localhost:8000/docs
2. Expanda "Code Analysis": POST /api/analyze
3. Cole um código Python
4. Veja a análise

### 4. Ver Analytics
1. Acesse: http://localhost:3000/analytics
2. Veja estatísticas do sistema

---

## 🐛 Troubleshooting

### "Port already in use"
```bash
# Find and kill process
lsof -i :8000              # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Change port in .env
API_PORT=8001
```

### "Connection refused"
```bash
# Wait longer for services to start
sleep 30
docker-compose logs

# Restart services
docker-compose restart
```

### "Frontend doesn't load"
```bash
# Check if web service is running
docker-compose ps web

# View web logs
docker-compose logs -f web

# Restart web
docker-compose restart web
```

### "Database connection error"
```bash
# Check database status
docker-compose logs postgres

# Verify DATABASE_URL in .env
# Default: postgresql://postgres:postgres123@postgres:5432/jhonatan_db

# Restart database
docker-compose down
docker volume rm jhonatan_postgres_data
docker-compose up -d
```

---

## 📚 Próximos Passos

1. **Explorar Documentação**
   - Leia: `README.md`
   - Estude: `DEVELOPER_GUIDE.md`

2. **Fazer Seu Primeiro Request**
   ```bash
   curl -X POST http://localhost:8000/api/generate \
     -H "Content-Type: application/json" \
     -d '{
       "prompt": "Create a hello world function",
       "language": "python",
       "complexity": "beginner"
     }'
   ```

3. **Explorar Código**
   - Frontend: `apps/web/`
   - Backend: `backend/app/`
   - Agents: `backend/app/agents/`

4. **Customizar**
   - Adicionar novo agent
   - Customizar templates
   - Adicionar novos endpoints

5. **Deploy**
   - Leia: `DEPLOYMENT_GUIDE.md`
   - Configure CI/CD
   - Deploy em cloud

---

## 📞 Suporte

- **Documentação**: Leia `README.md`
- **API Docs**: http://localhost:8000/docs
- **Email**: contact@jhonatan.tech
- **GitHub Issues**: https://github.com/jhonatan-tech/code-ai/issues

---

**Pronto para começar! 🎉**

```bash
# Um comando para tudo
bash setup.sh && echo "✅ Sistema pronto em http://localhost:3000"
```
