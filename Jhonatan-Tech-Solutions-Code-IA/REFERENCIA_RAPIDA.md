# 📋 REFERÊNCIA RÁPIDA - TUDO EM UM LUGAR

## 🚀 INICIAR AGORA (Copie e Cole)

### Windows PowerShell/CMD
```batch
cd "C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES - Copia\Jhonatan-Tech-Solutions-Code-IA"
.\START.bat
```

Depois abra seu navegador:
```
http://localhost:3000
```

---

## 📁 ARQUIVOS PRINCIPAIS

| Arquivo | Propósito |
|---------|-----------|
| `COMECE_AQUI.md` | Comece aqui ⭐ |
| `GUIA_WINDOWS.md` | Guia Windows |
| `DEPLOYMENT_GUIDE.md` | Deployment |
| `README_PT.md` | README |

---

## ⚙️ SCRIPTS WINDOWS

```batch
.\SETUP.bat    # Setup completo (primeira vez)
.\START.bat    # Iniciar ⭐
.\STOP.bat     # Parar
.\STATUS.bat   # Ver status
.\LOGS.bat     # Ver logs
.\TEST.bat     # Testes
.\CLEAN.bat    # Limpar
```

---

## 🌐 ACESSAR

| URL | O que é |
|-----|---------|
| http://localhost:3000 | Frontend |
| http://localhost:3000/health | Status frontend |
| http://localhost:8000 | API |
| http://localhost:8000/docs | API Docs |
| http://localhost:8000/health | Status API |

---

## 🧪 TESTAR A API

### Com Swagger (Recomendado)
Abra: http://localhost:8000/docs

### Com PowerShell
```powershell
# Health
Invoke-WebRequest http://localhost:8000/health -UseBasicParsing

# Status
Invoke-WebRequest http://localhost:8000/api/status -UseBasicParsing

# Linguagens
Invoke-WebRequest http://localhost:8000/api/code/languages -UseBasicParsing
```

---

## 📊 VER STATUS

```batch
# Ver containers
docker-compose ps

# Ver logs
docker-compose logs -f

# Ver especifico
docker-compose logs -f api
```

---

## 🛠️ COMANDOS ÚTEIS

```batch
# Restart API
docker-compose restart api

# Restart Frontend
docker-compose restart web

# Shell na API
docker-compose exec api bash

# Psql no Database
docker-compose exec postgres psql -U postgres -d jhonatan_db
```

---

## 🐛 TROUBLESHOOTING

| Problema | Solução |
|----------|---------|
| Porta em uso | `.\STOP.bat` + aguardar 10s + `.\START.bat` |
| Docker não abre | Instale Docker Desktop |
| Serviços não healthy | `.\LOGS.bat` para ver erros |
| Frontend branco | `docker-compose restart web` |

---

## 📞 DOCUMENTAÇÃO

```
COMECE_AQUI.md ← Leia primeiro
    ↓
GUIA_WINDOWS.md ← Se usar Windows
    ↓
DEPLOYMENT_GUIDE.md ← Para entender tudo
    ↓
QUICK_START.md ← Referência rápida
    ↓
docs/PRODUCTION_DEPLOYMENT.md ← Para produção
```

---

## ✅ CHECKLIST

- [ ] Instale Docker Desktop
- [ ] Abra PowerShell na pasta
- [ ] Execute `.\START.bat`
- [ ] Aguarde 20 segundos
- [ ] Abra http://localhost:3000
- [ ] Teste http://localhost:8000/docs
- [ ] Pronto! 🎉

---

## 🎯 PRÓXIMOS PASSOS

1. Customize seu código
2. Crie repositório Git
3. Push para GitHub
4. Configure CI/CD
5. Deploy em produção

---

**Status:** ✅ Pronto para usar  
**Versão:** 1.0.0  
**Comece:** `.\START.bat`
