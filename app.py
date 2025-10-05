"""
Python Web Code Editor with Automated Analysis
Flask application providing a web-based Python code editor with:
- Real-time syntax highlighting
- Sandboxed code execution with detailed output
- Automated code analysis using Formal Language & Automata Theory
- Intelligent report generation in Markdown format
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import io
import sys
import os
import contextlib
import ast
import time
import threading
import traceback
import base64
from PIL import Image
import re
import json
import builtins

# Legacy lexer modules (for reference)
# Note: These are kept for backward compatibility but core analysis 
# is now performed by the new analyzer package

from lexer.simple_tokenizer import SimplePythonLexer as PythonLexer
from lexer.simple_parser import SimplePythonParser

# Import the comprehensive analyzer system using Formal Language & Automata Theory
from analyzer import CodeAnalyzer

app = Flask(__name__)
CORS(app)

# Initialize the code analyzer with downloads directory for report output
code_analyzer = CodeAnalyzer("static/downloads")

# Configuration for secure code execution
execution_timeout = 5  # seconds - prevents infinite loops and long-running code
output_buffer = None
error_buffer = None

class TimeoutException(Exception):
    pass

def timeout_handler():
    """Handle timeout for code execution to prevent infinite loops"""
    time.sleep(execution_timeout)
    raise TimeoutException("Code execution timed out")

@app.route('/')
def index():
    """Serve the main editor page"""
    return render_template('index.html')

@app.route('/api/test', methods=['GET'])
def test_api():
    """Test endpoint to verify API is working"""
    print("=== Test API called ===")
    return jsonify({'status': 'API is working', 'success': True})

@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    """Generate comprehensive code analysis report using Formal Language & Automata Theory"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        
        if not code.strip():
            return jsonify({
                'success': False,
                'error': 'No code provided for analysis'
            })
        
        print("=== API /generate-report called ===")
        print(f"Code length: {len(code)} characters")
        
        # Generate comprehensive analysis report with automatic cleanup of old reports
        success, result = code_analyzer.generate_report(code, "code_analysis")
        
        if success:
            # Return download URL
            download_url = f"/download/{result}"
            return jsonify({
                'success': True,
                'filename': result,
                'download_url': download_url,
                'message': 'Report generated successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': result
            })
            
    except Exception as e:
        print(f"ERROR in /api/generate-report: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Report generation failed: {str(e)}'
        })

@app.route('/download/<filename>')
def download_file(filename):
    """Serve generated Markdown analysis report files with security validation"""
    try:
        # Security: Only allow .md files and prevent directory traversal attacks
        if not filename.endswith('.md') or '..' in filename or '/' in filename:
            return "Invalid filename", 400
        
        file_path = os.path.join('static', 'downloads', filename)
        
        if not os.path.exists(file_path):
            return "File not found", 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='text/markdown'
        )
        
    except Exception as e:
        print(f"Error serving file {filename}: {e}")
        return "Error serving file", 500

@app.route('/api/run', methods=['POST'])
def run_code():
    """Execute Python code in sandboxed environment with detailed output and lexical analysis"""
    try:
        print("=== API /run called ===")
        data = request.get_json()
        code = data.get('code', '')
        print(f"Received code: {repr(code[:100])}...")
        
        if not code.strip():
            print("No code provided")
            return jsonify({
                'success': False,
                'output': '',
                'error': 'No code provided',
                'tokens': [],
                'parse_tree': {},
                'automata_states': []
            })
        
        print("Starting lexical analysis...")
        # Lexical Analysis
        lexer = PythonLexer()
        tokens = lexer.tokenize(code)
        print(f"Generated {len(tokens)} tokens")
        automata_states = lexer.get_automata_states()
        print(f"Generated {len(automata_states)} automata states")
        
        print("Starting parsing...")
        # Simple parsing (much faster)
        parser = SimplePythonParser()
        parse_result = parser.parse(tokens)
        print(f"Parse result success: {parse_result.get('success', False)}")
        
        print("Starting code execution...")
        # Code Execution in restricted environment
        execution_result = execute_code_safely(code)
        print(f"Execution output: {repr(execution_result['output'])}")
        print(f"Execution error: {repr(execution_result['error'])}")
        
        response_data = {
            'success': True,
            'output': execution_result['output'],
            'error': execution_result['error'],
            'tokens': [{'type': t.type.value, 'value': t.value, 'line': t.line, 'column': t.column} for t in tokens],
            'parse_tree': parse_result,
            'automata_states': automata_states
        }
        print("Sending response...")
        return jsonify(response_data)
        
    except Exception as e:
        print(f"ERROR in /api/run: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'output': '',
            'error': f'Server error: {str(e)}',
            'tokens': [],
            'parse_tree': {},
            'automata_states': []
        })

def execute_code_safely(code):
    """Execute Python code in a restricted environment"""
    print(f"=== execute_code_safely called ===")
    print(f"Code to execute: {repr(code)}")
    
    # Create restricted globals - remove dangerous builtins
    safe_builtins = {
        'print': print,
        'len': len,
        'range': range,
        'str': str,
        'int': int,
        'float': float,
        'bool': bool,
        'list': list,
        'dict': dict,
        'tuple': tuple,
        'set': set,
        'abs': abs,
        'min': min,
        'max': max,
        'sum': sum,
        'sorted': sorted,
        'enumerate': enumerate,
        'zip': zip,
        'map': map,
        'filter': filter,
        'all': all,
        'any': any,
        'property': property,
        'staticmethod': staticmethod,
        'classmethod': classmethod,
        'type': type,
        'isinstance': isinstance,
        'issubclass': issubclass,
        'hasattr': hasattr,
        'getattr': getattr,
        'setattr': setattr,
        'dir': dir,
        'vars': vars,
        'repr': repr,
        'chr': chr,
        'ord': ord,
        'hex': hex,
        'oct': oct,
        'bin': bin,
        'round': round,
        'pow': pow,
        'divmod': divmod,
        'iter': iter,
        'next': next,
        'reversed': reversed,
        'slice': slice,
        'super': super,
        'format': format,
        'id': id,
        'hash': hash,
        'callable': callable,
        'Exception': Exception,
        'ValueError': ValueError,
        'TypeError': TypeError,
        'IndexError': IndexError,
        'KeyError': KeyError,
        'AttributeError': AttributeError,
        'NameError': NameError,
        'ZeroDivisionError': ZeroDivisionError,
        'RuntimeError': RuntimeError,
        'StopIteration': StopIteration,
        'True': True,
        'False': False,
        'None': None,
        '__build_class__': builtins.__build_class__,
        '__name__': '__main__',
    }
    
    restricted_globals = {
        '__builtins__': safe_builtins,
        '__name__': '__main__',
    }
    
        # Capture stdout and stderr
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    
    stdout_capture = io.StringIO()  
    stderr_capture = io.StringIO()
    
    try:
        # Redirect output - but keep debug prints to console
        sys.stdout = stdout_capture
        sys.stderr = stderr_capture        # Parse code first to check for dangerous operations
        try:
            tree = ast.parse(code)
            
            # Check for dangerous operations
            for node in ast.walk(tree):
                if isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                    # Allow only safe imports
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            if alias.name not in ['math', 'random', 'datetime']:
                                raise ValueError(f"Import of '{alias.name}' not allowed")
                    elif isinstance(node, ast.ImportFrom):
                        if node.module not in ['math', 'random', 'datetime']:
                            raise ValueError(f"Import from '{node.module}' not allowed")
                
                # Check for dangerous function calls
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in ['eval', 'exec', 'compile', 'open', '__import__']:
                            raise ValueError(f"Function '{node.func.id}' not allowed")
        
        except SyntaxError as e:
            return {
                'output': '',
                'error': f'Syntax Error: {str(e)}'
            }
        except ValueError as e:
            return {
                'output': '',
                'error': str(e)
            }
        
        # Execute with timeout
        start_time = time.time()
        
        # Use threading for timeout
        result = {'output': '', 'error': '', 'completed': False}
        
        def execute():
            try:
                # Print to console (not captured)
                old_stdout.write("Executing code...\n")
                old_stdout.flush()
                exec(code, restricted_globals)
                old_stdout.write("Code execution completed successfully\n")
                old_stdout.flush()
                result['completed'] = True
            except Exception as e:
                old_stdout.write(f"Runtime error during execution: {str(e)}\n")
                old_stdout.flush()
                result['error'] = f'Runtime Error: {str(e)}'
                result['completed'] = True
        
        thread = threading.Thread(target=execute)
        thread.daemon = True
        thread.start()
        thread.join(timeout=execution_timeout)
        
        if not result['completed']:
            result['error'] = 'Code execution timed out'
        
        # Get captured output
        output = stdout_capture.getvalue()
        error = stderr_capture.getvalue()
        
        if result['error']:
            error = result['error']
        
        print(f"Final output: {repr(output)}")
        print(f"Final error: {repr(error)}")
        
        return {
            'output': output,
            'error': error
        }
        
    except Exception as e:
        return {
            'output': '',
            'error': f'Execution Error: {str(e)}'
        }
    finally:
        # Restore stdout and stderr
        sys.stdout = old_stdout
        sys.stderr = old_stderr

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('lexer', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
