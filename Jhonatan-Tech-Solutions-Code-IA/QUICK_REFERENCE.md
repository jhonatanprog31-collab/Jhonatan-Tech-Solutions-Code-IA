# ⚡ QUICK REFERENCE - JHONATAN CODE IA

## 🗺️ WHERE YOU ARE

```
✅ FASE 1: Auth complete
🔄 FASE 2: LLM motor ready for tests  ← YOU HERE
📋 FASES 3-12: Planned + scaffolds ready
```

---

## 🚀 QUICK START (5 MIN)

```bash
# 1. Install LLM SDKs
pip install openai anthropic google-generativeai requests

# 2. Update requirements
pip install -r backend/requirements.txt

# 3. Verify imports
python -c "from app.agents.python_agent import PythonAgent; print('✓ OK')"

# 4. Start dev server
cd backend && uvicorn app.main:app --reload

# 5. Access Swagger
open http://localhost:8000/docs

# 6. Test code generation
curl -X GET http://localhost:8000/api/v1/code/languages
curl -X GET http://localhost:8000/api/v1/code/agents
```

---

## 📂 KEY FILES (FASE 2)

| File | Purpose | Lines |
|------|---------|-------|
| `backend/app/agents/base_agent.py` | Agent OOP base | 340 |
| `backend/app/agents/python_agent.py` | Python specialist | 790 |
| `backend/app/agents/language_agents.py` | 6 languages | 580 |
| `backend/app/services/llm_provider.py` | LLM integration | 530 |
| `backend/app/services/prompt_engineer.py` | Templates + opt | 620 |
| `backend/app/routers/code_generation_routes.py` | 12 API endpoints | 450 |
| `backend/app/main.py` | FastAPI app | updated |

---

## 🔌 API ENDPOINTS (12)

### Code Generation
```
POST   /api/v1/code/generate           Generate code from prompt
GET    /api/v1/code/generate/{id}      Get generation result
GET    /api/v1/code/generations        List user generations
```

### Analysis
```
POST   /api/v1/code/analyze            Analyze code quality
POST   /api/v1/code/refactor           Refactor code
```

### Project Generation
```
POST   /api/v1/code/project/generate   Generate full project
```

### Metadata
```
GET    /api/v1/code/languages          List supported languages
GET    /api/v1/code/agents             List agents
GET    /api/v1/code/templates          List prompt templates
POST   /api/v1/code/templates          Create custom template
```

---

## 🤖 8 LANGUAGE AGENTS

```
✅ PythonAgent           - FastAPI, Django, Flask
✅ JavaScriptAgent       - Express, NestJS, React
✅ TypeScriptAgent       - NestJS, Angular, React
✅ GoAgent              - Gin, Echo
✅ JavaAgent            - Spring, Quarkus
✅ CSharpAgent          - ASP.NET Core
✅ RustAgent            - Tokio, Actix
✅ PHPAgent             - Laravel, Symfony
```

---

## 🧠 4 LLM PROVIDERS (With Fallback)

```
Primary:    OpenAI GPT-4
Fallback 1: Claude 3 Opus
Fallback 2: Google Gemini
Fallback 3: Ollama (local)

Auto-fallback on:
- Rate limit exceeded
- Timeout > 10s
- API error (5xx)
```

---

## 📝 10+ PROMPT TEMPLATES

```
✅ FastAPI API
✅ Django Backend
✅ React Web
✅ Next.js Full-Stack
✅ REST API
✅ GraphQL API
✅ CLI Tool
✅ Library
✅ Microservice
✅ Mobile App
```

---

## 🧪 TESTING (CRITICAL NEXT)

```bash
# Create test file
touch backend/tests/test_phase2.py

# Write basic tests
pytest backend/tests/test_phase2.py::test_python_agent -v

# Full suite
pytest backend/tests/ -v --cov=app

# Target: >80% coverage
```

---

## 📊 PHASE 2 CHECKLIST

- [x] Base Agent Architecture
- [x] 8 Language Agents  
- [x] LLM Providers (4)
- [x] Prompt Templates
- [x] Code Generation Routes
- [x] Main integration
- [ ] Unit tests ← DO THIS
- [ ] Integration tests ← DO THIS
- [ ] API validation ← DO THIS
- [ ] Production deploy ← AFTER TESTS

---

## 🎯 NEXT STEPS

### Day 1 (4-6 hours)
- [ ] Write tests for agents
- [ ] Validate LLM providers
- [ ] Test all 12 endpoints
- [ ] Code review

### Week 1 (20 hours)
- [ ] Achieve 80% test coverage
- [ ] Deploy to staging
- [ ] End-to-end validation
- [ ] Fix bugs

### Week 2-3 (80 hours)
- [ ] Start FASE 3 (IDE Web)
- [ ] Continue FASE 2 refinement
- [ ] Begin FASE 4 (Generator)

---

## 📚 DOCS TO READ

| Doc | Mins | Next Action |
|-----|------|------------|
| FASE2_STATUS_FINAL.md | 10 | Review checklist |
| MASTER_COMPLETION_GUIDE.md | 15 | Plan FASES 3-4 |
| ADR_DECISIONS.md | 20 | Understand architecture |
| UNIFIED_PROJECT_MAP.md | 15 | Navigate codebase |

---

## 🐛 COMMON ISSUES

### "ImportError: No module named 'openai'"
```bash
pip install openai anthropic google-generativeai
```

### "LLM provider not available"
Check .env has API keys, or Ollama running locally

### "Tests failing"
Make sure requirements.txt is installed and pytest.ini is present

---

## 🏃 FAST FACTS

- **Lines of Code**: ~4,200 (FASE 2)
- **Files Created**: 8 main + 50 scaffolds
- **API Endpoints**: 12 (FASE 2)
- **Agents**: 8 (complete)
- **LLM Providers**: 4 (with fallback)
- **Documentation**: 9 guides
- **Test Coverage**: 0% (FIX THIS FIRST)
- **Production Ready**: 80% (need tests)

---

## 🚀 TIMELINE

```
✅ FASE 1: Done (auth)
🔄 FASE 2: 80% done (motor IA) ← HERE
📋 FASE 3: Planning (IDE web) - 2 weeks
📋 FASE 4: Planning (generator) - 2 weeks
📋 FASES 5-12: Planned - 4-6 weeks

Total to v1.0: 8-10 weeks
```

---

## 💡 TIPS

1. **Always authenticate** (`/api/v1/auth/login`)
2. **Use fallback providers** (automatic if OpenAI fails)
3. **Monitor token usage** (affects costs)
4. **Cache results** (Redis ready)
5. **Validate inputs** (Pydantic schemas)
6. **Test everything** (before production)
7. **Document changes** (CHANGELOG.md)
8. **Use TypeScript/Python** (type safety)

---

## 📞 HELP

| Topic | File |
|-------|------|
| Architecture | ADR_DECISIONS.md |
| Project structure | UNIFIED_PROJECT_MAP.md |
| FASE 2 status | FASE2_STATUS_FINAL.md |
| All FASES | MASTER_COMPLETION_GUIDE.md |
| Roadmap | ROADMAP_ESTRATEGICO.md |
| This guide | QUICK_REFERENCE.md |

---

## ✨ YOU'RE HERE

**PHASE 2: Motor IA** is 80% complete.

**Your job now:**
1. Write tests (>80%)
2. Validate endpoints
3. Fix bugs
4. Move to FASE 3

**Estimated:** 1-2 weeks  
**Then:** FASE 3 IDE starts  
**Final:** v1.0 in 8 weeks

---

**Go build something amazing.** 🚀

Questions? Check the docs first. They're comprehensive.

