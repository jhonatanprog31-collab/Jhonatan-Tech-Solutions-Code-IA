# 📋 ADR - ARCHITECTURE DECISION RECORDS
**Jhonatan Tech Solutions Code IA**

---

## 📌 Formato ADR

Cada decisão segue este formato:

```
# ADR-NNN: [Título da Decisão]

## Status
[Proposed | Accepted | Deprecated | Superseded by ADR-NNN]

## Context
[Situação que provocou a decisão]

## Decision
[Decisão tomada]

## Consequences
[Impactos positivos e negativos]

## Alternatives Considered
[Outras opções consideradas]

## Related Decisions
[ADRs relacionados]
```

---

## ADR-001: Python + FastAPI como Backend

**Status:** Accepted ✅

**Context:**
Necessidade de um backend rápido, escalável e com bom suporte a IA/ML.

**Decision:**
Usar Python 3.11+ + FastAPI como framework principal.

**Rationale:**
- Python domina em ML/AI (NumPy, PyTorch, TensorFlow)
- FastAPI é moderno, rápido e autoDocumenta com Swagger
- Grande comunidade
- Excelente suporte a async/await
- Integração fácil com LLMs (OpenAI, Anthropic, etc)

**Consequences:**
- ✅ Fácil integração com LLM APIs
- ✅ Performance: ~30k req/s em single instance
- ✅ Código limpo e type-hinted
- ⚠️ Python em produção requer worker management (Gunicorn/Uvicorn)
- ⚠️ Cold start em serverless pode ser lento

**Alternatives:**
- Node.js/Express: Menos maduro para ML/AI
- Go/Gin: Melhor performance, mas comunidade ML menor
- Java/Spring: Overkill para MVP

**Related:**
- ADR-002 (Database)
- ADR-003 (Cache)

---

## ADR-002: PostgreSQL como Database Principal

**Status:** Accepted ✅

**Context:**
Necessidade de armazenar dados estruturados com ACID garantias.

**Decision:**
PostgreSQL 15+ como database principal.

**Rationale:**
- ACID transactions garantidas
- JSON support nativo
- Full-text search
- Replicação built-in
- Extensões úteis (uuid-ossp, postgis, etc)
- Open source

**Consequences:**
- ✅ Dados seguros e consistentes
- ✅ Escalável verticalmente
- ✅ Excelente para relational data
- ⚠️ Não ideal para unstructured (logs, eventos)
- ⚠️ Requer administração em produção

**Alternatives:**
- MongoDB: Sem ACID até versão recente
- MySQL: Menos features que PostgreSQL
- CockroachDB: Mais complexo, caro

**Related:**
- ADR-003 (Cache layer)
- ADR-004 (Event store)

---

## ADR-003: Redis como Cache & Session Store

**Status:** Accepted ✅

**Context:**
Necessidade de cache rápido em-memória e session management.

**Decision:**
Redis 7+ para cache distribuído e sessões.

**Rationale:**
- Latência <1ms
- Suporte a estruturas de dados complexas
- Pub/Sub nativo
- Session persistence
- Cluster support para HA

**Consequences:**
- ✅ Cache hits <1ms
- ✅ Sessões distribuídas
- ✅ Pub/Sub para real-time
- ⚠️ Data limitada por RAM
- ⚠️ Requer backup strategy
- ⚠️ Sem persistência padrão

**Alternatives:**
- Memcached: Sem persistência
- DynamoDB: Mais caro
- Hazelcast: Mais complexo

**Invalidation Strategy:**
- TTL-based: Default para cache
- Event-based: Para dados críticos
- Manual: Em operações batch

**Related:**
- ADR-005 (Event bus)
- ADR-012 (Monitoring)

---

## ADR-004: OpenAI GPT-4 como LLM Principal

**Status:** Proposed 🔄

**Context:**
Necessidade de IA powerful para code generation.

**Decision:**
Integrar OpenAI GPT-4 como modelo principal, com fallback para Claude + Ollama.

**Rationale:**
- GPT-4 estado da arte em code generation
- API estável e documentada
- Widely supported
- Fallback para Claude (similar quality)
- Ollama para local/self-hosted

**Consequences:**
- ✅ Melhor qualidade de código gerado
- ✅ Multimodal (future)
- ✅ Updates automáticos
- ⚠️ Custos por token (~$0.03/1k input)
- ⚠️ Latência 2-5s dependendo de load
- ⚠️ Rate limits
- ⚠️ Dependency externa

**Fallback Strategy:**
```
Priority:
1. OpenAI GPT-4 (primary)
2. Claude 3 Opus (backup)
3. Ollama local (offline)

Auto-fallback em:
- Rate limit exceeded
- Timeout > 10s
- API error (5xx)
```

**Cost Management:**
- Caching de prompts similares
- Token optimization
- Metering per user
- Usage alerts

**Related:**
- ADR-006 (Prompt engineering)
- ADR-014 (Billing)

---

## ADR-005: Event-Driven Architecture para Async Operations

**Status:** Proposed 🔄

**Context:**
Code generation, deployments e heavy tasks precisam ser async.

**Decision:**
Celery + RabbitMQ/Redis para event queue.

**Rationale:**
- Async task processing
- Retry logic built-in
- Distributed workers
- Good integration com FastAPI
- Monitoring tools

**Consequences:**
- ✅ Non-blocking operations
- ✅ Scalable horizontalmente
- ✅ Retry automático
- ⚠️ Eventual consistency
- ⚠️ Debugging mais complexo
- ⚠️ Message ordering não garantido

**Event Types:**
- Code generation tasks
- Deployment jobs
- Email sending
- Analytics processing
- Report generation

**Related:**
- ADR-003 (Redis)
- ADR-012 (Monitoring)

---

## ADR-006: Repository Pattern para Data Access

**Status:** Proposed 🔄

**Context:**
Necessidade de abstrair acesso ao banco para facilitar testing e mudanças futuras.

**Decision:**
Implementar Repository Pattern com Generic Repository base class.

**Rationale:**
- Abstração de banco de dados
- Facilita unit testing (mock repositories)
- Mudança de ORM no futuro
- Queries reutilizáveis

**Implementation:**

```python
# app/repositories/base_repository.py
class BaseRepository(Generic[T]):
    def get_by_id(id: UUID) -> T
    def get_all() -> List[T]
    def create(entity: T) -> T
    def update(id: UUID, entity: T) -> T
    def delete(id: UUID) -> bool

# Concrete
class UserRepository(BaseRepository[User]):
    def get_by_email(email: str) -> User
    def get_active_users() -> List[User]
```

**Consequences:**
- ✅ Melhor testabilidade
- ✅ Menos acoplamento
- ⚠️ Mais boilerplate code
- ⚠️ Performance impact (minimal)

**Related:**
- ADR-007 (Dependency Injection)
- ADR-002 (Database)

---

## ADR-007: Dependency Injection com Pydantic

**Status:** Proposed 🔄

**Context:**
Necessidade de injetar dependências de forma limpa e testável.

**Decision:**
Usar sistema de DI nativo do FastAPI + Pydantic.

**Rationale:**
- Built-in no FastAPI
- Type-safe
- Testável
- Zero overhead

**Implementation:**

```python
# Services como dependências
def get_auth_service() -> AuthService:
    return AuthService()

# Em routers
@router.post("/login")
async def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service)
):
    return auth_service.login(credentials)
```

**Consequences:**
- ✅ Código limpo
- ✅ Testável
- ✅ No extra framework
- ⚠️ Performance impact minimal
- ⚠️ Circular dependency risk

**Related:**
- ADR-006 (Repository)
- ADR-001 (FastAPI)

---

## ADR-008: Docker para Containerização

**Status:** Accepted ✅

**Context:**
Necessidade de ambiente consistente dev/prod e deployment simplificado.

**Decision:**
Docker + docker-compose para dev, Kubernetes para prod.

**Rationale:**
- Ambiente imutável
- Deploy reproduzível
- Scaling fácil
- Isolamento de recursos
- Industry standard

**Consequences:**
- ✅ "Works on my machine" eliminado
- ✅ Onboarding rápido
- ✅ Produção confiável
- ⚠️ Learning curve
- ⚠️ Performance overhead (~3-5%)

**Multi-stage Dockerfiles:**
```dockerfile
FROM python:3.11-slim as builder
# Build deps, compile

FROM python:3.11-slim as runtime
# Copy only necessary files
```

**Image Optimization:**
- Alpine linux onde possível
- Multi-stage builds
- Smaller images < 200MB

**Related:**
- ADR-009 (Kubernetes)
- ADR-013 (CI/CD)

---

## ADR-009: Kubernetes para Orquestração em Produção

**Status:** Proposed 🔄

**Context:**
Necessidade de escalabilidade automática, HA, e rolling updates.

**Decision:**
Kubernetes para produção (AWS EKS / GKE / self-hosted).

**Rationale:**
- Auto-scaling horizontal
- Self-healing
- Rolling updates
- Network policies
- Industry standard

**Consequences:**
- ✅ Escalável e resiliente
- ✅ Zero-downtime deployments
- ✅ Observability built-in
- ⚠️ Complexidade aumentada
- ⚠️ Overhead de recursos
- ⚠️ Steep learning curve

**Helm Charts para instalação:**
```yaml
# helm/values.yaml
replicas: 3
image: jhonatan/api:v1.0.0
resources:
  requests:
    cpu: 500m
    memory: 512Mi
```

**Related:**
- ADR-008 (Docker)
- ADR-012 (Monitoring)

---

## ADR-010: JWT para Autenticação Stateless

**Status:** Accepted ✅

**Context:**
Necessidade de autenticação escalável sem estado no servidor.

**Decision:**
JWT (JSON Web Tokens) para stateless authentication.

**Rationale:**
- Stateless (escalável)
- Self-contained claims
- Mobile friendly
- Standard industry

**Token Structure:**
```
Header: {alg: "HS256", typ: "JWT"}
Payload: {
  sub: "user_id",
  email: "user@example.com",
  exp: 1234567890,
  iat: 1234567800
}
Signature: HMAC256(header + payload, secret)
```

**Consequences:**
- ✅ Escalável sem session store
- ✅ Mobile friendly
- ✅ Microservices friendly
- ⚠️ Token revocation complexa
- ⚠️ Token size > sessions
- ⚠️ Clock skew issues

**Token Rotation:**
- Access token: 1 hora
- Refresh token: 7 dias
- MFA token: 15 minutos

**Related:**
- ADR-011 (Authorization)
- ADR-003 (Redis para token blacklist)

---

## ADR-011: RBAC (Role-Based Access Control)

**Status:** Accepted ✅

**Context:**
Diferentes níveis de acesso para diferentes usuários.

**Decision:**
Implementar RBAC com 5 roles: Admin, Manager, Developer, Viewer, Restricted.

**Rationale:**
- Simples de entender e implementar
- Suficiente para MVP
- Escalável para ABAC depois

**Roles:**

```
Admin (0):
  - Acesso a tudo
  - Gerenciar usuários
  - Gerenciar billing
  - Ver analytics

Manager (1):
  - Gerenciar projetos/equipe
  - Ver analytics do projeto
  - Não pode gerenciar usuários globais

Developer (2):
  - Criar/editar projetos
  - Executar código
  - Ver histórico

Viewer (3):
  - Apenas ver projetos
  - Sem edição

Restricted (4):
  - Acesso limitado
```

**Implementation:**

```python
# Decorator para verificar role
@require_role(Roles.ADMIN, Roles.MANAGER)
async def create_project(project: ProjectCreate):
    ...
```

