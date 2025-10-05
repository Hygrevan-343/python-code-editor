"""
Simplified Python Tokenizer - Much faster and lighter
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import re

class TokenType(Enum):
    # Literals
    NUMBER = "NUMBER"
    STRING = "STRING"
    IDENTIFIER = "IDENTIFIER"
    
    # Keywords
    KEYWORD = "KEYWORD"
    
    # Operators
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    MODULO = "MODULO"
    POWER = "POWER"
    ASSIGN = "ASSIGN"
    EQUAL = "EQUAL"
    NOT_EQUAL = "NOT_EQUAL"
    LESS_THAN = "LESS_THAN"
    GREATER_THAN = "GREATER_THAN"
    LESS_EQUAL = "LESS_EQUAL"
    GREATER_EQUAL = "GREATER_EQUAL"
    
    # Delimiters
    LEFT_PAREN = "LEFT_PAREN"
    RIGHT_PAREN = "RIGHT_PAREN"
    LEFT_BRACKET = "LEFT_BRACKET"
    RIGHT_BRACKET = "RIGHT_BRACKET"
    LEFT_BRACE = "LEFT_BRACE"
    RIGHT_BRACE = "RIGHT_BRACE"
    COMMA = "COMMA"
    COLON = "COLON"
    SEMICOLON = "SEMICOLON"
    DOT = "DOT"
    
    # Special
    NEWLINE = "NEWLINE"
    INDENT = "INDENT"
    DEDENT = "DEDENT"
    COMMENT = "COMMENT"
    EOF = "EOF"
    UNKNOWN = "UNKNOWN"

@dataclass
class Token:
    """Represents a token in the source code"""
    type: TokenType
    value: str
    line: int
    column: int

@dataclass
class AutomataState:
    """Simple state tracking for display purposes"""
    state_id: int
    input_char: str
    next_state: int
    is_accepting: bool
    token_type: Optional[TokenType] = None

class SimplePythonLexer:
    """Simplified Python tokenizer using regex patterns instead of complex automata"""
    
    def __init__(self):
        self.keywords = {
            'and', 'as', 'assert', 'break', 'class', 'continue', 'def',
            'del', 'elif', 'else', 'except', 'finally', 'for',
            'from', 'global', 'if', 'import', 'in', 'is', 'lambda',
            'not', 'or', 'pass', 'print', 'raise', 'return', 'try',
            'while', 'with', 'yield', 'True', 'False', 'None', 'property'
        }
        
        # Simple patterns
        self.patterns = [
            (r'#.*', TokenType.COMMENT),
            (r'\d+\.\d+', TokenType.NUMBER),  # Float
            (r'0x[0-9a-fA-F]+', TokenType.NUMBER),  # Hex
            (r'0b[01]+', TokenType.NUMBER),  # Binary
            (r'0o[0-7]+', TokenType.NUMBER),  # Octal
            (r'\d+', TokenType.NUMBER),  # Integer
            (r'""".*?"""', TokenType.STRING),  # Triple quotes
            (r"'''.*?'''", TokenType.STRING),  # Triple quotes
            (r'"[^"]*"', TokenType.STRING),  # Double quotes
            (r"'[^']*'", TokenType.STRING),  # Single quotes
            (r'f"[^"]*"', TokenType.STRING),  # F-strings
            (r"f'[^']*'", TokenType.STRING),  # F-strings
            (r'[a-zA-Z_][a-zA-Z0-9_]*', TokenType.IDENTIFIER),
            (r'\*\*', TokenType.POWER),
            (r'==', TokenType.EQUAL),
            (r'!=', TokenType.NOT_EQUAL),
            (r'<=', TokenType.LESS_EQUAL),
            (r'>=', TokenType.GREATER_EQUAL),
            (r'\+', TokenType.PLUS),
            (r'-', TokenType.MINUS),
            (r'\*', TokenType.MULTIPLY),
            (r'/', TokenType.DIVIDE),
            (r'%', TokenType.MODULO),
            (r'=', TokenType.ASSIGN),
            (r'<', TokenType.LESS_THAN),
            (r'>', TokenType.GREATER_THAN),
            (r'\(', TokenType.LEFT_PAREN),
            (r'\)', TokenType.RIGHT_PAREN),
            (r'\[', TokenType.LEFT_BRACKET),
            (r'\]', TokenType.RIGHT_BRACKET),
            (r'\{', TokenType.LEFT_BRACE),
            (r'\}', TokenType.RIGHT_BRACE),
            (r',', TokenType.COMMA),
            (r':', TokenType.COLON),
            (r';', TokenType.SEMICOLON),
            (r'\.', TokenType.DOT),
        ]
        
        # Compile patterns for efficiency
        self.compiled_patterns = [(re.compile(pattern), token_type) for pattern, token_type in self.patterns]
        
        # Simple state tracking for display
        self.state_counter = 0
        self.automata_states = []
    
    def tokenize(self, code: str) -> List[Token]:
        """Tokenize Python code using regex patterns"""
        tokens = []
        lines = code.split('\n')
        
        self.automata_states = []  # Reset state tracking
        self.state_counter = 0
        
        for line_num, line in enumerate(lines, 1):
            tokens.extend(self.tokenize_line(line, line_num))
            if line_num < len(lines):
                tokens.append(Token(TokenType.NEWLINE, '\\n', line_num, len(line)))
        
        tokens.append(Token(TokenType.EOF, '', len(lines), 0))
        return tokens
    
    def tokenize_line(self, line: str, line_num: int) -> List[Token]:
        """Tokenize a single line using regex patterns"""
        tokens = []
        pos = 0
        
        while pos < len(line):
            # Skip whitespace
            if line[pos].isspace():
                pos += 1
                continue
            
            # Try to match patterns
            matched = False
            for pattern, token_type in self.compiled_patterns:
                match = pattern.match(line, pos)
                if match:
                    value = match.group(0)
                    
                    # Create simple automata state for display
                    self.automata_states.append(AutomataState(
                        state_id=self.state_counter,
                        input_char=value[:1] if value else '',
                        next_state=self.state_counter + 1,
                        is_accepting=True,
                        token_type=token_type
                    ))
                    self.state_counter += 2  # Skip a state to simulate transitions
                    
                    # Check if identifier is a keyword
                    if token_type == TokenType.IDENTIFIER and value in self.keywords:
                        token_type = TokenType.KEYWORD
                    
                    tokens.append(Token(token_type, value, line_num, pos))
                    pos = match.end()
                    matched = True
                    break
            
            if not matched:
                # Unknown character
                tokens.append(Token(TokenType.UNKNOWN, line[pos], line_num, pos))
                pos += 1
        
        return tokens
    
    def get_automata_states(self) -> List[Dict[str, Any]]:
        """Get automata states for display purposes"""
        return [
            {
                'state_id': state.state_id,
                'input_char': state.input_char,
                'next_state': state.next_state,
                'is_accepting': state.is_accepting,
                'token_type': state.token_type.value if state.token_type else None
            }
            for state in self.automata_states[:50]  # Limit to 50 states for display
        ]

# Alias for compatibility
PythonLexer = SimplePythonLexer