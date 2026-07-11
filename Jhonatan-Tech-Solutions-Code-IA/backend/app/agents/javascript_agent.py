# -*- coding: utf-8 -*-
"""
JavaScript Agent - Especialista en generación de código JavaScript
"""

from typing import Dict, List, Optional, Any
from .base_agent import BaseAgent


class JavaScriptAgent(BaseAgent):
    """Agente especializado en JavaScript"""
    
    SUPPORTED_VERSIONS = ["ES6", "ES8", "ES2020", "ES2021"]
    FRAMEWORKS = ["React", "Vue", "Node.js", "Express", "Next.js"]
    
    def __init__(self):
        super().__init__("JavaScriptAgent", "javascript", "1.0.0")
    
    def validate_prompt(self, prompt: str) -> tuple[bool, str]:
        if not prompt or len(prompt) < 5:
            return False, "Prompt too short"
        if len(prompt) > 2000:
            return False, "Prompt too long"
        return True, ""
    
    def generate_code(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        context = context or {}
        complexity = context.get("complexity", "intermediate")
        framework = context.get("framework", "vanilla")
        
        code = self._generate_by_complexity(prompt, complexity, framework)
        
        self.log_request(prompt, {"status": "success"})
        
        return {
            "code": code,
            "language": "javascript",
            "complexity": complexity,
            "framework": framework,
            "status": "success"
        }
    
    def _generate_by_complexity(self, prompt: str, complexity: str, framework: str) -> str:
        """Genera código según complejidad"""
        
        if "function" in prompt.lower():
            if complexity == "beginner":
                return f'''// JavaScript Function - {prompt}
function myFunction(arg1, arg2) {{
    /**
     * Simple function
     * @param {{*}} arg1 - First argument
     * @param {{*}} arg2 - Second argument
     * @returns {{*}} Result
     */
    return arg1 + arg2;
}}

// Usage
console.log(myFunction(5, 10)); // Output: 15

module.exports = myFunction;
'''
            elif complexity == "intermediate":
                return f'''// JavaScript Function - {prompt}
/**
 * Intermediate function with error handling
 * @param {{number}} arg1 - Numeric argument
 * @param {{string}} arg2 - String argument
 * @param {{Object}} [options] - Optional configuration
 * @returns {{Promise<Object>}} Result promise
 */
async function myFunction(arg1, arg2, options = {{}}) {{
    try {{
        if (!arg1 || !arg2) {{
            throw new Error('Arguments cannot be empty');
        }}
        
        const result = {{
            arg1,
            arg2,
            length: arg2.length,
            ...options
        }};
        
        return result;
    }} catch (error) {{
        console.error('Error in myFunction:', error);
        throw error;
    }}
}}

// Usage with async/await
(async () => {{
    try {{
        const result = await myFunction(42, 'test', {{ key: 'value' }});
        console.log(result);
    }} catch (error) {{
        console.error(error);
    }}
}})();

module.exports = myFunction;
'''
            else:  # advanced
                return f'''// Advanced JavaScript Implementation - {prompt}
'use strict';

/**
 * Advanced class with event handling and state management
 */
class AdvancedFunction {{
    constructor(name) {{
        this.name = name;
        this.cache = new Map();
        this.subscribers = [];
        this.state = {{ processing: false, error: null }};
    }}
    
    /**
     * Subscribe to state changes
     * @param {{Function}} callback - Callback function
     */
    subscribe(callback) {{
        this.subscribers.push(callback);
    }}
    
    /**
     * Notify subscribers of state changes
     */
    notify() {{
        this.subscribers.forEach(cb => cb(this.state));
    }}
    
    /**
     * Main execution method with caching
     * @param {{*}} data - Input data
     * @returns {{Promise<Object>}} Result
     */
    async execute(data) {{
        try {{
            const cacheKey = JSON.stringify(data);
            
            if (this.cache.has(cacheKey)) {{
                console.log(`Cache hit for ${{data}}`);
                return this.cache.get(cacheKey);
            }}
            
            this.state.processing = true;
            this.notify();
            
            const result = await this._process(data);
            this.cache.set(cacheKey, result);
            
            this.state.processing = false;
            this.state.error = null;
            this.notify();
            
            return result;
        }} catch (error) {{
            this.state.processing = false;
            this.state.error = error.message;
            this.notify();
            throw error;
        }}
    }}
    
    /**
     * Internal processing method
     * @private
     */
    async _process(data) {{
        return new Promise((resolve) => {{
            setTimeout(() => {{
                resolve({{ input: data, processed: true }});
            }}, 100);
        }});
    }}
    
    /**
     * Get cache information
     */
    getCacheInfo() {{
        return {{ size: this.cache.size, keys: Array.from(this.cache.keys()) }};
    }}
    
    /**
     * Clear cache
     */
    clearCache() {{
        this.cache.clear();
    }}
}}

// Usage example
(async () => {{
    const processor = new AdvancedFunction('Processor');
    
    processor.subscribe((state) => {{
        console.log('State changed:', state);
    }});
    
    try {{
        const result = await processor.execute('test_data');
        console.log('Result:', result);
        console.log('Cache:', processor.getCacheInfo());
    }} catch (error) {{
        console.error('Error:', error);
    }}
}})();

module.exports = AdvancedFunction;
'''
        
        elif "component" in prompt.lower() and framework == "React":
            return f'''// React Component - {prompt}
import React, {{ useState, useEffect, useCallback }} from 'react';
import PropTypes from 'prop-types';

/**
 * React Component
 * @component
 */
export const MyComponent = ({{ title, onAction }}) => {{
    const [state, setState] = useState({{}});
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    
    useEffect(() => {{
        fetchData();
    }}, []);
    
    const fetchData = useCallback(async () => {{
        try {{
            setLoading(true);
            setError(null);
            // Fetch logic here
            setState({{}});
        }} catch (err) {{
            setError(err.message);
        }} finally {{
            setLoading(false);
        }}
    }}, []);
    
    if (loading) return <div>Loading...</div>;
    if (error) return <div>Error: {{error}}</div>;
    
    return (
        <div className="component">
            <h1>{{title}}</h1>
            <button onClick={{() => onAction?.()}}>Action</button>
        </div>
    );
}};

MyComponent.propTypes = {{
    title: PropTypes.string.isRequired,
    onAction: PropTypes.func
}};

MyComponent.defaultProps = {{
    onAction: null
}};

export default MyComponent;
'''
        
        elif "api" in prompt.lower() or "server" in prompt.lower():
            return f'''// Express.js API - {prompt}
const express = require('express');
const cors = require('cors');
const logger = require('morgan');

const app = express();
const PORT = process.env.PORT || 3001;

// Middleware
app.use(cors());
app.use(logger('combined'));
app.use(express.json());

// Error handling middleware
app.use((err, req, res, next) => {{
    console.error('Error:', err);
    res.status(500).json({{
        error: 'Internal server error',
        message: err.message
    }});
}});

// Routes
app.get('/health', (req, res) => {{
    res.json({{ status: 'healthy', timestamp: new Date().toISOString() }});
}});

app.post('/api/items', (req, res) => {{
    const {{ name, description }} = req.body;
    
    if (!name) {{
        return res.status(400).json({{ error: 'Name is required' }});
    }}
    
    const item = {{
        id: '1',
        name,
        description,
        createdAt: new Date().toISOString()
    }};
    
    res.status(201).json(item);
}});

app.get('/api/items/:id', (req, res) => {{
    const {{ id }} = req.params;
    res.json({{
        id,
        name: 'Example',
        description: 'Example item',
        createdAt: new Date().toISOString()
    }});
}});

// Start server
app.listen(PORT, () => {{
    console.log(`Server running on port ${{PORT}}`);
}});

module.exports = app;
'''
        
        else:
            return f'''// JavaScript Code - {prompt}
/**
 * Generated JavaScript Implementation
 * Prompt: {prompt}
 */

function main() {{
    console.log('Implementation goes here');
}}

// Run main
main();

module.exports = main;
'''
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        """Analiza código JavaScript"""
        return {
            "has_documentation": "/**" in code or "//" in code,
            "has_error_handling": "try" in code and "catch" in code,
            "has_async": "async" in code,
            "functions_count": code.count("function ") + code.count("=>"),
            "classes_count": code.count("class "),
            "imports_count": code.count("import ") + code.count("require("),
            "lines_of_code": len(code.split("\n")),
            "es6_features": "=>" in code or "const " in code or "let " in code
        }
    
    def get_templates(self) -> Dict[str, str]:
        return {
            "function": "function myFunc(arg) { return arg; }",
            "arrow_function": "const myFunc = (arg) => arg;",
            "class": "class MyClass { constructor() {} }",
            "async": "async function myFunc() { await something(); }",
            "promise": "new Promise((resolve, reject) => {})",
            "module": "module.exports = myFunc;"
        }
    
    def get_best_practices(self) -> List[str]:
        return [
            "Use const by default, let when needed",
            "Use arrow functions for callbacks",
            "Add JSDoc comments for functions",
            "Use async/await instead of .then()",
            "Implement error handling with try-catch",
            "Use template literals instead of concatenation",
            "Avoid global variables",
            "Use module pattern for encapsulation",
            "Follow ESLint rules",
            "Write tests with Jest"
        ]
