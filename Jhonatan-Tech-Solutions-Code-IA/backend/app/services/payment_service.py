# -*- coding: utf-8 -*-
"""
Payment Service - Integração com Stripe para gerenciamento de pagamentos

Funcionalidades:
- Processamento de pagamentos
- Gerenciamento de assinaturas
- Webhooks de eventos
- Reembolsos
- Faturamento
"""

import os
import logging
from abc import ABC, abstractmethod
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import stripe

logger = logging.getLogger(__name__)


class PaymentStatus(str, Enum):
    """Status de pagamento"""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELED = "canceled"
    REFUNDED = "refunded"


class SubscriptionStatus(str, Enum):
    """Status de assinatura"""
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"
    PAUSED = "paused"


@dataclass
class Payment:
    """Representação de um pagamento"""
    id: str
    user_id: str
    amount: float
    currency: str = "usd"
    status: PaymentStatus = PaymentStatus.PENDING
    stripe_payment_intent_id: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime = None
    updated_at: datetime = None


@dataclass
class Subscription:
    """Representação de uma assinatura"""
    id: str
    user_id: str
    plan_id: str
    status: SubscriptionStatus = SubscriptionStatus.TRIALING
    stripe_subscription_id: Optional[str] = None
    stripe_customer_id: Optional[str] = None
    amount: float = 0.0
    currency: str = "usd"
    billing_cycle_anchor: Optional[datetime] = None
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    canceled_at: Optional[datetime] = None
    created_at: datetime = None


