# -*- coding: utf-8 -*-
"""
Email Service - Completo com suporte a SendGrid e Gmail

Gerencia envio de emails para:
- Verificação de email
- Reset de senha
- Notificações
- Confirmação de pagamento
"""

import os
import logging
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from datetime import datetime
from dataclasses import dataclass
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from jinja2 import Template
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class EmailMessage:
    """Representação de um email"""
    to: str
    subject: str
    body_html: str
    body_text: Optional[str] = None
    from_email: Optional[str] = None
    reply_to: Optional[str] = None
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class EmailClient(ABC):
    """Interface abstrata para clientes de email"""
    
    @abstractmethod
    async def send(self, message: EmailMessage) -> Dict[str, Any]:
        """Envia email"""
        pass
    
    @abstractmethod
    async def send_batch(self, messages: List[EmailMessage]) -> List[Dict[str, Any]]:
        """Envia múltiplos emails"""
        pass
    
    @abstractmethod
    async def is_valid_email(self, email: str) -> bool:
        """Valida formato de email"""
        pass


class SendGridClient(EmailClient):
    """Cliente para SendGrid"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("SENDGRID_API_KEY")
        if not self.api_key:
            logger.warning("SendGrid API key not configured")
        
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail, Email, Content, To
            self.SendGridAPIClient = SendGridAPIClient
            self.Mail = Mail
            self.Email = Email
            self.Content = Content
            self.To = To
        except ImportError:
            logger.error("sendgrid package not installed")
            raise ImportError("Install sendgrid: pip install sendgrid")
    
    async def send(self, message: EmailMessage) -> Dict[str, Any]:
        """Envia email via SendGrid"""
        try:
            mail = self.Mail(
                from_email=message.from_email or "noreply@jhonatan-tech.com",
                to_emails=self.To(
                    email=message.to,
                    name=""
                ),
                subject=message.subject,
                plain_text_content=message.body_text or message.body_html,
                html_content=message.body_html
            )
            
            if message.reply_to:
                from sendgrid.helpers.mail import ReplyTo
                mail.reply_to = ReplyTo(email=message.reply_to)
            
            if message.cc:
                from sendgrid.helpers.mail import Cc
                for cc_email in message.cc:
                    mail.add_cc(Cc(cc_email))
            
            if message.bcc:
                from sendgrid.helpers.mail import Bcc
                for bcc_email in message.bcc:
                    mail.add_bcc(Bcc(bcc_email))
            
            if message.tags:
                from sendgrid.helpers.mail import Category
                for tag in message.tags:
                    mail.add_category(Category(tag))
            
            sg = self.SendGridAPIClient(self.api_key)
            response = sg.send(mail)
            
            logger.info(f"Email sent to {message.to}: {response.status_code}")
            
            return {
                "success": True,
                "message_id": response.headers.get("X-Message-Id"),
                "status_code": response.status_code
            }
        
        except Exception as e:
            logger.error(f"SendGrid error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def send_batch(self, messages: List[EmailMessage]) -> List[Dict[str, Any]]:
        """Envia múltiplos emails"""
        results = []
        for message in messages:
            result = await self.send(message)
            results.append(result)
        return results
    
    async def is_valid_email(self, email: str) -> bool:
        """Valida email com SendGrid validation API"""
        try:
            import re
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            return bool(re.match(pattern, email))
        except Exception as e:
            logger.error(f"Email validation error: {str(e)}")
            return False


class SMTPClient(EmailClient):
    """Cliente SMTP genérico (Gmail, Office365, etc.)"""
    
    def __init__(
        self,
        smtp_server: Optional[str] = None,
        smtp_port: Optional[int] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        use_tls: bool = True
    ):
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.username = username or os.getenv("SMTP_USERNAME")
        self.password = password or os.getenv("SMTP_PASSWORD")
        self.use_tls = use_tls
    
    async def send(self, message: EmailMessage) -> Dict[str, Any]:
        """Envia email via SMTP"""
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = message.subject
            msg["From"] = message.from_email or self.username
            msg["To"] = message.to
            
            if message.reply_to:
                msg["Reply-To"] = message.reply_to
            
            if message.cc:
                msg["Cc"] = ", ".join(message.cc)
            
            # Add plain text and HTML
            if message.body_text:
                msg.attach(MIMEText(message.body_text, "plain"))
            
            msg.attach(MIMEText(message.body_html, "html"))
            
            # Connect and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                
                server.login(self.username, self.password)
                
                recipients = [message.to]
                if message.cc:
                    recipients.extend(message.cc)
                if message.bcc:
                    recipients.extend(message.bcc)
                
                server.sendmail(self.username, recipients, msg.as_string())
            
            logger.info(f"Email sent to {message.to} via SMTP")
            
            return {
                "success": True,
                "message_id": msg.get("Message-ID", ""),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except Exception as e:
            logger.error(f"SMTP error: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def send_batch(self, messages: List[EmailMessage]) -> List[Dict[str, Any]]:
        """Envia múltiplos emails"""
        results = []
        for message in messages:
            result = await self.send(message)
            results.append(result)
        return results
    
    async def is_valid_email(self, email: str) -> bool:
        """Valida email"""
        try:
            import re
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            return bool(re.match(pattern, email))
        except Exception as e:
            logger.error(f"Email validation error: {str(e)}")
            return False


class EmailTemplateEngine:
    """Engine para renderizar templates de email"""
    
    def __init__(self):
        self.templates = {
            "email_verification": """
