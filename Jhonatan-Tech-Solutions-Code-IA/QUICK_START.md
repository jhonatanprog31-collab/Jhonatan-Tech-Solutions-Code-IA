# 🚀 INÍCIO RÁPIDO - JHONATAN TECH SOLUTIONS CODE AI

## ⏱️ 5 Minutos para Começar

### Passo 1: Verificar Pré-requisitos
```bash
# Verificar Docker
docker --version
# Esperado: Docker version 20.0+

# Verificar Docker Compose
docker-compose --version
# Esperado: Docker Compose version 2.0+
```

### Passo 2: Navegar para o Projeto
```bash
cd "C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES - Copia\Jhonatan-Tech-Solutions-Code-IA"
```

### Passo 3: Copiar Arquivo de Configuração
```bash
# Windows PowerShell
copy .env.example .env

# Ou no Explorer: copiar .env.example e renomear para .env
```

### Passo 4: Iniciar os Serviços
```bash
docker-compose up -d
```

### Passo 5: Aguardar Inicialização
```bash
# Aguarde 20-30 segundos para tudo iniciar
# Você pode acompanhar com:
docker-compose logs -f
```

### Passo 6: Verificar Status
```bash
# Ver containers
docker-compose ps

# Esperado:
# NAME            STATUS              PORTS
# jhonatan-api    Up (healthy)        0.0.0.0:8000->8000
# jhonatan-web    Up (healthy)        0.0.0.0:3000->3000
# jhonatan-postgres  Up (healthy)     0.0.0.0:5432->5432
# jhonatan-redis  Up (healthy)        0.0.0.0:6379->6379
```

### Passo 7: Acessar as Aplicações

**Frontend (Interface Web)**
- URL: http://localhost:3000
- Health Check: http://localhost:3000/health

**API Backend**
- URL Base: http://localhost:8000
- Documentação: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

**Banco de Dados**
- Host: localhost:5432
- User: postgres
- Password: secure_password_change_me (do .env)
- Database: jhonatan_db

**Redis Cache**
- Host: localhost:6379
- Password: redis_password_change_me (do .env)

---

## 🧪 Testar a API

### Health Check (Verificar se está vivo)
```bash
curl http://localhost:8000/health
# Resposta esperada:
# {"status":"healthy","service":"JHONATAN CODE AI","timestamp":"...","version":"1.0.0"}
```

### Status do Sistema
```bash
curl http://localhost:8000/api/status
# Resposta esperada:
# {"status":"operational","apps_count":0,"codes_count":0,"timestamp":"..."}
```

### Listar Linguagens Suportadas
```bash
curl http://localhost:8000/api/code/languages
# Resposta esperada:
# {"languages":["python","javascript","typescript","go","java","csharp","rust","php"],"count":8}
```

### Criar uma Aplicação
```bash
curl -X POST http://localhost:8000/api/apps \
  -H "Content-Type: application/json" \
  -d '{"name":"Meu App","description":"Teste","framework":"python"}'
```

### Gerar Código
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Crie uma função para somar dois números","language":"python"}'
```

---

## 📖 Documentação Importante

**Leia em ordem:**

1. **`RESUMO_IMPLEMENTACAO.md`** - Visão geral do que foi implementado (ESTE ARQUIVO)
2. **`DEPLOYMENT_GUIDE.md`** - Guia completo de uso e deployment
3. **`docs/PRODUCTION_DEPLOYMENT.md`** - Guia de produção
4. **`FINAL_CHECKLIST.md`** - Verificação final

---

## 🛠️ Comandos Úteis

### Gerenciar Serviços
```bash
# Iniciar todos os serviços
docker-compose up -d

# Parar todos os serviços
docker-compose stop

# Reiniciar todos
docker-compose restart

# Parar e remover containers
docker-compose down

# Parar, remover containers E volumes
docker-compose down -v
```

### Ver Logs
```bash
# Todos os serviços
docker-compose logs -f

# Apenas API
docker-compose logs -f api

# Apenas Frontend
docker-compose logs -f web

# Apenas Database
docker-compose logs -f postgres

# Apenas Redis
docker-compose logs -f redis

# Últimas 50 linhas
docker-compose logs -f --tail=50
```

### Executar Comandos nos Containers
```bash
# Bash no container da API
docker-compose exec api bash

# Python no container da API
docker-compose exec api python

# Psql no container do PostgreSQL
docker-compose exec postgres psql -U postgres -d jhonatan_db

# Redis CLI
docker-compose exec redis redis-cli

# NPM no container do Frontend
docker-compose exec web npm --version
```

### Testes
```bash
# Rodar todos os testes
docker-compose exec api pytest backend/tests -v

# Rodar com coverage
docker-compose exec api pytest --cov=app --cov-report=html

# Verificar linting
docker-compose exec api flake8 app

# Type checking
docker-compose exec api mypy app
```

### Limpar Tudo
```bash
# Remover containers
docker-compose down

# Remover imagens
docker rmi jhonatan-code-ai-api jhonatan-code-ai-web

