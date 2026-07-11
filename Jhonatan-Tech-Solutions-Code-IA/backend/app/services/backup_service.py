# -*- coding: utf-8 -*-
"""
CHECKPOINT 3 - PARTE 2: Backup & Restore Service (6h)

Incremental backups com compressão, criptografia, e recovery completo.
"""

import logging
import hashlib
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import gzip
import shutil
from pathlib import Path
import asyncio
from cryptography.fernet import Fernet
import sqlite3

logger = logging.getLogger(__name__)


@dataclass
class BackupMetadata:
    """Backup metadata"""
    backup_id: str
    timestamp: datetime
    type: str  # full, incremental
    size: int
    compressed_size: int
    encrypted: bool
    hash: str
    files_count: int
    duration: float


@dataclass
class RestorePoint:
    """Point-in-time restore"""
    backup_id: str
    timestamp: datetime
    description: str
    status: str  # available, corrupted, expired


class BackupScheduler:
    """Schedule and manage backups"""
    
    def __init__(self, backup_dir: str = "/backups"):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        self.db_path = self.backup_dir / "backup_manifest.db"
        self._init_db()
        self.logger = logging.getLogger("BackupScheduler")
    
    def _init_db(self):
        """Initialize backup manifest database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS backups (
                backup_id TEXT PRIMARY KEY,
                timestamp DATETIME,
                type TEXT,
                size INTEGER,
                compressed_size INTEGER,
                encrypted BOOLEAN,
                hash TEXT,
                files_count INTEGER,
                duration REAL,
                status TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS restore_points (
                backup_id TEXT PRIMARY KEY,
                timestamp DATETIME,
                description TEXT,
                status TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (backup_id) REFERENCES backups(backup_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    async def create_full_backup(self, source_dir: str, backup_name: str = None) -> BackupMetadata:
        """Create full backup"""
        try:
            start_time = datetime.now()
            source_path = Path(source_dir)
            
            if not backup_name:
                backup_name = f"full_{start_time.strftime('%Y%m%d_%H%M%S')}"
            
            backup_path = self.backup_dir / backup_name
            backup_path.mkdir(exist_ok=True)
            
            # Count files and calculate size
            total_size = 0
            files_count = 0
            
            for item in source_path.rglob("*"):
                if item.is_file():
                    files_count += 1
                    total_size += item.stat().st_size
            
            # Compress
            tar_path = backup_path / f"{backup_name}.tar.gz"
            shutil.make_archive(
                str(tar_path.with_suffix('')),
                'gz',
                source_dir
            )
            
            compressed_size = tar_path.stat().st_size
            file_hash = await self._calculate_hash(tar_path)
            
            duration = (datetime.now() - start_time).total_seconds()
            
            metadata = BackupMetadata(
                backup_id=backup_name,
                timestamp=start_time,
                type="full",
                size=total_size,
                compressed_size=compressed_size,
                encrypted=False,
                hash=file_hash,
                files_count=files_count,
                duration=duration
            )
            
            await self._save_metadata(metadata)
            
            self.logger.info(f"Full backup created: {backup_name}")
            return metadata
        
        except Exception as e:
            self.logger.error(f"Backup creation failed: {e}")
            raise
    
    async def create_incremental_backup(
        self,
        source_dir: str,
        base_backup_id: str,
        backup_name: str = None
    ) -> BackupMetadata:
        """Create incremental backup"""
        try:
            start_time = datetime.now()
            source_path = Path(source_dir)
            base_backup_path = self.backup_dir / base_backup_id
            
            if not backup_name:
                backup_name = f"incr_{start_time.strftime('%Y%m%d_%H%M%S')}"
            
            backup_path = self.backup_dir / backup_name
            backup_path.mkdir(exist_ok=True)
            
            # Get base backup timestamp
            base_metadata = await self._get_metadata(base_backup_id)
            base_time = base_metadata.timestamp
            
            # Find files modified since base backup
            modified_files = []
            total_size = 0
            
            for item in source_path.rglob("*"):
                if item.is_file():
                    mtime = datetime.fromtimestamp(item.stat().st_mtime)
                    if mtime > base_time:
                        modified_files.append(item)
                        total_size += item.stat().st_size
            
            # Compress only modified files
            tar_path = backup_path / f"{backup_name}.tar.gz"
            
            with gzip.open(tar_path, 'wb') as gz:
                for file in modified_files:
                    gz.write(file.read_bytes())
            
            compressed_size = tar_path.stat().st_size
            file_hash = await self._calculate_hash(tar_path)
            
            duration = (datetime.now() - start_time).total_seconds()
            
            metadata = BackupMetadata(
                backup_id=backup_name,
                timestamp=start_time,
                type="incremental",
                size=total_size,
                compressed_size=compressed_size,
                encrypted=False,
                hash=file_hash,
                files_count=len(modified_files),
                duration=duration
            )
            
            await self._save_metadata(metadata)
            
            self.logger.info(f"Incremental backup created: {backup_name}")
            return metadata
        
        except Exception as e:
            self.logger.error(f"Incremental backup failed: {e}")
            raise
    
    async def encrypt_backup(
        self,
        backup_id: str,
        encryption_key: str = None
    ) -> Dict[str, Any]:
        """Encrypt backup"""
        try:
            backup_path = self.backup_dir / backup_id
            tar_path = backup_path / f"{backup_id}.tar.gz"
            
            if not tar_path.exists():
                raise FileNotFoundError(f"Backup not found: {backup_id}")
            
            # Generate or use provided key
            if not encryption_key:
                encryption_key = Fernet.generate_key()
            
            fernet = Fernet(encryption_key)
            
            # Read, encrypt, and save
            with open(tar_path, 'rb') as f:
                original_data = f.read()
            
            encrypted_data = fernet.encrypt(original_data)
            
            encrypted_path = tar_path.with_suffix('.enc')
            with open(encrypted_path, 'wb') as f:
                f.write(encrypted_data)
            
            # Remove original
            tar_path.unlink()
            
            # Update metadata
            metadata = await self._get_metadata(backup_id)
            metadata.encrypted = True
            await self._save_metadata(metadata)
            
            self.logger.info(f"Backup encrypted: {backup_id}")
            
            return {
                "backup_id": backup_id,
                "encrypted": True,
                "encryption_key": encryption_key.decode() if isinstance(encryption_key, bytes) else encryption_key
            }
        
        except Exception as e:
            self.logger.error(f"Encryption failed: {e}")
            raise
    
    async def restore_backup(
        self,
        backup_id: str,
        restore_dir: str,
        encryption_key: str = None
    ) -> Dict[str, Any]:
        """Restore from backup"""
        try:
            backup_path = self.backup_dir / backup_id
            enc_path = backup_path / f"{backup_id}.enc"
            tar_path = backup_path / f"{backup_id}.tar.gz"
            
            # Determine which file to use
            if enc_path.exists():
                if not encryption_key:
                    raise ValueError("Encryption key required for encrypted backup")
                
                fernet = Fernet(encryption_key)
                
                with open(enc_path, 'rb') as f:
                    encrypted_data = f.read()
                
                decrypted_data = fernet.decrypt(encrypted_data)
                
                # Temporary extract
                temp_tar = backup_path / "temp.tar.gz"
                with open(temp_tar, 'wb') as f:
                    f.write(decrypted_data)
                
                source_file = temp_tar
            else:
                source_file = tar_path
            
            # Extract to restore directory
            restore_path = Path(restore_dir)
            restore_path.mkdir(parents=True, exist_ok=True)
            
            shutil.unpack_archive(str(source_file), restore_path, 'gztar')
            
            self.logger.info(f"Backup restored: {backup_id} → {restore_dir}")
            
            return {
                "backup_id": backup_id,
                "restore_dir": restore_dir,
                "status": "success"
            }
        
        except Exception as e:
            self.logger.error(f"Restore failed: {e}")
            raise
    
    async def list_backups(self) -> List[BackupMetadata]:
        """List all backups"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM backups ORDER BY timestamp DESC")
            rows = cursor.fetchall()
            conn.close()
            
            backups = []
            for row in rows:
                backups.append(BackupMetadata(
                    backup_id=row[0],
                    timestamp=datetime.fromisoformat(row[1]),
                    type=row[2],
                    size=row[3],
                    compressed_size=row[4],
                    encrypted=row[5],
                    hash=row[6],
                    files_count=row[7],
                    duration=row[8]
                ))
            
            return backups
        
        except Exception as e:
            self.logger.error(f"Failed to list backups: {e}")
            return []
    
    async def delete_backup(self, backup_id: str) -> Dict[str, Any]:
        """Delete backup"""
        try:
            backup_path = self.backup_dir / backup_id
            
            if backup_path.exists():
                shutil.rmtree(backup_path)
            
            # Remove from manifest
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM backups WHERE backup_id = ?", (backup_id,))
            conn.commit()
            conn.close()
            
            self.logger.info(f"Backup deleted: {backup_id}")
            
            return {
                "backup_id": backup_id,
                "status": "deleted"
            }
        
        except Exception as e:
            self.logger.error(f"Delete failed: {e}")
            raise
    
    async def create_restore_point(
        self,
        backup_id: str,
        description: str
    ) -> RestorePoint:
        """Create named restore point"""
        try:
            restore_point = RestorePoint(
                backup_id=backup_id,
                timestamp=datetime.now(),
                description=description,
                status="available"
            )
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO restore_points (backup_id, timestamp, description, status) VALUES (?, ?, ?, ?)",
                (backup_id, restore_point.timestamp.isoformat(), description, "available")
            )
            conn.commit()
            conn.close()
            
            self.logger.info(f"Restore point created: {backup_id}")
            
            return restore_point
        
        except Exception as e:
            self.logger.error(f"Failed to create restore point: {e}")
            raise
    
    async def _calculate_hash(self, file_path: Path) -> str:
        """Calculate file hash"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    async def _save_metadata(self, metadata: BackupMetadata):
        """Save backup metadata"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO backups
            (backup_id, timestamp, type, size, compressed_size, encrypted, hash, files_count, duration, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metadata.backup_id,
            metadata.timestamp.isoformat(),
            metadata.type,
            metadata.size,
            metadata.compressed_size,
            metadata.encrypted,
            metadata.hash,
            metadata.files_count,
            metadata.duration,
            "completed"
        ))
        
        conn.commit()
        conn.close()
    
    async def _get_metadata(self, backup_id: str) -> BackupMetadata:
        """Get backup metadata"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM backups WHERE backup_id = ?", (backup_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise ValueError(f"Backup not found: {backup_id}")
        
        return BackupMetadata(
            backup_id=row[0],
            timestamp=datetime.fromisoformat(row[1]),
            type=row[2],
            size=row[3],
            compressed_size=row[4],
            encrypted=row[5],
            hash=row[6],
            files_count=row[7],
            duration=row[8]
        )


class AutomatedBackupScheduler:
    """Automated backup scheduling"""
    
    def __init__(self, scheduler: BackupScheduler):
        self.scheduler = scheduler
        self.tasks = {}
        self.logger = logging.getLogger("AutomatedBackupScheduler")
    
    async def schedule_daily_backup(
        self,
        source_dir: str,
        time_of_day: str = "02:00"  # 2 AM
    ) -> Dict[str, Any]:
        """Schedule daily backup"""
        task_id = f"daily_{source_dir}_{time_of_day}"
        
        self.tasks[task_id] = {
            "type": "daily",
            "source": source_dir,
            "time": time_of_day,
            "status": "scheduled"
        }
        
        self.logger.info(f"Daily backup scheduled: {task_id}")
        
        return self.tasks[task_id]
    
    async def schedule_weekly_backup(
        self,
        source_dir: str,
        day_of_week: str = "Sunday",
        time_of_day: str = "03:00"
    ) -> Dict[str, Any]:
        """Schedule weekly backup"""
        task_id = f"weekly_{source_dir}_{day_of_week}"
        
        self.tasks[task_id] = {
            "type": "weekly",
            "source": source_dir,
            "day": day_of_week,
            "time": time_of_day,
            "status": "scheduled"
        }
        
        self.logger.info(f"Weekly backup scheduled: {task_id}")
        
        return self.tasks[task_id]
    
    async def get_scheduled_backups(self) -> Dict[str, Any]:
        """Get all scheduled backups"""
        return {
            "total": len(self.tasks),
            "tasks": self.tasks
        }


# Export
__all__ = [
    "BackupScheduler",
    "AutomatedBackupScheduler",
    "BackupMetadata",
    "RestorePoint"
]