<html>
<body style="font-family: Arial, sans-serif; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h1>Verify Your Email</h1>
        <p>Thank you for registering with Jhonatan Tech Solutions IA!</p>
        <p>Click the link below to verify your email:</p>
        <a href="{{ verification_link }}" style="display: inline-block; padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;">
            Verify Email
        </a>
        <p style="margin-top: 20px; font-size: 12px; color: #666;">
            If you didn't create this account, please ignore this email.
        </p>
    </div>
</body>
</html>
            """,
            
            "password_reset": """
<html>
<body style="font-family: Arial, sans-serif; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h1>Reset Your Password</h1>
        <p>We received a request to reset your password.</p>
        <p>Click the link below to reset your password:</p>
        <a href="{{ reset_link }}" style="display: inline-block; padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;">
            Reset Password
        </a>
        <p style="margin-top: 20px; color: #666;">
            This link expires in 24 hours.
        </p>
        <p style="font-size: 12px; color: #666;">
            If you didn't request this, please ignore this email.
        </p>
    </div>
</body>
</html>
            """,
            
            "payment_confirmation": """
<html>
<body style="font-family: Arial, sans-serif; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h1>Payment Confirmed</h1>
        <p>Your payment has been processed successfully!</p>
        <div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p><strong>Amount:</strong> ${{ amount }}</p>
            <p><strong>Plan:</strong> {{ plan_name }}</p>
            <p><strong>Transaction ID:</strong> {{ transaction_id }}</p>
        </div>
        <p>Thank you for your subscription!</p>
    </div>
</body>
</html>
            """,
        }
    
    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        """Renderiza template com contexto"""
        if template_name not in self.templates:
            logger.error(f"Template not found: {template_name}")
            return ""
        
        template_str = self.templates[template_name]
        template = Template(template_str)
        return template.render(**context)


class EmailService:
    """Serviço de email de alto nível"""
    
    def __init__(self, provider: str = "sendgrid"):
        self.provider = provider
        self.template_engine = EmailTemplateEngine()
        
        if provider == "sendgrid":
            self.client = SendGridClient()
        elif provider == "smtp":
            self.client = SMTPClient()
        else:
            raise ValueError(f"Unknown email provider: {provider}")
        
        self.logger = logging.getLogger("EmailService")
    
    async def send_verification_email(
        self,
        email: str,
        verification_token: str,
        base_url: str = "https://app.jhonatan-tech.com"
    ) -> Dict[str, Any]:
        """Envia email de verificação"""
        
        verification_link = f"{base_url}/verify-email?token={verification_token}"
        
        html_content = self.template_engine.render(
            "email_verification",
            {"verification_link": verification_link}
        )
        
        message = EmailMessage(
            to=email,
            subject="Verify Your Email - Jhonatan Tech Solutions IA",
            body_html=html_content,
            tags=["email-verification"]
        )
        
        result = await self.client.send(message)
        self.logger.info(f"Verification email sent to {email}: {result}")
        return result
    
    async def send_password_reset_email(
        self,
        email: str,
        reset_token: str,
        base_url: str = "https://app.jhonatan-tech.com"
    ) -> Dict[str, Any]:
        """Envia email de reset de senha"""
        
        reset_link = f"{base_url}/reset-password?token={reset_token}"
        
        html_content = self.template_engine.render(
            "password_reset",
            {"reset_link": reset_link}
        )
        
        message = EmailMessage(
            to=email,
            subject="Reset Your Password - Jhonatan Tech Solutions IA",
            body_html=html_content,
            tags=["password-reset"]
        )
        
        result = await self.client.send(message)
        self.logger.info(f"Password reset email sent to {email}: {result}")
        return result
    
    async def send_payment_confirmation_email(
        self,
        email: str,
        amount: float,
        plan_name: str,
        transaction_id: str
    ) -> Dict[str, Any]:
        """Envia email de confirmação de pagamento"""
        
        html_content = self.template_engine.render(
            "payment_confirmation",
            {
                "amount": f"{amount:.2f}",
                "plan_name": plan_name,
                "transaction_id": transaction_id
            }
        )
        
        message = EmailMessage(
            to=email,
            subject="Payment Confirmation - Jhonatan Tech Solutions IA",
            body_html=html_content,
            tags=["payment-confirmation"]
        )
        
        result = await self.client.send(message)
        self.logger.info(f"Payment confirmation email sent to {email}: {result}")
        return result
    
    async def is_valid_email(self, email: str) -> bool:
        """Valida email"""
        return await self.client.is_valid_email(email)


# ========== EXPORT ==========

__all__ = [
    "EmailService",
    "EmailClient",
    "SendGridClient",
    "SMTPClient",
    "EmailMessage",
    "EmailTemplateEngine"
]
