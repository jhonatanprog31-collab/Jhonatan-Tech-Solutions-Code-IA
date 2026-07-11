# 🚀 INSTRUÇÕES COMPLETAS - JHONATAN TECH SOLUTIONS CODE IA
# Windows 11 - Instalação e Uso

## 📋 PRÉ-REQUISITOS

Antes de começar, você precisa de:

### 1. Python 3.10+ 
```
Download: https://www.python.org/downloads/
Instale marcando "Add Python to PATH"
```

### 2. PostgreSQL 14+
```
Download: https://www.postgresql.org/download/windows/
Instale com usuário: postgres, senha: sua_senha
Porta: 5432
```

### 3. Git (Opcional mas recomendado)
```
Download: https://git-scm.com/download/win
```

### 4. Docker Desktop (Opcional)
```
Download: https://www.docker.com/products/docker-desktop/
Requer Windows 11 Pro/Enterprise com Hyper-V
```

---

## ⚙️ INSTALAÇÃO PASSO A PASSO

### PASSO 1 - Preparar Ambiente

Abra PowerShell como Administrador:

```powershell
# Permitir scripts
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Navegar para a pasta do projeto
cd "C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES - Copia\Jhonatan-Tech-Solutions-Code-IA"

# Verificar Python
python --version

# Verificar pip
pip --version
```

### PASSO 2 - Executar Setup Automático

Na pasta do projeto, execute:

```batch
SETUP_WINDOWS11.bat
```

Este script vai:
- ✅ Criar ambiente virtual (venv)
- ✅ Ativar venv
- ✅ Instalar todas as dependências
- ✅ Gerar requirements.txt

### PASSO 3 - Configurar Banco de Dados

Abra PostgreSQL pgAdmin:
```
http://localhost:5050
```

Ou use psql no PowerShell:

```powershell
# Conectar ao PostgreSQL
psql -U postgres

# Criar banco de dados
CREATE DATABASE jhonatan_db;

# Criar usuário
CREATE USER jhonatan WITH PASSWORD 'sua_senha_forte';

# Dar permissões
GRANT ALL PRIVILEGES ON DATABASE jhonatan_db TO jhonatan;

# Sair
\q
```

### PASSO 4 - Configurar Variáveis de Ambiente

Copie `.env.example` para `.env`:

```powershell
# No PowerShell
Copy-Item .env.example .env
```

Edite `.env` com seus dados:

```env
# Banco de Dados
DB_HOST=localhost
DB_PORT=5432
DB_NAME=jhonatan_db
DB_USER=jhonatan
DB_PASSWORD=sua_senha_forte

# LLM APIs
OPENAI_API_KEY=sk-... (Obtenha em https://openai.com)
ANTHROPIC_API_KEY=sk-ant-... (Obtenha em https://www.anthropic.com)
GOOGLE_API_KEY=... (Obtenha em https://makersuite.google.com)
DEEPSEEK_API_KEY=... (Obtenha em https://www.deepseek.com)
MISTRAL_API_KEY=... (Obtenha em https://console.mistral.ai)

# AWS (opcional)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_S3_BUCKET=seu-bucket-s3

# Stripe (opcional)
STRIPE_API_KEY=sk_...

# Armazenamento
STORAGE_TYPE=local # ou 's3'

# JWT
SECRET_KEY=sua_chave_super_secreta_aqui_minimo_32_caracteres

# Admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=AdminPassword123@
```

### PASSO 5 - Iniciar o Sistema

Na pasta do projeto, rode:

```powershell
# Ativar venv
venv\Scripts\Activate.ps1

# Ou se der erro, tente:
& '.\venv\Scripts\Activate.ps1'

# Inicializar banco de dados
cd backend
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
cd ..

# Iniciar FastAPI
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🌐 ACESSAR A APLICAÇÃO

Após iniciar, abra no navegador:

- **Frontend**: http://localhost:3000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 📝 PRIMEIROS TESTES

### 1. Registrar Usuário

```bash
curl -X POST http://localhost:8000/api/v1/auth/register ^
  -H "Content-Type: application/json" ^
  -d "{
    \"email\": \"seu_email@example.com\",
    \"username\": \"seu_usuario\",
    \"password\": \"SenhaForte@123\",
    \"full_name\": \"Seu Nome\"
  }"
