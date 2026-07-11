# -*- coding: utf-8 -*-
"""
CHECKPOINT 3 - CLI Tool: Jhonatan Tech Solutions Code IA

Command-line interface para interagir com a plataforma.
"""

import click
import json
from typing import Optional
from pathlib import Path
import requests
from tabulate import tabulate
import os
from datetime import datetime

# Configuration
CONFIG_DIR = Path.home() / '.jhonatan-tech'
CONFIG_FILE = CONFIG_DIR / 'config.json'

class Config:
    """Configuration manager"""
    
    @staticmethod
    def load():
        """Load configuration"""
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE) as f:
                return json.load(f)
        return {}
    
    @staticmethod
    def save(config: dict):
        """Save configuration"""
        CONFIG_DIR.mkdir(exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)


class API:
    """API client"""
    
    def __init__(self, base_url: str, token: Optional[str] = None):
        self.base_url = base_url
        self.token = token
        self.session = requests.Session()
        
        if token:
            self.session.headers.update({'Authorization': f'Bearer {token}'})
    
    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        """Make API request"""
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        
        if response.status_code >= 400:
            raise click.ClickException(f"API Error: {response.status_code} - {response.text}")
        
        return response.json() if response.text else {}
    
    def generate_code(self, prompt: str, language: str) -> dict:
        """Generate code"""
        return self._request('POST', '/v1/agents/generate', json={
            'prompt': prompt,
            'language': language
        })
    
    def analyze_code(self, code: str, language: str) -> dict:
        """Analyze code"""
        return self._request('POST', '/v1/agents/analyze', json={
            'code': code,
            'language': language
        })
    
    def refactor_code(self, code: str, language: str) -> dict:
        """Refactor code"""
        return self._request('POST', '/v1/agents/refactor', json={
            'code': code,
            'language': language
        })
    
    def get_projects(self) -> dict:
        """Get projects"""
        return self._request('GET', '/v1/projects')
    
    def create_project(self, name: str, description: str = None) -> dict:
        """Create project"""
        return self._request('POST', '/v1/projects', json={
            'name': name,
            'description': description
        })
    
    def get_history(self) -> dict:
        """Get history"""
        return self._request('GET', '/v1/history')


@click.group()
@click.pass_context
def cli(ctx):
    """Jhonatan Tech Solutions Code IA - CLI Tool"""
    ctx.ensure_object(dict)


@cli.group()
def auth():
    """Authentication commands"""
    pass


@auth.command()
@click.option('--email', prompt='Email', help='Your email')
@click.option('--password', prompt=True, hide_input=True, help='Your password')
@click.option('--api-url', default='http://localhost:8000/api', help='API URL')
def login(email: str, password: str, api_url: str):
    """Login to Jhonatan Tech"""
    try:
        response = requests.post(f'{api_url}/auth/login', json={
            'email': email,
            'password': password
        })
        
        if response.status_code == 200:
            data = response.json()
            config = Config.load()
            config['token'] = data['token']
            config['api_url'] = api_url
            Config.save(config)
            
            click.secho('✓ Successfully logged in!', fg='green')
        else:
            click.secho('✗ Login failed', fg='red')
    except Exception as e:
        click.secho(f'✗ Error: {e}', fg='red')


@auth.command()
def logout():
    """Logout"""
    config = Config.load()
    config.pop('token', None)
    Config.save(config)
    click.secho('✓ Successfully logged out!', fg='green')


@cli.group()
def code():
    """Code generation and analysis"""
    pass


@code.command()
@click.option('--prompt', prompt='What do you want to generate?', help='Generation prompt')
@click.option('--language', type=click.Choice(['python', 'javascript', 'go', 'java', 'csharp', 'rust', 'php', 'typescript']), 
              default='python', help='Programming language')
@click.option('--output', type=click.Path(), help='Save to file')
def generate(prompt: str, language: str, output: Optional[str]):
    """Generate code"""
    try:
        config = Config.load()
        api_url = config.get('api_url', 'http://localhost:8000/api')
        token = config.get('token')
        
        if not token:
            click.secho('✗ Not authenticated. Run "jhonatan auth login" first.', fg='red')
            return
        
        api = API(api_url, token)
        
        with click.progressbar(length=100, label='Generating code') as bar:
            result = api.generate_code(prompt, language)
            bar.update(100)
        
        code = result.get('code', '')
        
        if output:
            Path(output).write_text(code)
            click.secho(f'✓ Code saved to {output}', fg='green')
        else:
            click.echo('\n' + code)
    
    except Exception as e:
        click.secho(f'✗ Error: {e}', fg='red')


@code.command()
@click.argument('file', type=click.File('r'))
@click.option('--language', type=click.Choice(['python', 'javascript', 'go', 'java', 'csharp', 'rust', 'php', 'typescript']),
              default='python', help='Programming language')
def analyze(file, language: str):
    """Analyze code"""
    try:
        config = Config.load()
        api_url = config.get('api_url', 'http://localhost:8000/api')
        token = config.get('token')
        
        if not token:
            click.secho('✗ Not authenticated. Run "jhonatan auth login" first.', fg='red')
            return
        
        api = API(api_url, token)
        code = file.read()
        
        with click.progressbar(length=100, label='Analyzing code') as bar:
            result = api.analyze_code(code, language)
            bar.update(100)
        
        # Display results
        click.echo('\n' + click.style('Analysis Results:', fg='cyan', bold=True))
        
        if 'quality_metrics' in result:
            metrics = result['quality_metrics']
            data = [
                ['Complexity', metrics.get('complexity', 'N/A')],
                ['Quality', f"{metrics.get('quality_score', 0):.1f}%"],
                ['Maintainability', metrics.get('maintainability', 'N/A')],
                ['Security', metrics.get('security_score', 'N/A')],
            ]
            click.echo(tabulate(data, headers=['Metric', 'Value'], tablefmt='grid'))
        
        if 'issues' in result and result['issues']:
            click.echo('\n' + click.style('Issues Found:', fg='yellow'))
            for issue in result['issues'][:5]:
                click.echo(f"  • {issue['message']}")
    
    except Exception as e:
        click.secho(f'✗ Error: {e}', fg='red')


@cli.group()
def project():
    """Project management"""
    pass


@project.command()
def list():
    """List projects"""
    try:
        config = Config.load()
        api_url = config.get('api_url', 'http://localhost:8000/api')
        token = config.get('token')
        
        if not token:
            click.secho('✗ Not authenticated.', fg='red')
            return
        
        api = API(api_url, token)
        result = api.get_projects()
        
        projects = result.get('projects', [])
        if projects:
            data = [
                [p['id'], p['name'], p.get('description', ''), p.get('created_at', 'N/A')]
                for p in projects
            ]
            click.echo(tabulate(data, headers=['ID', 'Name', 'Description', 'Created'], tablefmt='grid'))
        else:
            click.echo('No projects found.')
    
    except Exception as e:
        click.secho(f'✗ Error: {e}', fg='red')


@project.command()
@click.option('--name', prompt='Project name', help='Project name')
@click.option('--description', default='', help='Project description')
def create(name: str, description: str):
    """Create a new project"""
    try:
        config = Config.load()
        api_url = config.get('api_url', 'http://localhost:8000/api')
        token = config.get('token')
        
        if not token:
            click.secho('✗ Not authenticated.', fg='red')
            return
        
        api = API(api_url, token)
        result = api.create_project(name, description)
        
        click.secho(f'✓ Project "{name}" created successfully!', fg='green')
        click.echo(f"Project ID: {result.get('id', 'N/A')}")
    
    except Exception as e:
        click.secho(f'✗ Error: {e}', fg='red')


@cli.group()
def config():
    """Configuration management"""
    pass


@config.command()
@click.option('--api-url', help='Set API URL')
@click.option('--show', is_flag=True, help='Show current config')
def set(api_url: Optional[str], show: bool):
    """Set configuration"""
    current_config = Config.load()
    
    if show:
        click.echo(json.dumps(current_config, indent=2))
    elif api_url:
        current_config['api_url'] = api_url
        Config.save(current_config)
        click.secho(f'✓ API URL set to {api_url}', fg='green')


@cli.command()
def version():
    """Show version"""
    click.echo('Jhonatan Tech Solutions Code IA - v1.0.0')


@cli.command()
def info():
    """Show system information"""
    try:
        config = Config.load()
        api_url = config.get('api_url', 'http://localhost:8000/api')
        token = config.get('token')
        
        if token:
            api = API(api_url, token)
            response = requests.get(f'{api_url}/health')
            
            if response.status_code == 200:
                data = response.json()
                click.echo('System Status:')
                click.echo(tabulate([
                    ['API Status', data.get('status', 'unknown')],
                    ['Version', data.get('version', 'unknown')],
                    ['Database', data.get('database', 'unknown')],
                ], tablefmt='grid'))
        else:
            click.secho('Not authenticated. Run "jhonatan auth login" first.', fg='yellow')
    
    except Exception as e:
        click.secho(f'✗ Error: {e}', fg='red')


if __name__ == '__main__':
    cli(obj={})
