# -*- coding: utf-8 -*-
"""
FRENTE 4.1 - LICENSING & BILLING SYSTEM
Cloud License, Self-Hosted License, Subscription Management
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class License:
    """Licença de software"""
    license_key: str
    license_type: str  # cloud, self_hosted, enterprise, trial
    product: str
    version: str
    expiration_date: datetime
    max_instances: int
    activated_instances: int = 0
    valid: bool = True
    grace_period_days: int = 14


@dataclass
class Subscription:
    """Subscrição de cliente"""
    customer_id: str
    plan: str  # free, pro, enterprise
    billing_cycle: str  # monthly, annual
    amount: float
    status: str  # active, paused, cancelled
    start_date: datetime
    renewal_date: datetime
    auto_renew: bool = True


class LicensingServer:
    """Servidor centralizado de licensing"""

    def __init__(self):
        self.licenses: Dict[str, License] = {}
        self.subscriptions: Dict[str, Subscription] = {}
        self.activation_log = []

    async def generate_license(self, customer_id: str, license_type: str, 
                              duration_days: int = 365) -> License:
        """Gera nova licença"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🔐 GENERATE LICENSE")
        logger.info(f"{'='*80}\n")

        logger.info(f"Tipo: {license_type.upper()}")
        logger.info(f"Duração: {duration_days} dias")
        
        await asyncio.sleep(0.2)
        
        # Gerar license key
        license_data = f"{customer_id}_{datetime.utcnow().timestamp()}"
        license_key = hashlib.sha256(license_data.encode()).hexdigest()[:32].upper()
        license_key = f"JTS-{license_key[:8]}-{license_key[8:16]}-{license_key[16:24]}-{license_key[24:32]}"
        
        expiration = datetime.utcnow() + timedelta(days=duration_days)
        
        license_config = {
            "cloud": {
                "max_instances": float('inf'),
                "requires_internet": True,
                "updates": "automatic",
            },
            "self_hosted": {
                "max_instances": 1,
                "requires_internet": False,  # Offline mode suportado
                "updates": "manual",
            },
            "enterprise": {
                "max_instances": float('inf'),
                "requires_internet": False,  # Offline mode com grace period
                "updates": "manual",
            },
            "trial": {
                "max_instances": 1,
                "requires_internet": True,
                "updates": "automatic",
            },
        }
        
        config = license_config.get(license_type, {})
        
        license = License(
            license_key=license_key,
            license_type=license_type,
            product="JHONATAN TECH SOLUTIONS CODE IA",
            version="2.0",
            expiration_date=expiration,
            max_instances=int(config.get("max_instances", 1)) if config.get("max_instances") != float('inf') else float('inf'),
            valid=True,
        )
        
        self.licenses[license_key] = license
        
        logger.info(f"✅ Licença criada")
        logger.info(f"  Key: {license_key}")
        logger.info(f"  Tipo: {license_type}")
        logger.info(f"  Válida até: {expiration.strftime('%d/%m/%Y')}")
        logger.info(f"  Max instances: {config.get('max_instances', 'Unlimited')}")
        logger.info(f"  Offline mode: {'✓' if not config.get('requires_internet', False) else '✗'}\n")
        
        return license

    async def activate_license(self, license_key: str, activation_code: str = None) -> Dict[str, Any]:
        """Ativa licença"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"🔓 ACTIVATE LICENSE")
        logger.info(f"{'='*80}\n")

        logger.info(f"License key: {license_key}")
        
        license = self.licenses.get(license_key)
        if not license:
            logger.error(f"❌ Licença não encontrada")
            raise Exception("Invalid license key")

        if not license.valid:
            logger.error(f"❌ Licença inválida ou expirada")
            raise Exception("License is invalid or expired")

        if datetime.utcnow() > license.expiration_date:
            logger.error(f"❌ Licença expirada")
            raise Exception("License has expired")

        if license.activated_instances >= license.max_instances:
            logger.error(f"❌ Limite de instâncias atingido")
            raise Exception("Maximum instances reached")

        await asyncio.sleep(0.3)
        
        license.activated_instances += 1
        
        logger.info(f"✅ Licença ativada")
        logger.info(f"  Tipo: {license.license_type}")
        logger.info(f"  Versão: {license.version}")
        logger.info(f"  Instâncias ativas: {license.activated_instances}/{license.max_instances}")
        logger.info(f"  Válida até: {license.expiration_date.strftime('%d/%m/%Y')}\n")
        
        self.activation_log.append({
            "license_key": license_key,
            "action": "activate",
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return {
            "status": "activated",
            "license_type": license.license_type,
            "expiration": license.expiration_date.isoformat(),
            "instances": license.activated_instances,
        }

    async def validate_license(self, license_key: str) -> Dict[str, Any]:
        """Valida licença"""
        
        logger.info(f"\n🔍 Validando licença: {license_key}")
        
        await asyncio.sleep(0.1)
        
        license = self.licenses.get(license_key)
        
        if not license:
            logger.warning(f"  ❌ Licença não encontrada")
            return {"valid": False, "reason": "License not found"}

        if not license.valid:
            logger.warning(f"  ❌ Licença inválida")
            return {"valid": False, "reason": "License is invalid"}

        if datetime.utcnow() > license.expiration_date:
            logger.warning(f"  ❌ Licença expirada")
            return {"valid": False, "reason": "License expired"}

        logger.info(f"  ✅ Licença válida")
        return {
            "valid": True,
            "type": license.license_type,
            "expires_at": license.expiration_date.isoformat(),
        }

    async def offline_validation(self, license_key: str) -> Dict[str, Any]:
        """Valida licença offline (para self-hosted)"""
        
        logger.info(f"🔍 Validação offline: {license_key}")
        logger.info(f"  Modo: OFFLINE (sem conexão com servidor)")
        
        await asyncio.sleep(0.1)
        
        license = self.licenses.get(license_key)
        
        if not license:
            logger.warning(f"  ❌ Licença não encontrada no cache local")
            return {"valid": False, "grace_period": False}

        # Verificar grace period
        if datetime.utcnow() > license.expiration_date:
            grace_end = license.expiration_date + timedelta(days=license.grace_period_days)
            
            if datetime.utcnow() <= grace_end:
                logger.warning(f"  ⚠️  Licença expirada, mas em grace period")
                days_left = (grace_end - datetime.utcnow()).days
                logger.warning(f"     Grace period válido por {days_left} dias mais")
                return {
                    "valid": True,
                    "grace_period": True,
                    "grace_period_expires": grace_end.isoformat(),
                }
            else:
                logger.error(f"  ❌ Grace period também expirado")
                return {"valid": False, "grace_period": False}

        logger.info(f"  ✅ Licença válida offline")
        return {"valid": True, "grace_period": False}


class BillingSystem:
    """Sistema de cobrança e subscrição"""

    def __init__(self):
        self.subscriptions: Dict[str, Subscription] = {}
        self.invoices = []
        self.payment_methods: Dict[str, Dict[str, Any]] = {}
        
        # Pricing
        self.plans = {
            "free": {"price": 0, "features": ["10 projects", "1 user", "100K tokens"]},
            "pro": {"price": 29, "features": ["Unlimited projects", "5 users", "10M tokens", "Priority support"]},
            "enterprise": {"price": None, "features": ["Custom", "Custom", "Custom", "Dedicated support"]},
        }

    async def create_subscription(self, customer_id: str, plan: str, 
                                 billing_cycle: str = "monthly") -> Subscription:
        """Cria subscrição"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"💳 CREATE SUBSCRIPTION")
        logger.info(f"{'='*80}\n")

        logger.info(f"Plano: {plan.upper()}")
        logger.info(f"Ciclo: {billing_cycle.upper()}")
        
        if plan not in self.plans:
            raise Exception(f"Invalid plan: {plan}")

        await asyncio.sleep(0.2)
        
        plan_info = self.plans[plan]
        amount = plan_info["price"] if billing_cycle == "monthly" else plan_info["price"] * 12 * 0.8  # 20% discount anual
        
        now = datetime.utcnow()
        renewal_date = now + timedelta(days=30 if billing_cycle == "monthly" else 365)
        
        subscription = Subscription(
            customer_id=customer_id,
            plan=plan,
            billing_cycle=billing_cycle,
            amount=amount or 0,
            status="active",
            start_date=now,
            renewal_date=renewal_date,
            auto_renew=True,
        )
        
        self.subscriptions[customer_id] = subscription
        
        logger.info(f"✅ Subscrição criada")
        logger.info(f"  Status: ACTIVE")
        logger.info(f"  Valor: ${amount or 'Custom'}")
        logger.info(f"  Próxima renovação: {renewal_date.strftime('%d/%m/%Y')}")
        logger.info(f"  Features:")
        for feature in plan_info["features"]:
            logger.info(f"    • {feature}")
        logger.info()
        
        return subscription

    async def process_payment(self, customer_id: str, amount: float, 
                             payment_method: str = "card") -> Dict[str, Any]:
        """Processa pagamento"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"💰 PROCESS PAYMENT")
        logger.info(f"{'='*80}\n")

        logger.info(f"Valor: ${amount:.2f}")
        logger.info(f"Método: {payment_method.upper()}")
        
        await asyncio.sleep(0.3)
        
        # Simular integração com Stripe
        logger.info(f"  Conectando a Stripe...")
        logger.info(f"    ✓ Token validado")
        logger.info(f"    ✓ Card verificado")
        logger.info(f"    ✓ Transaction processed")
        
        transaction_id = f"txn_{len(self.invoices) + 1:08d}"
        
        logger.info(f"✅ Pagamento bem-sucedido")
        logger.info(f"  ID: {transaction_id}")
        logger.info(f"  Status: CONFIRMED\n")
        
        # Gerar invoice
        invoice = {
            "id": f"INV_{len(self.invoices) + 1:08d}",
            "customer_id": customer_id,
            "amount": amount,
            "transaction_id": transaction_id,
            "status": "paid",
            "date": datetime.utcnow().isoformat(),
        }
        
        self.invoices.append(invoice)
        
        return {
            "status": "success",
            "transaction_id": transaction_id,
            "invoice_id": invoice["id"],
            "amount": amount,
        }

    async def upgrade_plan(self, customer_id: str, new_plan: str) -> Dict[str, Any]:
        """Fazer upgrade de plano"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"⬆️  UPGRADE PLAN")
        logger.info(f"{'='*80}\n")

        subscription = self.subscriptions.get(customer_id)
        if not subscription:
            raise Exception("Subscription not found")

        old_plan = subscription.plan
        logger.info(f"De: {old_plan.upper()}")
        logger.info(f"Para: {new_plan.upper()}")
        
        await asyncio.sleep(0.2)
        
        plan_info = self.plans[new_plan]
        amount = plan_info["price"]
        
        logger.info(f"✅ Upgrade processado")
        logger.info(f"  Novo valor: ${amount}/mês")
        logger.info(f"  Crédito pro-rata: -${5:.2f}")
        logger.info(f"  A cobrar: ${amount - 5:.2f}")
        logger.info(f"  Novo ciclo: 30 dias\n")
        
        subscription.plan = new_plan
        subscription.amount = amount
        
        return {
            "old_plan": old_plan,
            "new_plan": new_plan,
            "status": "upgraded",
        }

    async def view_billing_history(self, customer_id: str) -> List[Dict[str, Any]]:
        """Ver histórico de cobrança"""
        
        logger.info(f"\n{'='*80}")
        logger.info(f"📋 BILLING HISTORY")
        logger.info(f"{'='*80}\n")

        logger.info(f"Faturas do cliente {customer_id}:")
        
        customer_invoices = [inv for inv in self.invoices if inv["customer_id"] == customer_id]
        
        for invoice in customer_invoices[-5:]:  # Últimas 5
            logger.info(f"  • {invoice['id']} - ${invoice['amount']:.2f} - {invoice['status'].upper()}")
        
        logger.info()
        return customer_invoices


async def demo_licensing_billing():
    """Demonstração do sistema de licensing e billing"""
    
    logger.info(f"\n\n{'='*80}")
    logger.info(f"🔐 LICENSING & BILLING SYSTEM")
    logger.info(f"{'='*80}\n")

    # 1. Licensing
    licensing = LicensingServer()
    
    # Gerar Cloud License
    cloud_license = await licensing.generate_license("customer_001", "cloud", 365)
    
    # Gerar Self-Hosted License
    selfhosted_license = await licensing.generate_license("customer_002", "self_hosted", 365)
    
    # Gerar Trial License
    trial_license = await licensing.generate_license("customer_003", "trial", 30)
    
    # Ativar licenses
    await licensing.activate_license(cloud_license.license_key)
    await licensing.activate_license(selfhosted_license.license_key)
    
    # Validar licenses
    await licensing.validate_license(cloud_license.license_key)
    
    # Validação offline
    await licensing.offline_validation(selfhosted_license.license_key)

    # 2. Billing
    logger.info(f"\n\n{'='*80}\n")
    
    billing = BillingSystem()
    
    # Criar subscrição
    subscription = await billing.create_subscription("customer_001", "pro", "monthly")
    
    # Processar pagamento
    await billing.process_payment("customer_001", 29.00, "card")
    
    # Upgrade
    await billing.upgrade_plan("customer_001", "enterprise")
    
    # Ver histórico
    await billing.view_billing_history("customer_001")


if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(demo_licensing_billing())
    
    print("\n✅ Demo de Licensing & Billing completado!")