class StripePaymentClient:
    """Cliente para Stripe"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("STRIPE_API_KEY")
        if not self.api_key:
            logger.error("Stripe API key not configured")
            raise ValueError("STRIPE_API_KEY not set")
        
        stripe.api_key = self.api_key
        self.logger = logging.getLogger("StripeClient")
    
    def create_customer(
        self,
        email: str,
        name: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Cria cliente no Stripe"""
        try:
            customer = stripe.Customer.create(
                email=email,
                name=name,
                metadata=metadata or {}
            )
            
            self.logger.info(f"Stripe customer created: {customer.id}")
            
            return {
                "success": True,
                "stripe_customer_id": customer.id,
                "email": customer.email
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Stripe customer creation error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_payment_intent(
        self,
        amount: float,
        currency: str = "usd",
        customer_id: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Cria payment intent"""
        try:
            amount_cents = int(amount * 100)
            
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency=currency,
                customer=customer_id,
                description=description,
                metadata=metadata or {},
                automatic_payment_methods={"enabled": True}
            )
            
            self.logger.info(f"Payment intent created: {intent.id}")
            
            return {
                "success": True,
                "payment_intent_id": intent.id,
                "client_secret": intent.client_secret,
                "status": intent.status,
                "amount": amount
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Payment intent creation error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def retrieve_payment_intent(self, payment_intent_id: str) -> Dict[str, Any]:
        """Recupera payment intent"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            return {
                "success": True,
                "payment_intent_id": intent.id,
                "status": intent.status,
                "amount": intent.amount / 100,
                "currency": intent.currency,
                "customer_id": intent.customer
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Payment intent retrieval error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_subscription(
        self,
        customer_id: str,
        price_id: str,
        metadata: Optional[Dict[str, Any]] = None,
        trial_period_days: Optional[int] = None
    ) -> Dict[str, Any]:
        """Cria assinatura"""
        try:
            params = {
                "customer": customer_id,
                "items": [{"price": price_id}],
                "metadata": metadata or {},
                "expand": ["latest_invoice.payment_intent"]
            }
            
            if trial_period_days:
                params["trial_period_days"] = trial_period_days
            
            subscription = stripe.Subscription.create(**params)
            
            self.logger.info(f"Subscription created: {subscription.id}")
            
            return {
                "success": True,
                "subscription_id": subscription.id,
                "status": subscription.status,
                "current_period_end": datetime.fromtimestamp(subscription.current_period_end).isoformat()
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Subscription creation error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def cancel_subscription(
        self,
        subscription_id: str,
        at_period_end: bool = True
    ) -> Dict[str, Any]:
        """Cancela assinatura"""
        try:
            if at_period_end:
                subscription = stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True
                )
            else:
                subscription = stripe.Subscription.delete(subscription_id)
            
            self.logger.info(f"Subscription canceled: {subscription_id}")
            
            return {
                "success": True,
                "subscription_id": subscription.id,
                "status": subscription.status
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Subscription cancellation error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_refund(
        self,
        payment_intent_id: str,
        amount: Optional[float] = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Cria reembolso"""
        try:
            params = {
                "payment_intent": payment_intent_id,
                "reason": reason or "requested_by_customer"
            }
            
            if amount:
                params["amount"] = int(amount * 100)
            
            refund = stripe.Refund.create(**params)
            
            self.logger.info(f"Refund created: {refund.id}")
            
            return {
                "success": True,
                "refund_id": refund.id,
                "status": refund.status,
                "amount": refund.amount / 100
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Refund creation error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_payment_methods(self, customer_id: str) -> Dict[str, Any]:
        """Lista métodos de pagamento do cliente"""
        try:
            payment_methods = stripe.PaymentMethod.list(
                customer=customer_id,
                type="card"
            )
            
            return {
                "success": True,
                "payment_methods": [
                    {
                        "id": pm.id,
                        "card_brand": pm.card.brand,
                        "card_last4": pm.card.last4,
                        "card_exp_month": pm.card.exp_month,
                        "card_exp_year": pm.card.exp_year
                    }
                    for pm in payment_methods.data
                ]
            }
        except stripe.error.StripeError as e:
            self.logger.error(f"Payment methods list error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def verify_webhook_signature(
        self,
        payload: bytes,
        sig_header: str,
        webhook_secret: Optional[str] = None
    ) -> bool:
        """Verifica assinatura de webhook"""
        try:
            webhook_secret = webhook_secret or os.getenv("STRIPE_WEBHOOK_SECRET")
            
            event = stripe.Webhook.construct_event(
                payload,
                sig_header,
                webhook_secret
            )
            return event
        except stripe.error.SignatureVerificationError as e:
            self.logger.error(f"Webhook signature verification error: {str(e)}")
            return None
        except ValueError as e:
            self.logger.error(f"Webhook payload error: {str(e)}")
            return None


class PaymentService:
    """Serviço de pagamentos de alto nível"""
    
    def __init__(self):
        self.stripe_client = StripePaymentClient()
        self.logger = logging.getLogger("PaymentService")
    
    def create_customer_for_user(
        self,
        user_id: str,
        email: str,
        full_name: str
    ) -> Dict[str, Any]:
        """Cria cliente Stripe para novo usuário"""
        return self.stripe_client.create_customer(
            email=email,
            name=full_name,
            metadata={"user_id": user_id}
        )
    
    def create_payment(
        self,
        user_id: str,
        amount: float,
        stripe_customer_id: str,
        description: str,
        plan_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Cria pagamento"""
        return self.stripe_client.create_payment_intent(
            amount=amount,
            customer_id=stripe_customer_id,
            description=description,
            metadata={
                "user_id": user_id,
                "plan_id": plan_id or "custom"
            }
        )
    
    def confirm_payment(self, payment_intent_id: str) -> Dict[str, Any]:
        """Confirma pagamento"""
        return self.stripe_client.retrieve_payment_intent(payment_intent_id)
    
    def create_subscription(
        self,
        user_id: str,
        stripe_customer_id: str,
        price_id: str,
        plan_id: str,
        trial_days: Optional[int] = None
    ) -> Dict[str, Any]:
        """Cria assinatura para usuário"""
        return self.stripe_client.create_subscription(
            customer_id=stripe_customer_id,
            price_id=price_id,
            metadata={
                "user_id": user_id,
                "plan_id": plan_id
            },
            trial_period_days=trial_days
        )
    
    def cancel_user_subscription(
        self,
        subscription_id: str,
        at_end_of_period: bool = True
    ) -> Dict[str, Any]:
        """Cancela assinatura do usuário"""
        return self.stripe_client.cancel_subscription(
            subscription_id=subscription_id,
            at_period_end=at_end_of_period
        )
    
    def refund_payment(
        self,
        payment_intent_id: str,
        amount: Optional[float] = None,
        reason: str = "requested_by_customer"
    ) -> Dict[str, Any]:
        """Reembolsa pagamento"""
        return self.stripe_client.create_refund(
            payment_intent_id=payment_intent_id,
            amount=amount,
            reason=reason
        )
    
    def get_payment_methods(self, stripe_customer_id: str) -> Dict[str, Any]:
        """Obtém métodos de pagamento do cliente"""
        return self.stripe_client.list_payment_methods(stripe_customer_id)


# ========== EXPORT ==========

__all__ = [
    "PaymentService",
    "StripePaymentClient",
    "Payment",
    "Subscription",
    "PaymentStatus",
    "SubscriptionStatus"
]
