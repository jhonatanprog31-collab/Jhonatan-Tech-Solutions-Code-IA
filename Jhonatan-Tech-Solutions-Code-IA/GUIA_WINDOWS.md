# 🪟 GUIA WINDOWS - JHONATAN TECH SOLUTIONS CODE AI

## ⚡ Início Rápido no Windows (3 passos)

### Passo 1: Abra o PowerShell ou CMD
- Clique com direito na pasta do projeto
- Selecione "Open PowerShell window here" (ou CMD)

### Passo 2: Execute o Setup
```batch
SETUP.bat
```

Isso vai:
- ✅ Verificar Docker
- ✅ Criar arquivo .env
- ✅ Construir imagens
- ✅ Iniciar serviços
- ✅ Aguardar 20 segundos

### Passo 3: Acesse em seu navegador
```
Frontend:  http://localhost:3000
API Docs:  http://localhost:8000/docs
Health:    http://localhost:3000/health
```

---

## 🗂️ Scripts Windows Disponíveis

### Pasta: Raiz do Projeto

**SETUP.bat** - Instalação completa (EXECUTE PRIMEIRO)
```batch
SETUP.bat
```

**START.bat** - Iniciar serviços
```batch
START.bat
```

**STOP.bat** - Parar serviços
```batch
STOP.bat
```

**STATUS.bat** - Ver status e testar endpoints
```batch
STATUS.bat
```

**LOGS.bat** - Ver logs em tempo real
```batch
LOGS.bat
```

**TEST.bat** - Executar testes
```batch
TEST.bat
```

**CLEAN.bat** - Limpar tudo
```batch
CLEAN.bat
```

---

## 📋 Instruções Detalhadas

### Primeira vez? Execute isso:

```batch
REM 1. Abra PowerShell ou CMD na pasta do projeto

REM 2. Execute:
SETUP.bat

REM 3. Aguarde a conclusão (3-5 minutos)

REM 4. Abra no navegador:
start http://localhost:3000
```

### Iniciar depois?

```batch
REM Simplesmente execute:
START.bat

REM E acesse:
http://localhost:3000
```

### Ver o que está rodando?

```batch
STATUS.bat
```

### Parar os serviços?

```batch
STOP.bat
```

### Ver logs em tempo real?

```batch
LOGS.bat
```

### Deletar tudo e recomeçar?

```batch
CLEAN.bat
```

---

## 🐛 Troubleshooting no Windows

### Problema: "Docker não encontrado"
```batch
REM Solução: Instale Docker Desktop
REM Link: https://www.docker.com/products/docker-desktop

REM Depois de instalar, reinicie o computador e tente novamente
SETUP.bat
```

### Problema: "Porta já está em uso"
```batch
REM Solução 1: Parar os serviços
STOP.bat

REM Solução 2: Aguarde 10 segundos e inicie novamente
START.bat
```

### Problema: "Build falhou"
```batch
REM Solução: Limpar e reconstruir
CLEAN.bat
timeout /t 10
SETUP.bat
```

### Problema: "Services não ficam healthy"
```batch
REM Solução: Ver os logs
LOGS.bat

REM Procure por erros e corrija o .env se necessário
```

### Problema: "Não consigo acessar http://localhost:3000"
```batch
REM Solução 1: Verificar se está rodando
STATUS.bat

REM Solução 2: Se não estiver, iniciar
START.bat

REM Solução 3: Aguardar 30 segundos mais
timeout /t 30
```

---

## 🔧 Comandos Diretos (sem script)

### Se preferir executar manualmente:

```bash
REM Iniciar
docker-compose up -d

REM Parar
docker-compose stop

REM Ver status
docker-compose ps

REM Ver logs
docker-compose logs -f

REM Reiniciar um serviço específico
docker-compose restart api

REM Rodar testes
docker-compose exec -T api pytest backend/tests -v
```

---

## 📍 Localizar o Arquivo do Projeto

1. Abra o Explorador de Arquivos
2. Vá para:
   ```
   C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES - Copia\Jhonatan-Tech-Solutions-Code-IA
   ```

3. Clique com direito na pasta
4. "Abrir PowerShell aqui" ou "Abrir CMD aqui"

---

## 🖱️ Guia Visual

### Primeira Execução:

```
1. Abra a pasta do projeto
   └─ Clique direito
      └─ "Open PowerShell here"

2. Digite:
   └─ SETUP.bat
   └─ Pressione Enter

3. Aguarde 3-5 minutos
   └─ Veja as mensagens
   └─ Aguarde "Setup completed successfully!"

4. Abra seu navegador
   └─ http://localhost:3000
```