```

### 2. Fazer Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{
    \"email\": \"seu_email@example.com\",
    \"password\": \"SenhaForte@123\"
  }"
```

### 3. Gerar Código com IA

```bash
curl -X POST http://localhost:8000/api/v1/code/generate ^
  -H "Authorization: Bearer SEU_TOKEN_JWT" ^
  -H "Content-Type: application/json" ^
  -d "{
    \"prompt\": \"Create a function to calculate fibonacci numbers\",
    \"language\": \"python\",
    \"provider\": \"openai\"
  }"
```

---

## 🛠️ SCRIPTS ÚTEIS DO WINDOWS

### Backup Automático

```batch
scripts\backup_database.bat
```

### Agendar Backup Diário

```batch
REM Executar como Admin
scripts\schedule_automatic_backup.bat
```

### Testar Sistema

```batch
REM Na pasta do projeto
venv\Scripts\activate
pytest backend/tests/ -v --cov
```

### Limpar Sistema

```batch
CLEAN.bat
```

### Ver Status

```batch
STATUS.bat
```

---

## 🚀 COMANDOS RÁPIDOS WINDOWS

```powershell
# Ativar venv
venv\Scripts\Activate.ps1

# Instalar nova dependência
pip install nome-pacote

# Atualizar dependências
pip install -r requirements.txt --upgrade

# Executar testes
pytest backend/tests/ -v

# Rodar uma migração
alembic upgrade head

# Criar migration
alembic revision --autogenerate -m "Descrição"

# Ver logs
Get-Content "backend\logs\app.log" -Tail 50

# Rodar em produção
gunicorn -w 4 -b 0.0.0.0:8000 backend.app.main:app

# Docker (se tiver)
docker-compose up -d
```

---

## 🐛 TROUBLESHOOTING

### Erro: "Python não encontrado"
```
Solução: Instale Python novamente, marcando "Add Python to PATH"
```

### Erro: "pg_dump não encontrado"
```
Solução: Adicione PostgreSQL ao PATH
1. Win+X → Sistema
2. Variáveis de Ambiente → Variáveis de Ambiente
3. PATH → Nova → C:\Program Files\PostgreSQL\XX\bin
```

### Erro: "Porta 8000 já em uso"
```powershell
# Achar processo na porta 8000
netstat -ano | findstr :8000

# Matar processo (PID é o número)
taskkill /PID <numero> /F

# Ou usar outra porta
python -m uvicorn backend.app.main:app --port 8001
```

### Erro: "psycopg2 failed to build"
```powershell
# Instalar Visual C++ Build Tools
# Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Ou instalar binary pré-compilado
pip install psycopg2-binary
```

### Erro: "No module named 'backend'"
```powershell
# Adicionar à PYTHONPATH
$env:PYTHONPATH = "$env:PYTHONPATH;C:\caminho\do\projeto"

# Ou criar __init__.py na raiz
New-Item -ItemType File __init__.py
```

---

## 📚 DOCUMENTAÇÃO ADICIONAL

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Arquivo README.md neste diretório
- Guia de Desenvolvimento: DEVELOPER_GUIDE.md

---

## 🔑 PRÓXIMOS PASSOS

1. ✅ Upload de avatar: 
   ```
   POST /api/v1/avatar/upload
   ```

2. ✅ Criar backup:
   ```
   POST /api/v1/backup/create
   ```

3. ✅ Listar backups:
   ```
   GET /api/v1/backup/list
   ```

4. ✅ Testar LLMs:
   ```
   POST /api/v1/code/generate
   ```

---

## 📞 SUPORTE

Para dúvidas:
1. Verifique a documentação em `/docs`
2. Veja os logs em `backend/logs/`
3. Acesse http://localhost:8000/docs para testar endpoints

---

**Versão:** 2.0.0  
**Desenvolvido para:** JHONATAN TECH SOLUTIONS CODE IA  
**Última atualização:** 2024