**Consequences:**
- ✅ Simples
- ✅ Eficiente
- ⚠️ Menos granular que ABAC
- ⚠️ Difícil para permissões complexas

**Future Migration:**
- ABAC (Attribute-Based Access Control)
- Casbin para policy engine

**Related:**
- ADR-010 (JWT)

---

## ADR-012: Observability Stack (Prometheus + Grafana + ELK)

**Status:** Proposed 🔄

**Context:**
Necessidade de visibilidade operacional em produção.

**Decision:**
Prometheus (metrics) + Grafana (viz) + ELK (logs) + Jaeger (traces).

**Stack:**

```
Application
    ↓
Prometheus (metrics) → Grafana (dashboards)
    ↓
ELK Stack (logs)
    ↓
Jaeger (traces)
```

**Metrics Principais:**
- API response time (p50, p95, p99)
- Error rate
- Cache hit rate
- Database query time
- Container resource usage
- LLM API costs

**Alerts:**
- Response time > 1000ms
- Error rate > 1%
- Database connection pool exhausted
- Low disk space

**Consequences:**
- ✅ Full visibility
- ✅ Proactive troubleshooting
- ✅ Performance optimization
- ⚠️ Infrastructure complexity
- ⚠️ Storage costs para logs/metrics
- ⚠️ Learning curve

**Related:**
- ADR-009 (Kubernetes)
- ADR-005 (Event-driven)

---

## ADR-013: GitHub Actions para CI/CD

**Status:** Proposed 🔄

**Context:**
Automação de testes, builds e deployments.

**Decision:**
GitHub Actions como CI/CD principal (Jenkins fallback).

**Rationale:**
- Integrated com GitHub (workflow nativo)
- Gratuito para público
- 3000 min/mês para privado
- Community workflows

**Workflow Stages:**
```yaml
1. Trigger: Push/PR
2. Lint: black, flake8, mypy
3. Test: pytest
4. Security: bandit, CodeQL
5. Build: docker build
6. Push: Docker Hub/ECR
7. Deploy: staging/production
8. Smoke test: Validar deployment
```

**Consequences:**
- ✅ Automação completa
- ✅ Integrated com GitHub
- ✅ Baixo overhead
- ⚠️ Vendor lock-in
- ⚠️ Secret management importante

**Related:**
- ADR-008 (Docker)
- ADR-009 (Kubernetes)

---

## ADR-014: Freemium Model com Tiered Subscriptions

**Status:** Proposed 🔄

**Context:**
Necessidade de monetização com acessibilidade.

**Decision:**
Freemium + Pro ($29/mês) + Enterprise (custom).

**Tiers:**

```
Free:
  - 100 code generations/mês
  - 3 projetos
  - Comunidade support
  - Ads

Pro ($29/mês):
  - 10,000 generations/mês
  - Unlimited projects
  - Email support
  - No ads
  - Advanced analytics

Enterprise (custom):
  - Unlimited
  - SLA 99.99%
  - Dedicated support
  - Custom LLM models
  - On-premise option
```

**Payment Methods:**
- Stripe (cards)
- PIX (Brasil)
- Boleto
- Wire transfer

**Metering:**
- Per code generation
- Per deployment
- Per user (seats)

**Consequences:**
- ✅ Revenue stream
- ✅ Low friction entry
- ✅ Upsell path
- ⚠️ Free tier abuse risk
- ⚠️ Churn management
- ⚠️ Refund policy complexity

**Related:**
- ADR-004 (LLM costs)
- ADR-012 (Monitoring costs)

---

## ADR-015: Multi-Tenant Architecture

**Status:** Proposed 🔄

**Context:**
Suportar múltiplas organizações/empresas na mesma plataforma.

**Decision:**
Row-level multi-tenancy com tenant_id em cada tabela.

**Rationale:**
- Isolamento de dados logicamente
- Mais econômico que banco por tenant
- Escalável
- Performance previsível

**Implementation:**

