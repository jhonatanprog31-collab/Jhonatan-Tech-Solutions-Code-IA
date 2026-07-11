# -*- coding: utf-8 -*-
"""
FASE 11 - Subscription & Payments Routes (COMPLETED)
Fully integrated with Stripe for payment processing
"""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.core.database import get_db
from app.routers.auth_routes import get_current_user
from app.models.user_auth import User
from app.models.phases import Subscription, Payment, Organization
from app.services.payment_service import PaymentService
from app.services.email_service import EmailService
from datetime import datetime, timedelta
from uuid import uuid4
import asyncio

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/billing", tags=["Billing"])


# ===================== Subscriptions =====================

@router.get("/subscription")
async def get_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's subscription"""
    subscription = db.query(Subscription).filter(
        Subscription.user_id == current_user.id
    ).first()
    
    if not subscription:
        return {
            "plan": "free",
            "status": "active",
            "features": ["basic_code_generation", "1_project", "community_support"]
        }
    
    return {
        "plan": subscription.plan,
        "status": subscription.status,
        "start_date": subscription.start_date,
        "renewal_date": subscription.renewal_date,
        "stripe_id": subscription.stripe_subscription_id
    }


@router.post("/subscription/upgrade")
async def upgrade_subscription(
    plan: str,  # pro or enterprise
    stripe_price_id: str,  # Price ID from Stripe
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upgrade subscription via Stripe"""
    if plan not in ["pro", "enterprise"]:
        raise HTTPException(status_code=400, detail="Invalid plan")
    
    try:
        payment_service = PaymentService()
        
        # Create subscription with Stripe
        stripe_result = payment_service.create_subscription(
            user_id=str(current_user.id),
            stripe_customer_id=current_user.stripe_customer_id or "",
            price_id=stripe_price_id,
            plan_id=plan,
            trial_days=14  # 14 day trial
        )
        
        if not stripe_result["success"]:
            raise HTTPException(
                status_code=400,
                detail=f"Subscription creation failed: {stripe_result.get('error')}"
            )
        
        # Update or create subscription record
        existing = db.query(Subscription).filter(
            Subscription.user_id == current_user.id
        ).first()
        
        if existing:
            existing.plan = plan
            existing.status = "active"
            existing.renewal_date = datetime.utcnow() + timedelta(days=30)
            existing.stripe_subscription_id = stripe_result["subscription_id"]
        else:
            subscription = Subscription(
                id=uuid4(),
                user_id=current_user.id,
                plan=plan,
                status="active",
                renewal_date=datetime.utcnow() + timedelta(days=30),
                stripe_subscription_id=stripe_result["subscription_id"]
            )
            db.add(subscription)
        
        db.commit()
        
        logger.info(f"User upgraded to {plan}: {current_user.id}")
        
        # Send confirmation email
        try:
            email_service = EmailService(provider="sendgrid")
            asyncio.create_task(
                email_service.send_payment_confirmation_email(
                    email=current_user.email,
                    amount=0,  # Trial
                    plan_name=plan.title(),
                    transaction_id=stripe_result["subscription_id"]
                )
            )
        except Exception as e:
            logger.warning(f"Failed to send confirmation email: {str(e)}")
        
        return {
            "message": "Subscription upgraded",
            "plan": plan,
            "status": stripe_result["status"],
            "renewal_date": stripe_result.get("current_period_end")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upgrade error: {str(e)}")
        raise HTTPException(status_code=500, detail="Upgrade failed")


@router.post("/subscription/cancel")
async def cancel_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel subscription"""
    subscription = db.query(Subscription).filter(
        Subscription.user_id == current_user.id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription")
    
    try:
        payment_service = PaymentService()
        
        # Cancel with Stripe
        stripe_result = payment_service.cancel_user_subscription(
            subscription_id=subscription.stripe_subscription_id,
            at_end_of_period=True
        )
        
        if not stripe_result["success"]:
            raise HTTPException(
                status_code=400,
                detail=f"Cancellation failed: {stripe_result.get('error')}"
            )
        
        # Update local record
        subscription.status = "canceled"
        db.commit()
        
        logger.info(f"Subscription canceled: {current_user.id}")
        
        return {"message": "Subscription canceled"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Cancellation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Cancellation failed")


# ===================== Payments =====================

@router.post("/payment")
async def create_payment(
    amount: float,
    payment_method: str,  # card, pix, boleto
    description: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create payment via Stripe"""
    try:
        # Create payment intent with Stripe
        payment_service = PaymentService()
        
        stripe_result = payment_service.create_payment(
            user_id=str(current_user.id),
            amount=amount,
            stripe_customer_id=current_user.stripe_customer_id or "",
            description=description or "Payment",
            plan_id=None
        )
        
        if not stripe_result["success"]:
            raise HTTPException(
                status_code=400,
                detail=f"Payment creation failed: {stripe_result.get('error')}"
            )
        
        # Store payment in database
        payment = Payment(
            id=uuid4(),
            user_id=current_user.id,
            amount=amount,
            payment_method=payment_method,
            status="pending",
            description=description,
            stripe_payment_intent_id=stripe_result["payment_intent_id"]
        )
        
        db.add(payment)
        db.commit()
        db.refresh(payment)
        
        logger.info(f"Payment created: {payment.id} -> {stripe_result['payment_intent_id']}")
        
        return {
            "id": str(payment.id),
            "amount": amount,
            "status": "pending",
            "method": payment_method,
            "client_secret": stripe_result.get("client_secret")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Payment creation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Payment creation failed")


@router.post("/payment/{payment_id}/confirm")
async def confirm_payment(
    payment_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Confirm payment after Stripe processing"""
    try:
        payment = db.query(Payment).filter(
            Payment.id == payment_id,
            Payment.user_id == current_user.id
        ).first()
        
        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")
        
        payment_service = PaymentService()
        
        # Verify with Stripe
        stripe_result = payment_service.confirm_payment(
            payment.stripe_payment_intent_id
        )
        
        if not stripe_result["success"]:
            raise HTTPException(status_code=400, detail="Payment verification failed")
        
        # Update payment status
        payment.status = stripe_result["status"]
        db.commit()
        
        # Send confirmation email if successful
        if stripe_result["status"] == "succeeded":
            try:
                email_service = EmailService(provider="sendgrid")
                asyncio.create_task(
                    email_service.send_payment_confirmation_email(
                        email=current_user.email,
                        amount=payment.amount,
                        plan_name="Custom Payment",
                        transaction_id=payment.stripe_payment_intent_id
                    )
                )
            except Exception as e:
                logger.warning(f"Failed to send payment confirmation email: {str(e)}")
        
        logger.info(f"Payment confirmed: {payment.id} -> {stripe_result['status']}")
        
        return {
            "id": str(payment.id),
            "amount": payment.amount,
            "status": stripe_result["status"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Payment confirmation error: {str(e)}")
        raise HTTPException(status_code=500, detail="Confirmation failed")


@router.post("/payment/{payment_id}/refund")
async def refund_payment(
    payment_id: str,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Refund a payment"""
    try:
        payment = db.query(Payment).filter(
            Payment.id == payment_id,
            Payment.user_id == current_user.id
        ).first()
        
        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")
        
        payment_service = PaymentService()
        
        # Refund with Stripe
        stripe_result = payment_service.refund_payment(
            payment_intent_id=payment.stripe_payment_intent_id,
            reason=reason or "requested_by_customer"
        )
        
        if not stripe_result["success"]:
            raise HTTPException(status_code=400, detail="Refund failed")
        
        # Update payment status
        payment.status = "refunded"
        db.commit()
        
        logger.info(f"Payment refunded: {payment.id}")
        
        return {
            "id": str(payment.id),
            "refund_id": stripe_result.get("refund_id"),
            "amount_refunded": stripe_result.get("amount")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Refund error: {str(e)}")
        raise HTTPException(status_code=500, detail="Refund failed")


@router.get("/payments")
async def list_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 50
):
    """List user's payments"""
    payments = db.query(Payment).filter(
        Payment.user_id == current_user.id
    ).order_by(Payment.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        {
            "id": str(p.id),
            "amount": p.amount,
            "status": p.status,
            "method": p.payment_method,
            "created_at": p.created_at
        }
        for p in payments
    ]


@router.get("/invoices")
async def get_invoices(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user invoices"""
    payments = db.query(Payment).filter(
        Payment.user_id == current_user.id,
        Payment.status == "succeeded"
    ).all()
    
    return [
        {
            "id": str(p.id),
            "amount": p.amount,
            "date": p.created_at,
            "description": p.description
        }
        for p in payments
    ]


# ===================== Pricing =====================

@router.get("/plans")
async def get_pricing_plans():
    """Get available pricing plans"""
    return {
        "plans": [
            {
                "name": "Free",
                "price": 0,
                "stripe_price_id": None,
                "features": [
                    "Basic code generation",
                    "1 project",
                    "Community support"
                ]
            },
            {
                "name": "Pro",
                "price": 29,
                "stripe_price_id": "price_pro_monthly",  # Replace with actual Stripe price ID
                "billing_period": "month",
                "features": [
                    "Advanced code generation",
                    "Unlimited projects",
                    "Priority support",
                    "Custom domains",
                    "Team collaboration"
                ]
            },
            {
                "name": "Enterprise",
                "price": "custom",
                "stripe_price_id": "price_enterprise_custom",  # Replace with actual Stripe price ID
                "features": [
                    "Everything in Pro",
                    "Dedicated support",
                    "Custom integrations",
                    "SLA guarantee",
                    "On-premise option"
                ]
            }
        ]
    }


@router.get("/payment-methods")
async def get_payment_methods(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's saved payment methods"""
    try:
        payment_service = PaymentService()
        
        result = payment_service.get_payment_methods(
            current_user.stripe_customer_id or ""
        )
        
        if not result["success"]:
            return {"payment_methods": []}
        
        return result
    
    except Exception as e:
        logger.error(f"Get payment methods error: {str(e)}")
        return {"payment_methods": []}