# Limpar cache
docker system prune -a

# Limpar volumes
docker volume prune
```

---

## ⚠️ Troubleshooting Comum

### Problema: "Port already in use"
```bash
# Solução 1: Parar os serviços anteriores
docker-compose down

# Solução 2: Usar portas diferentes (editar .env)
API_PORT=8001
WEB_PORT=3001
DB_PORT=5433

# Solução 3: Encontrar processo na porta (Windows)
netstat -ano | findstr ":8000"
taskkill /PID <PID> /F
```

### Problema: "Cannot connect to Docker daemon"
```bash
# Solução: Iniciar Docker Desktop ou daemon
# Windows: Abrir Docker Desktop
# Linux: sudo systemctl start docker
# Mac: /Applications/Docker.app/Contents/MacOS/Docker
```

### Problema: "API retorna 500"
```bash
# Ver o erro nos logs
docker-compose logs api

# Reiniciar o serviço
docker-compose restart api

# Verificar variáveis de ambiente
docker-compose exec api env
```

### Problema: "Frontend branco/não carrega"
```bash
# Verificar logs
docker-compose logs web

# Reconstruir imagem
docker-compose build --no-cache web

# Reiniciar
docker-compose restart web
```

### Problema: "Database connection refused"
```bash
# Verificar se database está healthy
docker-compose ps

# Ver logs do postgres
docker-compose logs postgres

# Reiniciar database
docker-compose restart postgres

# Aguardar 10 segundos para ficar pronto
```

---

## 🔄 Atualizar Código

Se você modificar o código, precisa reconstruir:

```bash
# Atualizar backend (Python)
docker-compose build --no-cache api
docker-compose up -d api

# Atualizar frontend (Node.js)
docker-compose build --no-cache web
docker-compose up -d web

# Ambos
docker-compose build --no-cache
docker-compose up -d
```

---

## 💾 Fazer Backup

```bash
# Backup do banco de dados
docker-compose exec postgres pg_dump -U postgres jhonatan_db > backup.sql

# Backup de tudo
docker-compose exec postgres pg_dump -U postgres jhonatan_db | gzip > backup.sql.gz

# Restaurar
docker-compose exec postgres psql -U postgres jhonatan_db < backup.sql
```

---

## 📊 Monitorar Performance

```bash
# Ver uso de CPU/Memória
docker stats

# Ver espaço em disco dos containers
docker ps --size

# Ver espaço total do Docker
docker system df

# Limpar espaço
docker system prune --all --force
```

---

## 🚀 Próximos Passos

### Desenvolvimento Local
1. Modifique os arquivos Python/TypeScript
2. Os containers têm volumes montados (hot reload quando possível)
3. Para backend, às vezes precisa `docker-compose restart api`

### Deploy em Produção
1. Edite `.env` com valores reais
2. Use o guia em `docs/PRODUCTION_DEPLOYMENT.md`
3. Configure seu domínio e SSL
4. Configure CI/CD no GitHub

### Customização
1. Adicione suas features no backend (`backend/app/main.py`)
2. Customize o frontend (`apps/web/pages/`)
3. Estenda o banco de dados (`scripts/init-db.sql`)
4. Configure CI/CD (`.github/workflows/ci-cd.yml`)

---

## ❓ Perguntas Frequentes

**P: Como mudar as portas?**
A: Edite `.env` com `API_PORT`, `WEB_PORT`, `DB_PORT`, `REDIS_PORT`

**P: Como usar meu próprio domínio?**
A: Configure em `NEXT_PUBLIC_API_URL` no `.env` e setup Nginx reverse proxy

**P: Como adicionar autenticação?**
A: O código está preparado para JWT, implemente em `backend/app/core/security.py`

**P: Como escalar para múltiplos servidores?**
A: Use Docker Swarm ou Kubernetes, guia em `docs/PRODUCTION_DEPLOYMENT.md`

**P: Como fazer backup automático?**
A: Configure cron job com `docker-compose exec postgres pg_dump ...`

**P: Como monitorar em produção?**
A: Configure Prometheus + Grafana, ou use serviços cloud (DataDog, NewRelic)

---

## 📞 Suporte

- 📖 Leia: `DEPLOYMENT_GUIDE.md`
- 🔍 Procure: `docs/PRODUCTION_DEPLOYMENT.md`
- 📋 Verifique: `FINAL_CHECKLIST.md`
- 💻 GitHub Issues: Seu repositório
- 🌐 Website: https://jhonatan.tech

---

## ✅ Verificação Rápida

Execute esto para verificar se tudo está OK:

```bash
# Terminal 1: Ver status
docker-compose ps

# Terminal 2: Ver logs
docker-compose logs -f

# Terminal 3 (novo): Testar endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/status
curl http://localhost:3000

# Se tudo retornar OK, significa que está funcionando!
```

---

**Versão:** 1.0.0  
**Status:** ✅ Pronto para Produção  
**Data:** 2024  

Bom trabalho! 🎉