### Execuções Posteriores:

```
1. Abra PowerShell na pasta

2. Digite:
   └─ START.bat
   └─ Pressione Enter

3. Aguarde 20 segundos

4. Abra navegador
   └─ http://localhost:3000
```

---

## ✅ Verificação Rápida

Após executar `SETUP.bat` ou `START.bat`, você deve ver:

```
NAME              IMAGE                  STATUS
jhonatan-api      jhonatan-code-ai-api   Up (healthy)
jhonatan-web      jhonatan-code-ai-web   Up (healthy)
jhonatan-postgres postgres:15-alpine     Up (healthy)
jhonatan-redis    redis:7-alpine         Up (healthy)
```

Se tudo estiver "Up (healthy)", está funcionando! ✅

---

## 🌐 Acessar as Aplicações

Após iniciar com `START.bat` ou `SETUP.bat`:

| Aplicação | URL | O que é |
|-----------|-----|---------|
| **Frontend** | http://localhost:3000 | Interface web |
| **Frontend Health** | http://localhost:3000/health | Status do frontend |
| **API** | http://localhost:8000 | Backend API |
| **API Docs** | http://localhost:8000/docs | Documentação interativa |
| **API Health** | http://localhost:8000/health | Status da API |

---

## 📊 Monitorar Performance

### Ver quanto a aplicação está usando:

```batch
REM Em PowerShell (não funciona em CMD):
docker stats
```

### Ver tamanho dos containers:

```batch
docker ps --size
```

---

## 🔄 Atualizar Código

Se você modificou algum arquivo Python ou JavaScript:

```batch
REM Opção 1: Reconstruir tudo
CLEAN.bat
SETUP.bat

REM Opção 2: Apenas recarregar o serviço
docker-compose restart api
REM ou
docker-compose restart web
```

---

## 💾 Fazer Backup

### Backup do banco de dados:

```batch
REM Copiar para um arquivo
docker-compose exec postgres pg_dump -U postgres jhonatan_db > backup.sql

REM Copiar e comprimir (se tiver 7-Zip ou similar)
docker-compose exec postgres pg_dump -U postgres jhonatan_db | gzip > backup.sql.gz
```

---

## 🚀 Próximas Etapas

1. **Customize a aplicação**
   - Edite arquivos Python em `backend/app/main.py`
   - Edite páginas em `apps/web/pages/`

2. **Crie seu repositório Git**
   ```batch
   git init
   git add .
   git commit -m "Initial commit"
   ```

3. **Suba para GitHub**
   - Crie repositório em https://github.com
   - Execute:
   ```batch
   git remote add origin https://github.com/seu-usuario/seu-repo.git
   git branch -M main
   git push -u origin main
   ```

4. **Configure CI/CD no GitHub**
   - Vá para Settings > Secrets
   - Adicione DOCKER_USERNAME e DOCKER_PASSWORD

5. **Deploy em produção**
   - Leia: `docs/PRODUCTION_DEPLOYMENT.md`
   - Configure servidor Linux
   - Execute deploy scripts

---

## ❓ FAQ Windows

**P: Como mudo a porta?**
A: Edite `.env` e altere `API_PORT=8000` para outra porta, depois `RESTART.bat`

**P: Posso usar PowerShell ou CMD?**
A: Sim, ambos funcionam

**P: Como faço o Docker Desktop abrir automaticamente?**
A: Você pode deixá-lo iniciando ao ligar o computador nas configurações

**P: Preciso deixar o PowerShell aberto?**
A: Não, pode fechar após executar `START.bat`

**P: Como verificar se está tudo OK?**
A: Execute `STATUS.bat` para ver status e testar endpoints

---

## 📱 Suporte

Se tiver problemas:

1. Execute `LOGS.bat` para ver os logs
2. Leia `DEPLOYMENT_GUIDE.md` seção "Troubleshooting"
3. Execute `CLEAN.bat` e `SETUP.bat` novamente

---

## ✨ Resumo de Comandos

| Comando | O que faz |
|---------|----------|
| `SETUP.bat` | Instalação completa (PRIMEIRA VEZ) |
| `START.bat` | Iniciar serviços |
| `STOP.bat` | Parar serviços |
| `STATUS.bat` | Ver status e testar |
| `LOGS.bat` | Ver logs em tempo real |
| `TEST.bat` | Executar testes |
| `CLEAN.bat` | Deletar tudo |

---

**Versão:** 1.0.0
**Platform:** Windows 10/11
**Status:** ✅ Pronto

Comece com `SETUP.bat`! 🚀
