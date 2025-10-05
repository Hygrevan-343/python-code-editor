"""
Simplified Python Parser - Lightweight validation
This is a much simpler parser that just validates basic syntax
"""

from typing import List, Dict, Any, Optional
from .simple_tokenizer import Token, TokenType
import time

class SimplePythonParser:
    """
    Simplified parser that just validates basic Python syntax
    without building complex AST structures
    """
    
    def __init__(self):
        self.tokens: List[Token] = []
        self.current = 0
        self.errors = []
    
    def parse(self, tokens: List[Token]) -> Dict[str, Any]:
        """Simple syntax validation"""
        start_time = time.time()
        
        self.tokens = tokens
        self.current = 0
        self.errors = []
        
        try:
            # Quick syntax validation
            self.validate_basic_syntax()
            
            success = len(self.errors) == 0
            
            return {
                'ast': {'type': 'PROGRAM', 'valid': success},
                'success': success,
                'error': '; '.join(self.errors) if self.errors else None,
                'parse_log': [f"Validated {len(tokens)} tokens in {time.time() - start_time:.3f}s"]
            }
            
        except Exception as e:
            return {
                'ast': None,
                'success': False,
                'error': f"Parse error: {str(e)}",
                'parse_log': [f"Failed after {time.time() - start_time:.3f}s"]
            }
    
    def validate_basic_syntax(self):
        """Basic syntax validation without complex parsing"""
        paren_stack = []
        bracket_stack = []
        brace_stack = []
        
        i = 0
        while i < len(self.tokens):
            token = self.tokens[i]
            
            # Check balanced parentheses, brackets, braces
            if token.value == '(':
                paren_stack.append(i)
            elif token.value == ')':
                if not paren_stack:
                    self.errors.append(f"Unmatched ')' at line {token.line}")
                else:
                    paren_stack.pop()
            elif token.value == '[':
                bracket_stack.append(i)
            elif token.value == ']':
                if not bracket_stack:
                    self.errors.append(f"Unmatched ']' at line {token.line}")
                else:
                    bracket_stack.pop()
            elif token.value == '{':
                brace_stack.append(i)
            elif token.value == '}':
                if not brace_stack:
                    self.errors.append(f"Unmatched '}}' at line {token.line}")
                else:
                    brace_stack.pop()
            
            # Check for basic Python syntax patterns
            if token.type == TokenType.KEYWORD:
                if token.value in ['def', 'class']:
                    # Check if followed by identifier
                    if i + 1 < len(self.tokens) and self.tokens[i + 1].type != TokenType.IDENTIFIER:
                        self.errors.append(f"Expected identifier after '{token.value}' at line {token.line}")
            
            i += 1
        
        # Check for unmatched brackets
        if paren_stack:
            self.errors.append("Unmatched '(' found")
        if bracket_stack:
            self.errors.append("Unmatched '[' found")
        if brace_stack:
            self.errors.append("Unmatched '{' found")