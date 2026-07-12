# -*- coding: utf-8 -*-
"""
FASES 3-12: Models for IDE, Projects, Deployment, etc
"""

from sqlalchemy import Column, String, DateTime, Boolean, Integer, Enum, Text, ForeignKey, Float, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum
from app.core.database import Base


# ===================== FASE 3: IDE Online =====================

class FileType(str, enum.Enum):
    """File types in IDE"""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JSON = "json"
    YAML = "yaml"
    MARKDOWN = "markdown"
    HTML = "html"
    CSS = "css"
    SQL = "sql"
    DOCKERFILE = "dockerfile"
    OTHER = "other"


class Project(Base):
    """Project model"""
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    language = Column(String(50))
    framework = Column(String(100))
    
    is_public = Column(Boolean, default=False)
    is_template = Column(Boolean, default=False)
    
    git_repo_url = Column(String(500))
    git_branch = Column(String(100), default="main")
    
    project_metadata = Column(JSONB, default={})
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", back_populates="projects")
    files = relationship("ProjectFile", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    code_generations = relationship("CodeGeneration", back_populates="project", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Project {self.name}>"


class ProjectFile(Base):
    """Files in a project"""
    __tablename__ = "project_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    
    path = Column(String(500), nullable=False)
    name = Column(String(255), nullable=False)
    file_type = Column(Enum(FileType), default=FileType.OTHER)
    
    content = Column(Text)
    size = Column(Integer)
    
    is_directory = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    project = relationship("Project", back_populates="files")
    
    def __repr__(self):
        return f"<ProjectFile {self.path}>"


# ===================== FASE 4: Environment Execution =====================

class Container(Base):
    """Docker container for project execution"""
    __tablename__ = "containers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    
    container_id = Column(String(255), unique=True)
    image_name = Column(String(255))
    status = Column(String(50))  # running, stopped, error
    
    cpu_limit = Column(Float)  # cores
    memory_limit = Column(Float)  # MB
    disk_limit = Column(Float)  # MB
    
    ports = Column(ARRAY(String))
    environment_vars = Column(JSON, default={})
    
    logs = Column(Text)
    error_message = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True))
    stopped_at = Column(DateTime(timezone=True))
    
    project = relationship("Project")
    
    def __repr__(self):
        return f"<Container {self.container_id}>"


class DeploymentConfig(Base):
    """Deployment configuration"""
    __tablename__ = "deployment_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    
    platform = Column(String(50))  # aws, azure, gcp, heroku, vercel
    region = Column(String(100))
    
    environment = Column(String(50))  # dev, staging, production
    
    config = Column(JSON)
    secrets = Column(JSON)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    project = relationship("Project")


# ===================== FASE 5: Documentation =====================

class Documentation(Base):
    """Project documentation"""
    __tablename__ = "documentation"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    
    title = Column(String(255))
    content = Column(Text)
    markdown_content = Column(Text)
    
    doc_type = Column(String(50))  # readme, api, architecture, user_guide
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    project = relationship("Project")


# ===================== FASE 8: Project Management =====================

class TaskStatus(str, enum.Enum):
    """Task status"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"


class Task(Base):
    """Project tasks"""
    __tablename__ = "tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"))
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO)
    priority = Column(Integer, default=0)  # 0=low, 1=medium, 2=high
    
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    due_date = Column(DateTime(timezone=True))
    
    project = relationship("Project", back_populates="tasks")
    creator = relationship("User", foreign_keys=[user_id])
    assignee = relationship("User", foreign_keys=[assigned_to])


class Sprint(Base):
    """Sprint for agile management"""
    __tablename__ = "sprints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    
    name = Column(String(255))
    description = Column(Text)
    
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    
    goals = Column(ARRAY(String))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    project = relationship("Project")


# ===================== FASE 9: Marketplace =====================

class Template(Base):
    """Project templates in marketplace"""
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    name = Column(String(255), nullable=False)
    description = Column(Text)
    preview_image = Column(String(500))
    
    language = Column(String(50))
    framework = Column(String(100))
    category = Column(String(100))  # api, web, mobile, etc
    
    source_code_url = Column(String(500))
    documentation_url = Column(String(500))
    
    downloads = Column(Integer, default=0)
    rating = Column(Float, default=0.0)
    
    is_public = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    creator = relationship("User")


class Plugin(Base):
    """Marketplace plugins"""
    __tablename__ = "plugins"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    developer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    name = Column(String(255))
    description = Column(Text)
    
    version = Column(String(50))
    install_url = Column(String(500))
    
    category = Column(String(100))
    
    rating = Column(Float, default=0.0)
    downloads = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    developer = relationship("User")


# ===================== FASE 11: Multi-Tenant =====================

class Organization(Base):
    """Organization for multi-tenant"""
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True)
    
    logo_url = Column(String(500))
    website = Column(String(500))
    
    subscription_plan = Column(String(50))  # free, pro, enterprise
    subscription_status = Column(String(50))  # active, inactive, trial
    
    storage_limit = Column(Float)  # GB
    storage_used = Column(Float, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    owner = relationship("User")


class Subscription(Base):
    """User subscription"""
    __tablename__ = "subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    plan = Column(String(50))  # free, pro, enterprise
    status = Column(String(50))  # active, canceled, past_due
    
    stripe_subscription_id = Column(String(255))
    
    start_date = Column(DateTime(timezone=True), server_default=func.now())
    end_date = Column(DateTime(timezone=True))
    renewal_date = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User")


class Payment(Base):
    """Payment records"""
    __tablename__ = "payments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    amount = Column(Float)
    currency = Column(String(10), default="USD")
    status = Column(String(50))  # pending, completed, failed
    
    payment_method = Column(String(50))  # card, pix, boleto
    
    stripe_payment_id = Column(String(255))
    
    description = Column(String(255))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User")


# ===================== FASE 12: Monitoring =====================

class Metrics(Base):
    """System metrics"""
    __tablename__ = "metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    cpu_usage = Column(Float)
    memory_usage = Column(Float)
    disk_usage = Column(Float)
    
    request_count = Column(Integer)
    error_count = Column(Integer)
    response_time = Column(Float)  # ms
    
    project = relationship("Project")


class Alert(Base):
    """System alerts"""
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    
    title = Column(String(255))
    message = Column(Text)
    
    alert_type = Column(String(50))  # error, warning, info
    severity = Column(String(50))  # low, medium, high, critical
    
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User")
