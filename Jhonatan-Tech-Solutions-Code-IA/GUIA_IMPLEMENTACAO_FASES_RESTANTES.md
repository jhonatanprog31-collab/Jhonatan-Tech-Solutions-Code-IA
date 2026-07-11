# 📚 GUIA DE IMPLEMENTAÇÃO - COMPLETAR AS 12 FASES

## 🎯 Objetivo
Transformar o sistema de 75% funcional para 100% funcional com todas as 12 fases completamente implementadas.

---

## FASE 1 - NÚCLEO DE PLATAFORMA (15% FALTANDO)

### Avatar Upload com S3
```python
# backend/app/services/file_service.py
import boto3
from botocore.exceptions import ClientError

class S3Service:
    def __init__(self):
        self.s3 = boto3.client('s3')
        self.bucket = os.getenv('AWS_S3_BUCKET')
    
    async def upload_avatar(self, file, user_id: str):
        """Upload avatar to S3"""
        try:
            key = f"avatars/{user_id}/{file.filename}"
            self.s3.upload_fileobj(file, self.bucket, key)
            return f"https://{self.bucket}.s3.amazonaws.com/{key}"
        except ClientError as e:
            logger.error(f"S3 upload error: {str(e)}")
            raise
```

### Backup Automático
```bash
# scripts/backup.sh
#!/bin/bash

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="backup_$TIMESTAMP.sql"

# PostgreSQL backup
pg_dump -U postgres -h localhost jhonatan_db > $BACKUP_FILE

# Compress
gzip $BACKUP_FILE

# Upload to S3
aws s3 cp ${BACKUP_FILE}.gz s3://jhonatan-backups/

echo "Backup created: ${BACKUP_FILE}.gz"
```

---

## FASE 2 - MOTOR DE IA (20% FALTANDO)

### Integração DeepSeek/Mistral
```python
# backend/app/services/llm_service.py - adicionar métodos

@staticmethod
def generate_with_deepseek(prompt: str, model: str = "deepseek-chat"):
    """DeepSeek integration"""
    # Usar OpenAI client com base URL customizada
    from openai import OpenAI
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com/v1"
    )
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

@staticmethod
def generate_with_mistral(prompt: str, model: str = "mistral-large"):
    """Mistral integration"""
    from mistralai.client import MistralClient
    client = MistralClient(api_key=os.getenv("MISTRAL_API_KEY"))
    response = client.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response.choices[0].message.content
```

### Microserviços Generator
```python
@staticmethod
def create_microservices_prompt(description: str):
    return f"""
    Generate a complete microservices architecture for: {description}
    
    Include:
    1. Service 1 - API Gateway (FastAPI)
    2. Service 2 - User Service (Node.js)
    3. Service 3 - Payment Service (Go)
    4. Service 4 - Notification Service (Python)
    5. docker-compose.yml para orquestração
    6. API Gateway routing
    7. Inter-service communication
    8. Message Queue (RabbitMQ/Redis)
    
    Make each service independent and scalable.
    """
```

---

## FASE 3 - IDE ONLINE (25% FALTANDO)

### Frontend React - Monaco Editor
```javascript
// apps/web/components/CodeEditor.jsx
import React, { useRef } from 'react';
import Editor from '@monaco-editor/react';

export default function CodeEditor({ projectId, fileId, initialCode, onSave }) {
  const editorRef = useRef(null);

  const handleSave = async () => {
    const code = editorRef.current.getValue();
    await fetch(`/api/v1/ide/projects/${projectId}/files/${fileId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: code })
    });
    onSave(code);
  };

  return (
    <div className="flex flex-col h-screen">
      <Editor
        defaultValue={initialCode}
        language="python"
        theme="vs-dark"
        onMount={(editor) => (editorRef.current = editor)}
      />
      <button onClick={handleSave}>Save</button>
    </div>
  );
}
```

### Terminal WebSocket
```python
# backend/app/routers/terminal_ws.py
from fastapi import WebSocket, APIRouter

router = APIRouter()

@router.websocket("/ws/terminal/{project_id}")
async def websocket_terminal(websocket: WebSocket, project_id: str):
    """WebSocket terminal connection"""
    await websocket.accept()
    
    container = docker_client.containers.get(project_id)
    
    try:
        while True:
            command = await websocket.receive_text()
            exit_code, output = container.exec_run(command)
            await websocket.send_text(output.decode('utf-8'))
    except Exception as e:
        await websocket.send_text(f"Error: {str(e)}")
    finally:
        await websocket.close()
```

---

## FASE 5 - ENGENHARIA DE SOFTWARE (40% FALTANDO)

### Documentação Automática
```python
# backend/app/services/documentation_service.py

class DocumentationGenerator:
    @staticmethod
    def generate_from_routes(app):
        """Generate markdown docs from FastAPI routes"""
        from fastapi.openapi.utils import get_openapi
        
        spec = get_openapi(
            title=app.title,
            version=app.version,
            routes=app.routes
        )
        
        md = f"# {app.title}\n\n"
        md += f"{app.description}\n\n"
        
        for path, methods in spec['paths'].items():
            md += f"## {path}\n\n"
            for method, details in methods.items():
                md += f"### {method.upper()}\n\n"
                md += f"{details.get('summary', '')}\n\n"
                md += f"**Parameters:** {details.get('parameters', [])}\n\n"
        
        return md
    
    @staticmethod
    def generate_architecture_doc():
        """Generate architecture documentation"""
        return """
# Arquitetura do Sistema

## Camadas
1. **Presentation**: FastAPI Routes
2. **Business Logic**: Services
3. **Data Access**: SQLAlchemy Models
4. **Database**: PostgreSQL

## Padrões
- Clean Architecture
- Repository Pattern
- Dependency Injection

## Fluxo de Dados
Request → Router → Service → Model → Database
"""
```

---

## FASE 6 - DEVOPS (30% FALTANDO)

### GitLab CI
```yaml
# .gitlab-ci.yml
stages:
  - build
  - test
  - deploy

build:
  stage: build
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
  only:
    - main

test:
  stage: test
  script:
    - cd backend
    - pytest tests/ --cov=app
  coverage: '/TOTAL.*\s+(\d+%)$/'

deploy:
  stage: deploy
  script:
    - docker pull $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
    - docker tag $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA $CI_REGISTRY_IMAGE:latest
    - docker push $CI_REGISTRY_IMAGE:latest
  only:
    - main
```

### Prometheus Metrics
```python
# backend/app/middleware/metrics.py
from prometheus_client import Counter, Histogram, start_http_server
import time

REQUEST_COUNT = Counter('requests_total', 'Total HTTP Requests')
REQUEST_TIME = Histogram('request_duration_seconds', 'HTTP Request Duration')

@app.middleware("http")
async def add_metrics(request, call_next):
    REQUEST_COUNT.inc()
    start_time = time.time()
    response = await call_next(request)
    REQUEST_TIME.observe(time.time() - start_time)
    return response
```

---

## FASE 7 - TESTES (35% FALTANDO)

### Suite Completa de Testes
```python
# backend/tests/test_integration.py
import pytest
from sqlalchemy.orm import Session
from app.models.user_auth import User
from app.services.llm_service import LLMService

class TestLLMIntegration:
    """Testes de integração LLM"""
    
    @pytest.mark.asyncio
    async def test_openai_generation(self):
        """Test OpenAI code generation"""
        result = LLMService.generate_code(
            "Create a hello world function",
            "python",
            "openai"
        )
        assert result['status'] == 'success'
        assert len(result['code']) > 0
    
    @pytest.mark.asyncio
    async def test_code_analysis(self):
        """Test code analysis"""
        code = '''
def hello():
    print("Hello")
'''
        analysis = CodeAnalysisService.analyze_code(code, 'python')
        assert analysis['quality_score'] > 0
        assert analysis['functions'] == 1
```

---

## FASE 10 - IA AVANÇADA (45% FALTANDO)

### Agentes Especializados
```python
# backend/app/agents/specialized_agents.py

class ArchitectAgent:
    """Software Architect Agent"""
    
    @staticmethod
    def design_system(requirements: str):
        prompt = f"""
        Como Arquiteto de Software, design um sistema completo para:
        {requirements}
        
        Inclua:
        1. Arquitetura geral (camadas, componentes)
        2. Padrões de design
        3. Fluxo de dados
        4. Escalabilidade
        5. Segurança
        6. Performance considerations
        """
        return LLMService.generate_code(prompt, "architecture")

class BackendEngineer:
    """Backend Engineer Agent"""
    
    @staticmethod
    def implement_api(spec: str):
        prompt = f"""
        Como Backend Engineer, implemente a API:
        {spec}
        
        Inclua:
        - FastAPI routes
        - Database models
        - Authentication
        - Validation
        - Error handling
        - API docs
        """
        return LLMService.generate_code(prompt, "python")
```

---

## FASE 12 - ESCALABILIDADE (20% FALTANDO)

### Kubernetes Deployment
```yaml
# deployment/k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: jhonatan-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: jhonatan-api
  template:
    metadata:
      labels:
        app: jhonatan-api
    spec:
      containers:
      - name: api
        image: registry.example.com/jhonatan-api:latest
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: jhonatan-api-service
spec:
  selector:
    app: jhonatan-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

---

## 🚀 PRÓXIMAS AÇÕES IMEDIATAS

1. **Instalar dependências faltantes**:
```bash
pip install boto3 stripe mistralai docker prometheus-client websockets
```

2. **Configurar variáveis de ambiente**:
```bash
cp .env.example .env
# Editar .env com chaves de API
```

3. **Executar migrations**:
```bash
cd backend
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

4. **Testar endpoints**:
```bash
python -m pytest backend/tests/ -v --cov
```

5. **Iniciar sistema**:
```bash
docker-compose up -d
```

---

## 📊 Progress Tracking

- [ ] FASE 1 - 100% (avatar + backup)
- [ ] FASE 2 - 100% (DeepSeek + Mistral + Microservices)
- [ ] FASE 3 - 100% (IDE Frontend + WebSocket Terminal)
- [ ] FASE 4 - 100% (testado com Docker)
- [ ] FASE 5 - 100% (Auto-docs + Architecture)
- [ ] FASE 6 - 100% (GitLab + Prometheus)
- [ ] FASE 7 - 100% (Suite completa de testes)
- [ ] FASE 8 - 100% (completo)
- [ ] FASE 9 - 100% (completo)
- [ ] FASE 10 - 100% (Agentes especializados)
- [ ] FASE 11 - 100% (completo)
- [ ] FASE 12 - 100% (Kubernetes + HA)

---

**Tempo estimado de conclusão: 4-6 semanas com desenvolvimento paralelo**
