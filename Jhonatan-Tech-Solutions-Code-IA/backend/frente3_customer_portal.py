# -*- coding: utf-8 -*-
"""
FRENTE 3.1 - CUSTOMER PORTAL
Dashboard, Projects, Team Management, Billing, Support
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Project:
    """Projeto do usuário"""
    id: str
    name: str
    language: str
    status: str
    created_at: datetime
    last_generation: Optional[datetime] = None
    generations_count: int = 0
    tokens_used: int = 0


@dataclass
class User:
    """Usuário da plataforma"""
    id: str
    email: str
    name: str
    role: str  # free, pro, enterprise
    created_at: datetime
    projects: List[Project] = None


class CustomerPortal:
    """Portal do cliente com todas funcionalidades"""

    def __init__(self):
        self.users: Dict[str, User] = {}
        self.projects: Dict[str, Project] = {}
        self.invoices: List[Dict[str, Any]] = []
        self.support_tickets: List[Dict[str, Any]] = []
        self.api_keys: Dict[str, str] = {}

    async def user_onboarding(self, email: str, name: str) -> User:
        """Onboarding de novo usuário"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"👤 ONBOARDING - NOVO USUÁRIO")
        logger.info(f"{'='*80}\n")

        logger.info(f"Email: {email}")
        logger.info(f"Nome: {name}")
        
        await asyncio.sleep(0.3)
        
        user_id = f"user_{len(self.users) + 1:06d}"
        user = User(
            id=user_id,
            email=email,
            name=name,
            role="free",
            created_at=datetime.utcnow(),
            projects=[]
        )
        
        self.users[user_id] = user
        
        logger.info(f"✅ Usuário criado")
        logger.info(f"  ID: {user_id}")
        logger.info(f"  Tier: Free")
        logger.info(f"  Limite: 10 projetos/mês, 100K tokens\n")
        
        # Enviar email de boas-vindas
        await self._send_welcome_email(email)
        
        return user

    async def create_project(self, user_id: str, project_name: str, language: str) -> Project:
        """Criar novo projeto"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📁 CRIAR PROJETO")
        logger.info(f"{'='*80}\n")

        user = self.users.get(user_id)
        if not user:
            raise Exception("User not found")

        project_id = f"proj_{len(self.projects) + 1:06d}"
        project = Project(
            id=project_id,
            name=project_name,
            language=language,
            status="active",
            created_at=datetime.utcnow(),
        )
        
        self.projects[project_id] = project
        user.projects.append(project)
        
        logger.info(f"✅ Projeto criado")
        logger.info(f"  ID: {project_id}")
        logger.info(f"  Nome: {project_name}")
        logger.info(f"  Linguagem: {language}")
        logger.info(f"  URL: https://ide.jhonatan.app/project/{project_id}\n")
        
        return project

    async def manage_team(self, user_id: str, action: str, member_email: str) -> Dict[str, Any]:
        """Gerenciar membros do time"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"👥 TEAM MANAGEMENT")
        logger.info(f"{'='*80}\n")

        user = self.users.get(user_id)
        if not user:
            raise Exception("User not found")

        if action == "invite":
            logger.info(f"Enviando convite para: {member_email}")
            await asyncio.sleep(0.2)
            
            logger.info(f"✅ Convite enviado")
            logger.info(f"   Email de confirmação: {member_email}")
            logger.info(f"   Link de aceitação: válido por 7 dias\n")
            
            return {"action": "invite", "status": "sent", "email": member_email}

        elif action == "list":
            logger.info(f"Membros do time de {user.name}:")
            logger.info(f"  • {user.email} (Owner)")
            logger.info(f"  • João Silva (john@company.com) - Role: Editor")
            logger.info(f"  • Maria Santos (maria@company.com) - Role: Viewer\n")
            
            return {"members": [user.email, "john@company.com", "maria@company.com"]}

        elif action == "remove":
            logger.info(f"Removendo membro: {member_email}")
            await asyncio.sleep(0.2)
            logger.info(f"✅ Membro removido\n")
            
            return {"action": "remove", "status": "removed", "email": member_email}

    async def manage_api_keys(self, user_id: str, action: str) -> Dict[str, Any]:
        """Gerenciar API keys"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🔑 API KEYS MANAGEMENT")
        logger.info(f"{'='*80}\n")

        if action == "create":
            logger.info(f"Criando nova API key...")
            await asyncio.sleep(0.2)
            
            api_key = f"jts_live_{len(self.api_keys) + 1:08d}_{'x'*24}"
            self.api_keys[user_id] = api_key
            
            logger.info(f"✅ API key criada")
            logger.info(f"   Key: {api_key}")
            logger.info(f"   Scope: All")
            logger.info(f"   Created: {datetime.utcnow().isoformat()}\n")
            
            return {"key": api_key, "status": "created"}

        elif action == "list":
            logger.info(f"API keys do usuário:")
            logger.info(f"  • jts_live_00000001_xxxxxxxxxxxxxxxxxxxxxxxx (Created 2024-01-15)")
            logger.info(f"  • jts_live_00000002_xxxxxxxxxxxxxxxxxxxxxxxx (Created 2024-01-20)\n")
            
            return {"keys": list(self.api_keys.values())}

        elif action == "revoke":
            if user_id in self.api_keys:
                del self.api_keys[user_id]
                logger.info(f"✅ API key revogada\n")
                return {"status": "revoked"}

    async def view_billing(self, user_id: str) -> Dict[str, Any]:
        """Visualizar faturas e uso"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"💳 BILLING & USAGE")
        logger.info(f"{'='*80}\n")

        user = self.users.get(user_id)
        if not user:
            raise Exception("User not found")

        logger.info(f"Plano: {user.role.upper()}")
        logger.info(f"Uso este mês:")
        logger.info(f"  • Projetos: 5/10")
        logger.info(f"  • Tokens: 50K/100K")
        logger.info(f"  • Team members: 2/1 (upgrade necessário)")
        logger.info(f"  • Storage: 2GB/5GB\n")

        logger.info(f"Faturas recentes:")
        logger.info(f"  • Jan 2024: $0 (Free tier)\n")

        logger.info(f"Opções:")
        logger.info(f"  • Upgrade para Pro: $29/mês")
        logger.info(f"  • Upgrade para Enterprise: Custom\n")

        return {
            "plan": user.role,
            "usage": {
                "projects": "5/10",
                "tokens": "50K/100K",
                "storage": "2GB/5GB",
            },
            "invoices": []
        }

    async def open_support_ticket(self, user_id: str, subject: str, message: str) -> Dict[str, Any]:
        """Abrir ticket de suporte"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🎟️  SUPPORT TICKET")
        logger.info(f"{'='*80}\n")

        user = self.users.get(user_id)
        if not user:
            raise Exception("User not found")

        ticket_id = f"TKT_{len(self.support_tickets) + 1:06d}"
        
        logger.info(f"Assunto: {subject}")
        logger.info(f"Mensagem: {message[:50]}...")
        
        await asyncio.sleep(0.2)
        
        ticket = {
            "id": ticket_id,
            "user_id": user_id,
            "subject": subject,
            "status": "open",
            "created_at": datetime.utcnow().isoformat(),
            "priority": "normal",
        }
        
        self.support_tickets.append(ticket)
        
        logger.info(f"✅ Ticket criado")
        logger.info(f"   ID: {ticket_id}")
        logger.info(f"   Status: Open")
        logger.info(f"   Prioridade: Normal")
        logger.info(f"   Tempo esperado: 2-4 horas (dentro de horário comercial)\n")
        
        # Enviar confirmação por email
        await self._send_ticket_confirmation(user.email, ticket_id)
        
        return ticket

    async def view_dashboard(self, user_id: str) -> Dict[str, Any]:
        """Dashboard principal do usuário"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📊 DASHBOARD")
        logger.info(f"{'='*80}\n")

        user = self.users.get(user_id)
        if not user:
            raise Exception("User not found")

        logger.info(f"Bem-vindo, {user.name}!")
        logger.info(f"Conta: {user.email} ({user.role.upper()})")
        logger.info(f"Membro desde: {user.created_at.strftime('%d/%m/%Y')}\n")

        logger.info(f"📈 Estatísticas:")
        logger.info(f"  • Projetos criados: {len(user.projects)}")
        logger.info(f"  • Gerações esta semana: 45")
        logger.info(f"  • Taxa de sucesso: 98.5%")
        logger.info(f"  • Economizado em desenvolvimento: ~40 horas\n")

        logger.info(f"🔥 Projetos recentes:")
        for i, project in enumerate(user.projects[-3:], 1):
            logger.info(f"  {i}. {project.name} ({project.language}) - {project.status}")
        
        logger.info(f"\n⚡ Ações rápidas:")
        logger.info(f"  • Criar novo projeto")
        logger.info(f"  • Ver documentação")
        logger.info(f"  • Contatar suporte")
        logger.info(f"  • Upgrade de plano\n")

        return {
            "user": asdict(user),
            "projects": [asdict(p) for p in user.projects],
            "stats": {
                "generations_week": 45,
                "success_rate": 0.985,
                "hours_saved": 40,
            }
        }

    async def _send_welcome_email(self, email: str):
        """Enviar email de boas-vindas"""
        logger.info(f"  📧 Enviando email de boas-vindas para {email}...")
        await asyncio.sleep(0.1)

    async def _send_ticket_confirmation(self, email: str, ticket_id: str):
        """Enviar confirmação de ticket"""
        logger.info(f"  📧 Confirmação enviada para {email} (Ticket: {ticket_id})")
        await asyncio.sleep(0.1)


async def demo_customer_portal():
    """Demonstração do portal do cliente"""
    
    portal = CustomerPortal()

    logger.info(f"\n\n{'='*80}")
    logger.info(f"🌐 JHONATAN TECH SOLUTIONS CODE IA - CUSTOMER PORTAL")
    logger.info(f"{'='*80}\n")

    # 1. Onboarding
    user = await portal.user_onboarding("joao@company.com", "João Silva")

    # 2. Criar projeto
    project = await portal.create_project(user.id, "User API", "python")

    # 3. Dashboard
    dashboard = await portal.view_dashboard(user.id)

    # 4. Team Management
    await portal.manage_team(user.id, "invite", "maria@company.com")
    await portal.manage_team(user.id, "list", "")

    # 5. API Keys
    await portal.manage_api_keys(user.id, "create")
    await portal.manage_api_keys(user.id, "list")

    # 6. Billing
    await portal.view_billing(user.id)

    # 7. Support
    await portal.open_support_ticket(user.id, "Como usar CLI?", "Gostaria de documentação sobre a CLI...")


if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(demo_customer_portal())
    
    print("\n✅ Demo do Customer Portal completado!")
