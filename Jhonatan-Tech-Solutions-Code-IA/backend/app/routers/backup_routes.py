"""
FASE 1 - Routers para Backup e Restore
Arquivo: backend/app/routers/backup_routes.py
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
import logging

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user_auth import User
from backend.app.services.backup_service import BackupService
from backend.app.utils.decorators import require_role

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/backup", tags=["Backup & Restore"])

# Instância do serviço de backup
backup_service = BackupService()


@router.post("/create")
async def create_backup(
    backup_name: str = Query(None, description="Nome customizado do backup"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Criar backup manual do banco de dados
    
    **Requer role:** admin
    
    - **backup_name**: Nome customizado (opcional)
    
    Returns:
        - backup_name: Nome do backup criado
        - file: Caminho do arquivo
        - size: Tamanho do arquivo
        - created_at: Data/hora de criação
    """
    # Verificar se usuário é admin
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem criar backups"
        )
    
    try:
        result = backup_service.create_backup(backup_name)
        
        if result.get("success"):
            return {
                "success": True,
                "message": "Backup criado com sucesso",
                "data": result
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Erro ao criar backup")
            )
            
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"Erro ao criar backup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao criar backup"
        )


@router.get("/list")
async def list_backups(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Listar todos os backups disponíveis
    
    **Requer role:** admin
    
    Returns:
        Lista de backups com informações:
        - name: Nome do backup
        - file: Caminho do arquivo
        - size: Tamanho
        - created_at: Data/hora
        - is_recent: Se foi criado nos últimos 7 dias
    """
    # Verificar se usuário é admin
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem listar backups"
        )
    
    try:
        backups = backup_service.list_backups()
        
        return {
            "success": True,
            "total": len(backups),
            "backups": backups
        }
        
    except Exception as e:
        logger.error(f"Erro ao listar backups: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao listar backups"
        )


@router.post("/restore/{backup_name}")
async def restore_backup(
    backup_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Restaurar banco de dados a partir de um backup
    
    **AVISO:** Esta operação sobrescreverá o banco de dados atual!
    **Requer role:** admin
    
    Args:
        backup_name: Nome do backup (sem extensão)
        
    Returns:
        - message: Mensagem de sucesso
        - restored_at: Data/hora da restauração
    """
    # Verificar se usuário é admin
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem restaurar backups"
        )
    
    try:
        # Encontrar arquivo de backup
        import os
        from pathlib import Path
        
        backup_dir = Path("backups")
        backup_file = backup_dir / f"{backup_name}.zip"
        
        if not backup_file.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Backup não encontrado: {backup_name}"
            )
        
        # Restaurar backup
        result = backup_service.restore_backup(str(backup_file))
        
        if result.get("success"):
            logger.info(f"Backup restaurado por {current_user.username}: {backup_name}")
            
            return {
                "success": True,
                "message": result.get("message"),
                "data": result
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Erro ao restaurar backup")
            )
            
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"Erro ao restaurar backup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao restaurar backup"
        )


@router.delete("/delete/{backup_name}")
async def delete_backup(
    backup_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deletar um backup específico
    
    **Requer role:** admin
    
    Args:
        backup_name: Nome do backup (sem extensão)
        
    Returns:
        - message: Mensagem de sucesso
    """
    # Verificar se usuário é admin
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem deletar backups"
        )
    
    try:
        from pathlib import Path
        
        backup_dir = Path("backups")
        backup_file = backup_dir / f"{backup_name}.zip"
        
        result = backup_service.delete_backup(str(backup_file))
        
        if result.get("success"):
            logger.info(f"Backup deletado por {current_user.username}: {backup_name}")
            
            return {
                "success": True,
                "message": result.get("message")
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=result.get("error", "Erro ao deletar backup")
            )
            
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"Erro ao deletar backup: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao deletar backup"
        )


@router.post("/cleanup")
async def cleanup_old_backups(
    days: int = Query(30, ge=1, description="Manter backups dos últimos X dias"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Remover backups mais antigos que X dias
    
    **Requer role:** admin
    
    Args:
        days: Número de dias para manter (padrão: 30)
        
    Returns:
        - message: Resultado da limpeza
        - deleted_count: Número de backups removidos
    """
    # Verificar se usuário é admin
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem fazer limpeza de backups"
        )
    
    try:
        result = backup_service.cleanup_old_backups(days)
        
        if result.get("success"):
            logger.info(f"Limpeza de backups executada por {current_user.username}: {result.get('deleted_count')} deletados")
            
            return {
                "success": True,
                "message": result.get("message"),
                "deleted_count": result.get("deleted_count")
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error")
            )
            
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"Erro ao limpar backups: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao limpar backups"
        )


@router.get("/health")
async def backup_health():
    """
    Verificar status do sistema de backup
    
    Returns:
        - status: Status do backup system
        - last_backup: Informações do último backup
        - total_backups: Total de backups disponíveis
    """
    try:
        backups = backup_service.list_backups()
        
        last_backup = backups[0] if backups else None
        
        return {
            "status": "healthy",
            "backup_system": "operational",
            "total_backups": len(backups),
            "last_backup": last_backup,
            "auto_backup_enabled": True,
            "auto_backup_interval": "24 hours"
        }
        
    except Exception as e:
        logger.error(f"Erro ao verificar saúde do backup: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }
