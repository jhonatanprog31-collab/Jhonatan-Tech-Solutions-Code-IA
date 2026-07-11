#!/usr/bin/env python3
"""
EXECUTION MODE - Auditoria Técnica Completa
Identifica TODOS os gaps, TODOs, FIXMEs, stubs, mocks, implementações incompletas
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple
import json

class FullAudit:
    def __init__(self, root_path: str):
        self.root = Path(root_path)
        self.issues = {
            'todos': [],
            'fixmes': [],
            'stubs': [],
            'abstract_methods': [],
            'silent_exceptions': [],
            'code_dead': [],
            'mocks': [],
            'partial_integration': [],
            'missing_tests': [],
            'unimplemented_endpoints': []
        }
        self.exclude_dirs = {'venv', '.venv', 'node_modules', '.next', '__pycache__', '.pytest_cache'}
    
    def should_scan(self, path: Path) -> bool:
        for exc in self.exclude_dirs:
            if exc in path.parts:
                return False
        return path.suffix in {'.py', '.js', '.ts', '.tsx', '.go', '.java'}
    
    def scan_todos(self, content: str, filepath: str, lines_list: List[str]) -> None:
        """Identifica TODO e FIXME"""
        for i, line in enumerate(lines_list):
            if 'TODO' in line and '#' in line:
                self.issues['todos'].append({
                    'file': filepath,
                    'line': i + 1,
                    'content': line.strip(),
                    'severity': 'HIGH'
                })
            if 'FIXME' in line and '#' in line:
                self.issues['fixmes'].append({
                    'file': filepath,
                    'line': i + 1,
                    'content': line.strip(),
                    'severity': 'HIGH'
                })
    
    def scan_stubs(self, content: str, filepath: str) -> None:
        """Identifica funções stub (apenas pass ou ...)"""
        # Match function/method definitions followed by only pass or ...
        patterns = [
            r'def\s+\w+\([^)]*\)\s*(?:->.*?)?\s*:\s*(?:""".*?"""|\'\'\'.*?\'\'\')\s*pass\s*(?:\n|$)',
            r'def\s+\w+\([^)]*\)\s*(?:->.*?)?\s*:\s*pass\s*(?:\n|$)',
            r'def\s+\w+\([^)]*\)\s*(?:->.*?)?\s*:\s*\.\.\.\s*(?:\n|$)',
            r'raise NotImplementedError'
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, content):
                line_num = content[:match.start()].count('\n') + 1
                self.issues['stubs'].append({
                    'file': filepath,
                    'line': line_num,
                    'pattern': pattern[:50],
                    'severity': 'HIGH'
                })
    
    def scan_exceptions(self, content: str, filepath: str) -> None:
        """Identifica except: pass e tratamento de erro silencioso"""
        patterns = [
            (r'except\s*[^:]*:\s*pass', 'Silent exception'),
            (r'except\s*[^:]*:\s*#\s*TODO', 'TODO in exception'),
            (r'try:\s*[^:]*:\s*pass', 'Empty try block'),
        ]
        
        for pattern, desc in patterns:
            for match in re.finditer(pattern, content):
                line_num = content[:match.start()].count('\n') + 1
                self.issues['silent_exceptions'].append({
                    'file': filepath,
                    'line': line_num,
                    'type': desc,
                    'content': match.group(0)[:80],
                    'severity': 'CRITICAL'
                })
    
    def scan_mocks(self, content: str, filepath: str) -> None:
        """Identifica uso de mocks e valores hardcoded"""
        patterns = [
            (r'Mock\(', 'Mock object'),
            (r'@mock\.patch', 'Mock decorator'),
            (r'fake_|dummy_|test_', 'Test/Dummy data'),
            (r'# mock', 'Comment indicating mock'),
            (r'return\s*{.*"mock"', 'Hardcoded mock response'),
        ]
        
        for pattern, desc in patterns:
            if re.search(pattern, content):
                self.issues['mocks'].append({
                    'file': filepath,
                    'type': desc,
                    'severity': 'MEDIUM'
                })
    
    def audit_file(self, filepath: Path) -> None:
        try:
            content = filepath.read_text(encoding='utf-8', errors='ignore')
            lines = content.split('\n')
            rel_path = str(filepath.relative_to(self.root))
            
            self.scan_todos(content, rel_path, lines)
            self.scan_stubs(content, rel_path)
            self.scan_exceptions(content, rel_path)
            self.scan_mocks(content, rel_path)
        
        except Exception as e:
            print(f"Error scanning {filepath}: {e}")
    
    def run(self) -> Dict:
        print(f"🔍 Iniciando auditoria em {self.root}...")
        
        for filepath in self.root.rglob('*'):
            if filepath.is_file() and self.should_scan(filepath):
                self.audit_file(filepath)
        
        return self.generate_report()
    
    def generate_report(self) -> Dict:
        report = {
            'summary': {
                'total_todos': len(self.issues['todos']),
                'total_fixmes': len(self.issues['fixmes']),
                'total_stubs': len(self.issues['stubs']),
                'total_silent_exceptions': len(self.issues['silent_exceptions']),
                'total_mocks': len(self.issues['mocks']),
            },
            'critical_issues': [
                {'type': 'Silent exceptions', 'count': len(self.issues['silent_exceptions'])},
                {'type': 'Stubs', 'count': len(self.issues['stubs'])},
                {'type': 'TODOs', 'count': len(self.issues['todos'])},
                {'type': 'FIXMEs', 'count': len(self.issues['fixmes'])},
            ],
            'issues': self.issues
        }
        return report

if __name__ == '__main__':
    audit = FullAudit(r"C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES Desenvolvendo\Jhonatan-Tech-Solutions-Code-IA\backend\app")
    report = audit.run()
    
    print("\n" + "="*80)
    print("AUDITORIA COMPLETA - RESUMO")
    print("="*80)
    print(f"TODOs: {report['summary']['total_todos']}")
    print(f"FIXMEs: {report['summary']['total_fixmes']}")
    print(f"Stubs: {report['summary']['total_stubs']}")
    print(f"Silent Exceptions: {report['summary']['total_silent_exceptions']}")
    print(f"Mocks: {report['summary']['total_mocks']}")
    print("="*80)
    
    print("\n🔴 CRITICAL ISSUES:")
    for issue in report['critical_issues']:
        if issue['count'] > 0:
            print(f"  - {issue['type']}: {issue['count']}")
    
    # Export
    with open(r"C:\Users\Jhonatan T. Solutios\Desktop\PROJETOS JHONATAN TECH SOLUTIONS PROGRAMAÇÕES Desenvolvendo\Jhonatan-Tech-Solutions-Code-IA\AUDIT_FULL.json", 'w') as f:
        json.dump(report, f, indent=2)
    
    print("\n✅ Audit saved to AUDIT_FULL.json")
