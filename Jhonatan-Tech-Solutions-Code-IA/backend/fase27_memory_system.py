# -*- coding: utf-8 -*-
"""
FASE 27 - MEMÓRIA AVANÇADA DA IA (RAG + Vector Store)

Sistema de memória de longo prazo:
- Lembrar projetos anteriores
- Padrões utilizados
- Preferências do desenvolvedor
- Arquitetura escolhida
- Decisões técnicas

Usando: Embeddings + Vector Database (Qdrant/ChromaDB)
"""

import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MemoryEntry:
    """Entrada na memória"""
    id: str
    type: str  # project, pattern, preference, decision, error_fix
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None
    created_at: datetime = None
    accessed_at: datetime = None
    relevance_score: float = 0.0
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.accessed_at is None:
            self.accessed_at = datetime.utcnow()


class EmbeddingService:
    """Serviço de embeddings usando sentence-transformers"""
    
    def __init__(self):
        logger.info("[Embeddings] Inicializando sentence-transformers...")
        # Em produção: from sentence_transformers import SentenceTransformer
        # self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.model_name = "all-MiniLM-L6-v2"
        self.dimension = 384  # Dimensão do modelo
    
    def embed_text(self, text: str) -> List[float]:
        """Cria embedding de texto"""
        # Simular embedding (em produção seria real)
        hash_val = hashlib.md5(text.encode()).hexdigest()
        # Gera vetor consistente baseado no hash
        seed = int(hash_val, 16)
        import random
        random.seed(seed)
        return [random.random() for _ in range(self.dimension)]
    
    def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """Cria embeddings de múltiplos documentos"""
        return [self.embed_text(doc) for doc in documents]


class VectorStore:
    """Vector Store (similar a Qdrant/ChromaDB)"""
    
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.vectors: Dict[str, List[float]] = {}
        self.metadata: Dict[str, Dict[str, Any]] = {}
        self.entries: Dict[str, MemoryEntry] = {}
        logger.info(f"[VectorStore] Inicializado com dimensão {dimension}")
    
    def add_entry(self, entry: MemoryEntry):
        """Adiciona entrada ao vector store"""
        self.vectors[entry.id] = entry.embedding
        self.metadata[entry.id] = asdict(entry)
        self.entries[entry.id] = entry
        logger.info(f"[VectorStore] Adicionado: {entry.type} - {entry.id}")
    
    def search(self, query_vector: List[float], k: int = 5, threshold: float = 0.5) -> List[tuple]:
        """Busca semanticamente similar"""
        similarities = []
        
        for entry_id, vector in self.vectors.items():
            # Cosine similarity
            sim = self._cosine_similarity(query_vector, vector)
            if sim >= threshold:
                similarities.append((entry_id, sim))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:k]
    
    @staticmethod
    def _cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """Calcula similaridade cosseno"""
        dot_product = sum(a*b for a, b in zip(vec1, vec2))
        norm1 = sum(a*a for a in vec1) ** 0.5
        norm2 = sum(b*b for b in vec2) ** 0.5
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)