```python
# Middleware injeta tenant_id do JWT
# Repository filter automaticamente

class TenantMiddleware:
    def __call__(self, request, call_next):
        tenant_id = request.user.organization_id
        # Passa para repositórios
```

**Consequences:**
- ✅ Isolamento lógico
- ✅ Escalável
- ✅ Custo reduzido
- ⚠️ Data leakage risk
- ⚠️ Deve filtrar TODAS queries
- ⚠️ Compliance (LGPD) mais simples

**Related:**
- ADR-011 (RBAC)
- ADR-014 (Billing)

---

## ADR-016: API Versioning (/api/v1, /api/v2)

**Status:** Proposed 🔄

**Context:**
Suportar múltiplas versões de API sem quebrar clientes.

**Decision:**
URL-based versioning (/api/v1, /api/v2).

**Rationale:**
- Explícito no URL
- Fácil de debugar
- Backward compatible
- Clear deprecation path

**Implementation:**

```python
# app/routers/v1/
├── auth_routes.py
├── code_routes.py
└── projects_routes.py

# app/routers/v2/
└── (versão atualizada)
```

**Deprecation Policy:**
- N+2 versions suportadas
- 6 meses de aviso antes de remover
- /v1 → /v2 migratory endpoints

**Consequences:**
- ✅ Backward compatibility
- ✅ Clear deprecation
- ⚠️ Duplicação de código
- ⚠️ Maintenance overhead

**Alternatives:**
- Header-based (X-API-Version)
- Content negotiation (accept: application/vnd.api+json;version=1)
- Timestamp-based (não recomendado)

**Related:**
- ADR-013 (CI/CD)

---

## ADR-017: Error Handling & Standardized Responses

**Status:** Proposed 🔄

**Context:**
Clientes precisam entender e reagir a erros consistentemente.

**Decision:**
Respostas JSON estruturadas com error codes padronizados.

**Format:**

```json
{
  "success": false,
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Email or password incorrect",
    "details": {
      "field": "email",
      "type": "validation_error"
    }
  },
  "request_id": "uuid-123",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

**Error Codes:**
- AUTH_001: Invalid credentials
- AUTH_002: Token expired
- VALIDATION_001: Field validation failed
- RATE_LIMIT_001: Too many requests
- PAYMENT_001: Insufficient credits

**Consequences:**
- ✅ Consistent error handling
- ✅ Easier debugging
- ✅ Better UX
- ⚠️ Breaking if changed

**Related:**
- ADR-001 (FastAPI)

---

## 📊 SUMMARY

| ADR | Title | Status | Impact |
|-----|-------|--------|--------|
| 001 | Python + FastAPI | ✅ Accepted | High |
| 002 | PostgreSQL | ✅ Accepted | High |
| 003 | Redis | ✅ Accepted | High |
| 004 | OpenAI GPT-4 | 🔄 Proposed | Critical |
| 005 | Event-Driven | 🔄 Proposed | High |
| 006 | Repository Pattern | 🔄 Proposed | Medium |
| 007 | Dependency Injection | 🔄 Proposed | Medium |
| 008 | Docker | ✅ Accepted | High |
| 009 | Kubernetes | 🔄 Proposed | High |
| 010 | JWT Auth | ✅ Accepted | Critical |
| 011 | RBAC | ✅ Accepted | High |
| 012 | Observability | 🔄 Proposed | Medium |
| 013 | GitHub Actions | 🔄 Proposed | Medium |
| 014 | Freemium Model | 🔄 Proposed | Medium |
| 015 | Multi-Tenant | 🔄 Proposed | High |
| 016 | API Versioning | 🔄 Proposed | Medium |
| 017 | Error Handling | 🔄 Proposed | Medium |

---

**DOCUMENTO VERSÃO: 1.0**  
**ÚLTIMA ATUALIZAÇÃO: 2024**  
**STATUS: ✅ ACEITO**

Próximo: Implementar ADR-004 (OpenAI) na FASE 2.

