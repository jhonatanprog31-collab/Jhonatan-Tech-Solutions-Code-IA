"""
FASE 1 - Routers para Avatar Upload
Arquivo: backend/app/routers/avatar_routes.py
"""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
import logging

from backend.app.core.database import get_db
from backend.app.core.security import get_current_user
from backend.app.models.user_auth import User
from backend.app.services.file_service import FileStorageFactory
from backend.app.schemas.user import UserResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/avatar", tags=["Avatar"])


@router.post("/upload", response_model=dict)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload de avatar do usuário
    
    - **file**: Imagem do avatar (jpg, png, gif, webp - max 5MB)
    
    Returns:
        - url: URL de acesso ao avatar
        - filename: Nome do arquivo
        - size: Tamanho em bytes
    """
    try:
        storage_service = FileStorageFactory.get_service()
        result = await storage_service.upload_avatar(file, current_user.id)
        
        # Salvar URL no banco de dados
        current_user.avatar_url = result["url"]
        db.commit()
        
        return {
            "success": True,
            "message": "Avatar enviado com sucesso",
            "data": result
        }
        
    except HTTPException as e:
        logger.error(f"Erro ao fazer upload de avatar: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Erro inesperado: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao fazer upload do avatar"
        )


@router.delete("/delete")
async def delete_avatar(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deletar avatar do usuário
    """
    try:
        if not current_user.avatar_url:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuário não possui avatar"
            )
        
        # Extrair filename da URL
        filename = current_user.avatar_url.split("/")[-1]
        
        storage_service = FileStorageFactory.get_service()
        deleted = await storage_service.delete_avatar(current_user.id, filename)
        
        if deleted:
            current_user.avatar_url = None
            db.commit()
            
            return {
                "success": True,
                "message": "Avatar deletado com sucesso"
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao deletar avatar"
            )
            
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"Erro ao deletar avatar: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao deletar avatar"
        )


@router.get("/profile")
async def get_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Retorna perfil do usuário incluindo avatar
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "avatar_url": current_user.avatar_url,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at
    }


@router.put("/profile")
async def update_profile(
    full_name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualizar informações do perfil
    """
    try:
        if full_name:
            current_user.full_name = full_name
        
        db.commit()
        
        return {
            "success": True,
            "message": "Perfil atualizado com sucesso",
            "data": {
                "id": current_user.id,
                "username": current_user.username,
                "email": current_user.email,
                "full_name": current_user.full_name,
                "avatar_url": current_user.avatar_url
            }
        }
        
    except Exception as e:
        logger.error(f"Erro ao atualizar perfil: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao atualizar perfil"
        )
