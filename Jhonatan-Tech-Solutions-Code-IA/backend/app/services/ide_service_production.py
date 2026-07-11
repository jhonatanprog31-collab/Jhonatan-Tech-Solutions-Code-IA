# -*- coding: utf-8 -*-
"""
CHECKPOINT 3 - PARTE 1: IDE Service Completo (12h)

IDE Online funcional com editor, file operations, formatting, linting, debugging.
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import asyncio
import json
import tempfile
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class FileOperation:
    """File operation result"""
    path: str
    operation: str  # create, read, write, delete, list
    status: str  # success, error
    content: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = None


@dataclass
class FormatResult:
    """Code formatting result"""
    original: str
    formatted: str
    formatter: str
    lines_changed: int
    status: str


@dataclass
class LintResult:
    """Linting result"""
    file: str
    issues: List[Dict[str, Any]]
    total_issues: int
    warnings: int
    errors: int


class IDEFileManager:
    """Manages file operations in IDE"""
    
    def __init__(self, workspace_dir: str = "/tmp/ide-workspace"):
        self.workspace_dir = Path(workspace_dir)
        self.workspace_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger("IDEFileManager")
    
    async def create_file(self, path: str, content: str) -> FileOperation:
        """Create new file"""
        try:
            full_path = self.workspace_dir / path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content)
            
            self.logger.info(f"File created: {path}")
            return FileOperation(
                path=path,
                operation="create",
                status="success",
                content=content,
                timestamp=datetime.now()
            )
        except Exception as e:
            self.logger.error(f"Failed to create file: {e}")
            return FileOperation(
                path=path,
                operation="create",
                status="error",
                error=str(e),
                timestamp=datetime.now()
            )
    
    async def read_file(self, path: str) -> FileOperation:
        """Read file content"""
        try:
            full_path = self.workspace_dir / path
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {path}")
            
            content = full_path.read_text()
            self.logger.info(f"File read: {path}")
            
            return FileOperation(
                path=path,
                operation="read",
                status="success",
                content=content,
                timestamp=datetime.now()
            )
        except Exception as e:
            self.logger.error(f"Failed to read file: {e}")
            return FileOperation(
                path=path,
                operation="read",
                status="error",
                error=str(e),
                timestamp=datetime.now()
            )
    
    async def write_file(self, path: str, content: str) -> FileOperation:
        """Write/update file content"""
        try:
            full_path = self.workspace_dir / path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content)
            
            self.logger.info(f"File written: {path}")
            return FileOperation(
                path=path,
                operation="write",
                status="success",
                content=content,
                timestamp=datetime.now()
            )
        except Exception as e:
            self.logger.error(f"Failed to write file: {e}")
            return FileOperation(
                path=path,
                operation="write",
                status="error",
                error=str(e),
                timestamp=datetime.now()
            )
    
    async def delete_file(self, path: str) -> FileOperation:
        """Delete file"""
        try:
            full_path = self.workspace_dir / path
            if not full_path.exists():
                raise FileNotFoundError(f"File not found: {path}")
            
            full_path.unlink()
            self.logger.info(f"File deleted: {path}")
            
            return FileOperation(
                path=path,
                operation="delete",
                status="success",
                timestamp=datetime.now()
            )
        except Exception as e:
            self.logger.error(f"Failed to delete file: {e}")
            return FileOperation(
                path=path,
                operation="delete",
                status="error",
                error=str(e),
                timestamp=datetime.now()
            )
    
    async def list_files(self, path: str = "") -> Dict[str, Any]:
        """List files in directory"""
        try:
            full_path = self.workspace_dir / path if path else self.workspace_dir
            
            items = []
            for item in full_path.iterdir():
                items.append({
                    "name": item.name,
                    "type": "dir" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else 0,
                    "modified": item.stat().st_mtime
                })
            
            return {
                "path": path,
                "items": items,
                "count": len(items),
                "status": "success"
            }
        except Exception as e:
            self.logger.error(f"Failed to list files: {e}")
            return {
                "path": path,
                "items": [],
                "error": str(e),
                "status": "error"
            }


class CodeFormatter:
    """Formats code using language-specific tools"""
    
    def __init__(self):
        self.logger = logging.getLogger("CodeFormatter")
    
    async def format_python(self, code: str) -> FormatResult:
        """Format Python code with Black"""
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Run Black formatter
            result = subprocess.run(
                ["black", temp_file, "--quiet"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            formatted = Path(temp_file).read_text()
            Path(temp_file).unlink()
            
            return FormatResult(
                original=code,
                formatted=formatted,
                formatter="black",
                lines_changed=len(formatted.split('\n')) - len(code.split('\n')),
                status="success" if result.returncode == 0 else "warning"
            )
        except Exception as e:
            self.logger.error(f"Python formatting error: {e}")
            return FormatResult(
                original=code,
                formatted=code,
                formatter="black",
                lines_changed=0,
                status="error"
            )
    
    async def format_javascript(self, code: str) -> FormatResult:
        """Format JavaScript code with Prettier"""
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Run Prettier formatter
            result = subprocess.run(
                ["prettier", "--write", temp_file],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            formatted = Path(temp_file).read_text()
            Path(temp_file).unlink()
            
            return FormatResult(
                original=code,
                formatted=formatted,
                formatter="prettier",
                lines_changed=len(formatted.split('\n')) - len(code.split('\n')),
                status="success"
            )
        except Exception as e:
            self.logger.error(f"JavaScript formatting error: {e}")
            return FormatResult(
                original=code,
                formatted=code,
                formatter="prettier",
                lines_changed=0,
                status="error"
            )
    
    async def format_code(self, code: str, language: str) -> FormatResult:
        """Format code based on language"""
        if language == "python":
            return await self.format_python(code)
        elif language in ["javascript", "typescript"]:
            return await self.format_javascript(code)
        else:
            return FormatResult(
                original=code,
                formatted=code,
                formatter="none",
                lines_changed=0,
                status="unsupported"
            )


class CodeLinter:
    """Lints code using language-specific tools"""
    
    def __init__(self):
        self.logger = logging.getLogger("CodeLinter")
    
    async def lint_python(self, file_path: str) -> LintResult:
        """Lint Python code with Pylint"""
        try:
            result = subprocess.run(
                ["pylint", file_path, "--exit-zero"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            issues = self._parse_pylint_output(result.stdout)
            
            return LintResult(
                file=file_path,
                issues=issues,
                total_issues=len(issues),
                warnings=len([i for i in issues if i.get("severity") == "warning"]),
                errors=len([i for i in issues if i.get("severity") == "error"])
            )
        except Exception as e:
            self.logger.error(f"Python linting error: {e}")
            return LintResult(
                file=file_path,
                issues=[],
                total_issues=0,
                warnings=0,
                errors=0
            )
    
    async def lint_javascript(self, file_path: str) -> LintResult:
        """Lint JavaScript code with ESLint"""
        try:
            result = subprocess.run(
                ["eslint", file_path, "--format", "json"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                issues = data[0].get("messages", []) if data else []
            else:
                issues = []
            
            return LintResult(
                file=file_path,
                issues=issues,
                total_issues=len(issues),
                warnings=len([i for i in issues if i.get("severity") == 1]),
                errors=len([i for i in issues if i.get("severity") == 2])
            )
        except Exception as e:
            self.logger.error(f"JavaScript linting error: {e}")
            return LintResult(
                file=file_path,
                issues=[],
                total_issues=0,
                warnings=0,
                errors=0
            )
    
    async def lint_code(self, file_path: str, language: str) -> LintResult:
        """Lint code based on language"""
        if language == "python":
            return await self.lint_python(file_path)
        elif language in ["javascript", "typescript"]:
            return await self.lint_javascript(file_path)
        else:
            return LintResult(
                file=file_path,
                issues=[],
                total_issues=0,
                warnings=0,
                errors=0
            )
    
    def _parse_pylint_output(self, output: str) -> List[Dict]:
        """Parse Pylint output"""
        issues = []
        for line in output.split('\n'):
            if ':' in line and ('warning' in line.lower() or 'error' in line.lower()):
                parts = line.split(':')
                if len(parts) >= 4:
                    issues.append({
                        "line": parts[1],
                        "column": parts[2],
                        "type": parts[3].strip().split()[0],
                        "message": ':'.join(parts[3:])
                    })
        return issues


class DebugServer:
    """Debug server for IDE"""
    
    def __init__(self):
        self.logger = logging.getLogger("DebugServer")
        self.breakpoints: Dict[str, List[int]] = {}
        self.variables: Dict[str, Any] = {}
    
    async def set_breakpoint(self, file: str, line: int) -> Dict[str, Any]:
        """Set breakpoint"""
        if file not in self.breakpoints:
            self.breakpoints[file] = []
        
        if line not in self.breakpoints[file]:
            self.breakpoints[file].append(line)
        
        self.logger.info(f"Breakpoint set at {file}:{line}")
        
        return {
            "file": file,
            "line": line,
            "status": "set"
        }
    
    async def get_breakpoints(self, file: str = None) -> Dict[str, Any]:
        """Get breakpoints"""
        if file:
            return {
                "file": file,
                "breakpoints": self.breakpoints.get(file, [])
            }
        return {
            "breakpoints": self.breakpoints
        }
    
    async def clear_breakpoint(self, file: str, line: int) -> Dict[str, Any]:
        """Clear breakpoint"""
        if file in self.breakpoints and line in self.breakpoints[file]:
            self.breakpoints[file].remove(line)
        
        self.logger.info(f"Breakpoint cleared at {file}:{line}")
        
        return {
            "file": file,
            "line": line,
            "status": "cleared"
        }


class IDEService:
    """Complete IDE service"""
    
    def __init__(self, workspace_dir: str = "/tmp/ide-workspace"):
        self.file_manager = IDEFileManager(workspace_dir)
        self.formatter = CodeFormatter()
        self.linter = CodeLinter()
        self.debugger = DebugServer()
        self.logger = logging.getLogger("IDEService")
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle IDE request"""
        operation = request.get("operation")
        
        try:
            if operation == "create_file":
                return await self.file_manager.create_file(
                    request["path"],
                    request["content"]
                ).__dict__
            
            elif operation == "read_file":
                return await self.file_manager.read_file(request["path"]).__dict__
            
            elif operation == "write_file":
                return await self.file_manager.write_file(
                    request["path"],
                    request["content"]
                ).__dict__
            
            elif operation == "delete_file":
                return await self.file_manager.delete_file(request["path"]).__dict__
            
            elif operation == "list_files":
                return await self.file_manager.list_files(request.get("path", ""))
            
            elif operation == "format":
                result = await self.formatter.format_code(
                    request["code"],
                    request["language"]
                )
                return {
                    "formatted": result.formatted,
                    "formatter": result.formatter,
                    "lines_changed": result.lines_changed,
                    "status": result.status
                }
            
            elif operation == "lint":
                result = await self.linter.lint_code(
                    request["file"],
                    request["language"]
                )
                return {
                    "file": result.file,
                    "issues": result.issues,
                    "total_issues": result.total_issues,
                    "warnings": result.warnings,
                    "errors": result.errors
                }
            
            elif operation == "set_breakpoint":
                return await self.debugger.set_breakpoint(
                    request["file"],
                    request["line"]
                )
            
            elif operation == "get_breakpoints":
                return await self.debugger.get_breakpoints(request.get("file"))
            
            elif operation == "clear_breakpoint":
                return await self.debugger.clear_breakpoint(
                    request["file"],
                    request["line"]
                )
            
            else:
                return {"error": f"Unknown operation: {operation}"}
        
        except Exception as e:
            self.logger.error(f"IDE request error: {e}")
            return {"error": str(e), "status": "error"}


# Export
__all__ = [
    "IDEService",
    "IDEFileManager",
    "CodeFormatter",
    "CodeLinter",
    "DebugServer",
    "FileOperation",
    "FormatResult",
    "LintResult"
]
