"""
FASE 1 - Avatar Upload com Storage Local e S3
Arquivo: backend/app/services/file_service.py
"""

import os
import aiofiles
from pathlib import Path
from typing import Optional
from fastapi import UploadFile, HTTPException
from datetime import datetime
import uuid
import boto3
from botocore.exceptions import ClientError
import logging

logger = logging.getLogger(__name__)


class LocalStorageService:
    """Serviço de armazenamento local de arquivos"""
    
    def __init__(self, base_path: str = "storage/avatars"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    async def upload_avatar(self, file: UploadFile, user_id: str) -> dict:
        """
        Upload de avatar para armazenamento local
        
        Args:
            file: Arquivo de imagem
            user_id: ID do usuário
            
        Returns:
            dict com URL e path do arquivo
        """
        try:
            # Validar tipo de arquivo
            allowed_extensions = {"jpg", "jpeg", "png", "gif", "webp"}
            file_extension = file.filename.split(".")[-1].lower()
            
            if file_extension not in allowed_extensions:
                raise HTTPException(
                    status_code=400,
                    detail=f"Formato de arquivo não permitido. Permitidos: {allowed_extensions}"
                )
            
            # Validar tamanho (max 5MB)
            file_size = await file.seek(0, 2)
            await file.seek(0)
            
            if file_size > 5 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="Arquivo muito grande. Máximo: 5MB"
                )
            
            # Criar pasta do usuário
            user_dir = self.base_path / user_id
            user_dir.mkdir(parents=True, exist_ok=True)
            
            # Gerar nome de arquivo único
            filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = user_dir / filename
            
            # Salvar arquivo
            content = await file.read()
            async with aiofiles.open(file_path, "wb") as f:
                await f.write(content)
            
            # URL relativa
            relative_url = f"/storage/avatars/{user_id}/{filename}"
            
            logger.info(f"Avatar salvo para usuário {user_id}: {filename}")
            
            return {
                "url": relative_url,
                "path": str(file_path),
                "filename": filename,
                "size": file_size,
                "uploaded_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Erro ao upload de avatar: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao fazer upload: {str(e)}"
            )
    
    async def delete_avatar(self, user_id: str, filename: str) -> bool:
        """Deletar avatar de um usuário"""
        try:
            file_path = self.base_path / user_id / filename
            
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Avatar deletado: {file_path}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Erro ao deletar avatar: {str(e)}")
            return False


class S3StorageService:
    """Serviço de armazenamento em S3 AWS"""
    
    def __init__(
        self,
        aws_access_key: str = None,
        aws_secret_key: str = None,
        bucket_name: str = None,
        region: str = "us-east-1"
    ):
        self.aws_access_key = aws_access_key or os.getenv("AWS_ACCESS_KEY_ID")
        self.aws_secret_key = aws_secret_key or os.getenv("AWS_SECRET_ACCESS_KEY")
        self.bucket_name = bucket_name or os.getenv("AWS_S3_BUCKET")
        self.region = region
        
        if not all([self.aws_access_key, self.aws_secret_key, self.bucket_name]):
            logger.warning("Credenciais S3 incompletas")
        
        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=self.aws_access_key,
            aws_secret_access_key=self.aws_secret_key,
            region_name=self.region
        )
    
    async def upload_avatar(self, file: UploadFile, user_id: str) -> dict:
        """
        Upload de avatar para S3
        
        Args:
            file: Arquivo de imagem
            user_id: ID do usuário
            
        Returns:
            dict com URL do S3
        """
        try:
            # Validar tipo de arquivo
            allowed_extensions = {"jpg", "jpeg", "png", "gif", "webp"}
            file_extension = file.filename.split(".")[-1].lower()
            
            if file_extension not in allowed_extensions:
                raise HTTPException(
                    status_code=400,
                    detail=f"Formato de arquivo não permitido. Permitidos: {allowed_extensions}"
                )
            
            # Validar tamanho (max 5MB)
            file_size = await file.seek(0, 2)
            await file.seek(0)
            
            if file_size > 5 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="Arquivo muito grande. Máximo: 5MB"
                )
            
            # Gerar chave S3
            key = f"avatars/{user_id}/{uuid.uuid4()}.{file_extension}"
            
            # Upload para S3
            content = await file.read()
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=content,
                ContentType=file.content_type,
                ACL="public-read"  # Tornar público (ou usar signed URLs)
            )
            
            # URL pública
            url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{key}"
            
            logger.info(f"Avatar salvo em S3 para usuário {user_id}: {key}")
            
            return {
                "url": url,
                "key": key,
                "size": file_size,
                "uploaded_at": datetime.utcnow().isoformat()
            }
            
        except ClientError as e:
            logger.error(f"Erro S3: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao fazer upload em S3: {str(e)}"
            )
        except Exception as e:
            logger.error(f"Erro ao upload: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Erro ao fazer upload: {str(e)}"
            )
    
    async def delete_avatar(self, user_id: str, key: str) -> bool:
        """Deletar avatar de um usuário em S3"""
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            
            logger.info(f"Avatar deletado de S3: {key}")
            return True
            
        except ClientError as e:
            logger.error(f"Erro ao deletar de S3: {str(e)}")
            return False


class FileStorageFactory:
    """Factory para seleção de serviço de storage"""
    
    _storage_type = None
    _local_service = None
    _s3_service = None
    
    @classmethod
    def set_storage_type(cls, storage_type: str = "local"):
        """
        Define tipo de storage: 'local' ou 's3'
        
        Args:
            storage_type: Tipo de armazenamento
        """
        cls._storage_type = storage_type.lower()
    
    @classmethod
    def get_service(cls):
        """
        Retorna instância do serviço de storage apropriado
        
        Returns:
            LocalStorageService ou S3StorageService
        """
        storage_type = cls._storage_type or os.getenv("STORAGE_TYPE", "local")
        
        if storage_type == "s3":
            if not cls._s3_service:
                cls._s3_service = S3StorageService()
            return cls._s3_service
        else:
            if not cls._local_service:
                cls._local_service = LocalStorageService()
            return cls._local_service