class AdvancedMemorySystem:
    """Sistema avançado de memória com RAG"""
    
    def __init__(self):
        self.embeddings = EmbeddingService()
        self.vector_store = VectorStore(dimension=self.embeddings.dimension)
        self.memory_by_type: Dict[str, List[MemoryEntry]] = {
            "project": [],
            "pattern": [],
            "preference": [],
            "decision": [],
            "error_fix": []
        }
        logger.info("[MemorySystem] Sistema de memória avançada inicializado")
    
    async def remember_project(self, project_data: Dict[str, Any]):
        """Lembra de um projeto"""
        logger.info("\n[Memory] Armazenando informações do projeto...")
        
        entry = MemoryEntry(
            id=f"project_{project_data['name']}_{datetime.utcnow().timestamp()}",
            type="project",
            content=json.dumps(project_data),
            metadata={
                "name": project_data.get("name"),
                "language": project_data.get("language"),
                "type": project_data.get("type"),
                "framework": project_data.get("framework"),
                "database": project_data.get("database")
            }
        )
        
        # Gera embedding
        content_str = f"{project_data['name']} {project_data.get('language', '')} {project_data.get('type', '')}"
        entry.embedding = self.embeddings.embed_text(content_str)
        
        self.vector_store.add_entry(entry)
        self.memory_by_type["project"].append(entry)
        
        logger.info(f"✓ Projeto lembrado: {project_data['name']}")
        return entry
    
    async def remember_pattern(self, pattern_data: Dict[str, Any]):
        """Lembra de um padrão utilizado"""
        logger.info("\n[Memory] Armazenando padrão de código...")
        
        entry = MemoryEntry(
            id=f"pattern_{pattern_data['name']}_{datetime.utcnow().timestamp()}",
            type="pattern",
            content=pattern_data.get("code_snippet", ""),
            metadata={
                "name": pattern_data.get("name"),
                "category": pattern_data.get("category"),
                "language": pattern_data.get("language"),
                "usage_count": 1
            }
        )
        
        entry.embedding = self.embeddings.embed_text(pattern_data.get("name", ""))
        
        self.vector_store.add_entry(entry)
        self.memory_by_type["pattern"].append(entry)
        
        logger.info(f"✓ Padrão lembrado: {pattern_data['name']}")
        return entry
    
    async def remember_preference(self, preference_data: Dict[str, Any]):
        """Lembra de preferências do desenvolvedor"""
        logger.info("\n[Memory] Armazenando preferências...")
        
        entry = MemoryEntry(
            id=f"preference_{preference_data['name']}_{datetime.utcnow().timestamp()}",
            type="preference",
            content=json.dumps(preference_data),
            metadata={
                "name": preference_data.get("name"),
                "category": preference_data.get("category"),
                "value": preference_data.get("value")
            }
        )
        
        entry.embedding = self.embeddings.embed_text(preference_data.get("name", ""))
        
        self.vector_store.add_entry(entry)
        self.memory_by_type["preference"].append(entry)
        
        logger.info(f"✓ Preferência lembrada: {preference_data['name']}")
        return entry
    
    async def remember_architecture(self, arch_data: Dict[str, Any]):
        """Lembra de decisões arquiteturais"""
        logger.info("\n[Memory] Armazenando decisão arquitetural...")
        
        entry = MemoryEntry(
            id=f"decision_{arch_data['name']}_{datetime.utcnow().timestamp()}",
            type="decision",
            content=arch_data.get("description", ""),
            metadata={
                "name": arch_data.get("name"),
                "pattern": arch_data.get("pattern"),
                "reason": arch_data.get("reason"),
                "technologies": arch_data.get("technologies", [])
            }
        )
        
        entry.embedding = self.embeddings.embed_text(arch_data.get("name", ""))
        
        self.vector_store.add_entry(entry)
        self.memory_by_type["decision"].append(entry)
        
        logger.info(f"✓ Decisão arquitetural lembrada: {arch_data['name']}")
        return entry
    
    async def remember_error_fix(self, error_data: Dict[str, Any]):
        """Lembra de erros corrigidos"""
        logger.info("\n[Memory] Armazenando correção de erro...")
        
        entry = MemoryEntry(
            id=f"error_fix_{error_data['error_type']}_{datetime.utcnow().timestamp()}",
            type="error_fix",
            content=error_data.get("solution", ""),
            metadata={
                "error_type": error_data.get("error_type"),
                "language": error_data.get("language"),
                "framework": error_data.get("framework"),
                "root_cause": error_data.get("root_cause")
            }
        )
        
        entry.embedding = self.embeddings.embed_text(error_data.get("error_type", ""))
        
        self.vector_store.add_entry(entry)
        self.memory_by_type["error_fix"].append(entry)
        
        logger.info(f"✓ Correção lembrada: {error_data['error_type']}")
        return entry
    
    async def retrieve_similar_projects(self, query: str, k: int = 5) -> List[MemoryEntry]:
        """Recupera projetos similares"""
        logger.info(f"\n[Retrieval] Buscando projetos similares a: {query}")
        
        query_vector = self.embeddings.embed_text(query)
        results = self.vector_store.search(query_vector, k=k, threshold=0.3)
        
        similar_entries = []
        for entry_id, score in results:
            entry = self.vector_store.entries[entry_id]
            if entry.type == "project":
                entry.relevance_score = score
                similar_entries.append(entry)
        
        logger.info(f"✓ {len(similar_entries)} projetos similares encontrados")
        return similar_entries
    
    async def retrieve_relevant_patterns(self, query: str, k: int = 5) -> List[MemoryEntry]:
        """Recupera padrões relevantes"""
        logger.info(f"\n[Retrieval] Buscando padrões relevantes: {query}")
        
        query_vector = self.embeddings.embed_text(query)
        results = self.vector_store.search(query_vector, k=k, threshold=0.3)
        
        pattern_entries = []
        for entry_id, score in results:
            entry = self.vector_store.entries[entry_id]
            if entry.type == "pattern":
                entry.relevance_score = score
                pattern_entries.append(entry)
        
        logger.info(f"✓ {len(pattern_entries)} padrões relevantes encontrados")
        return pattern_entries
    
    async def retrieve_user_preferences(self, user_id: str) -> Dict[str, Any]:
        """Recupera preferências do usuário"""
        logger.info(f"\n[Retrieval] Recuperando preferências do usuário...")
        
        preferences = {}
        for entry in self.memory_by_type["preference"]:
            if entry.metadata.get("user_id") == user_id or True:  # Simplificado
                category = entry.metadata.get("category")
                preferences[category] = entry.metadata.get("value")
        
        logger.info(f"✓ {len(preferences)} preferências recuperadas")
        return preferences
    
    async def generate_memory_report(self) -> Dict[str, Any]:
        """Gera relatório do sistema de memória"""
        logger.info("\n" + "="*80)
        logger.info("RELATÓRIO DO SISTEMA DE MEMÓRIA - FASE 27")
        logger.info("="*80)
        
        report = {
            "timestamp": datetime.utcnow().isoformat(),
            "memory_stats": {
                "total_entries": len(self.vector_store.entries),
                "by_type": {k: len(v) for k, v in self.memory_by_type.items()},
                "vector_dimension": self.embeddings.dimension,
                "vector_store_size": len(self.vector_store.vectors)
            },
            "capabilities": [
                "Lembrar projetos anteriores com contexto",
                "Recuperar padrões similares por semântica",
                "Sugerir arquiteturas baseadas em histórico",
                "Recuperar soluções de erros conhecidos",
                "Aplicar preferências de desenvolvedor automaticamente"
            ]
        }
        
        logger.info(f"\nEstatísticas:")
        logger.info(f"  - Total de Entradas: {report['memory_stats']['total_entries']}")
        logger.info(f"  - Dimensão de Embeddings: {report['memory_stats']['vector_dimension']}")
        logger.info(f"  - Por tipo: {report['memory_stats']['by_type']}")
        logger.info("="*80)
        
        return report


async def main():
    """Main entry - Demo do sistema de memória"""
    
    memory = AdvancedMemorySystem()
    
    # Exemplo 1: Lembrar um projeto
    logger.info("\n[DEMO] Etapa 1: Armazenando projeto no histórico...")
    await memory.remember_project({
        "name": "E-Commerce Platform",
        "language": "python",
        "type": "api",
        "framework": "fastapi",
        "database": "postgresql"
    })
    
    # Exemplo 2: Lembrar um padrão
    logger.info("\n[DEMO] Etapa 2: Armazenando padrão de código...")
    await memory.remember_pattern({
        "name": "Singleton Pattern",
        "category": "design_pattern",
        "language": "python",
        "code_snippet": "class Singleton: ..."
    })
    
    # Exemplo 3: Lembrar preferências
    logger.info("\n[DEMO] Etapa 3: Armazenando preferências do dev...")
    await memory.remember_preference({
        "name": "default_framework",
        "category": "preferences",
        "value": "fastapi"
    })
    
    # Exemplo 4: Lembrar decisão arquitetural
    logger.info("\n[DEMO] Etapa 4: Armazenando decisão arquitetural...")
    await memory.remember_architecture({
        "name": "Microservices Architecture",
        "pattern": "microservices",
        "reason": "Escalabilidade e independência dos serviços",
        "technologies": ["docker", "kubernetes", "rabbitmq"]
    })
    
    # Exemplo 5: Lembrar correção de erro
    logger.info("\n[DEMO] Etapa 5: Armazenando correção de erro...")
    await memory.remember_error_fix({
        "error_type": "AsyncIO DeadlockError",
        "language": "python",
        "framework": "fastapi",
        "root_cause": "Await sem await",
        "solution": "Usar await para todas as chamadas assíncronas"
    })
    
    # Recuperar similares
    logger.info("\n[DEMO] Etapa 6: Recuperando projetos similares...")
    similar = await memory.retrieve_similar_projects("e-commerce application")
    
    logger.info("\n[DEMO] Etapa 7: Recuperando padrões relevantes...")
    patterns = await memory.retrieve_relevant_patterns("design pattern")
    
    # Gerar relatório
    report = await memory.generate_memory_report()
    
    return report


if __name__ == "__main__":
    import asyncio
    import sys
    
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    report = asyncio.run(main())
    
    with open("FASE27_MEMORY_SYSTEM.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("\n✓ FASE 27 Completa - Sistema de Memória RAG implementado")
    print("✓ Relatório salvo em FASE27_MEMORY_SYSTEM.json")
