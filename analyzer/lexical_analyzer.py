"""
Lexical Analyzer using Finite Automata (DFA) concepts
Demonstrates DFA-based tokenization for Python code analysis
"""

import re
from enum import Enum
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass


class TokenType(Enum):
    """Token types for Python lexical analysis"""
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    KEYWORD = "KEYWORD"
    OPERATOR = "OPERATOR"
    DELIMITER = "DELIMITER"
    COMMENT = "COMMENT"
    WHITESPACE = "WHITESPACE"
    NEWLINE = "NEWLINE"
    INDENT = "INDENT"
    DEDENT = "DEDENT"
    UNKNOWN = "UNKNOWN"


@dataclass
class Token:
    """Token representation"""
    type: TokenType
    value: str
    line: int
    column: int
    
    
class DFAState:
    """DFA State for token recognition"""
    def __init__(self, name: str, is_final: bool = False):
        self.name = name
        self.is_final = is_final
        self.transitions: Dict[str, 'DFAState'] = {}
        
    def add_transition(self, char_class: str, next_state: 'DFAState'):
        """Add transition to another state"""
        self.transitions[char_class] = next_state


class IdentifierDFA:
    """DFA for recognizing Python identifiers"""
    
    def __init__(self):
        # Create states
        self.start = DFAState("START")
        self.first_char = DFAState("FIRST_CHAR", is_final=True)
        self.identifier = DFAState("IDENTIFIER", is_final=True)
        self.reject = DFAState("REJECT")
        
        # Set up transitions
        self.start.add_transition("letter_underscore", self.first_char)
        self.start.add_transition("digit", self.reject)
        self.start.add_transition("other", self.reject)
        
        self.first_char.add_transition("letter_underscore", self.identifier)
        self.first_char.add_transition("digit", self.identifier)
        self.first_char.add_transition("other", self.reject)
        
        self.identifier.add_transition("letter_underscore", self.identifier)
        self.identifier.add_transition("digit", self.identifier)
        self.identifier.add_transition("other", self.reject)
        
        self.current_state = self.start
        
    def get_char_class(self, char: str) -> str:
        """Classify character for DFA transitions"""
        if char.isalpha() or char == '_':
            return "letter_underscore"
        elif char.isdigit():
            return "digit"
        else:
            return "other"
    
    def process_string(self, text: str) -> Tuple[bool, List[str]]:
        """Process string through DFA and return acceptance status and trace"""
        self.current_state = self.start
        trace = [f"START: '{text}'"]
        
        for i, char in enumerate(text):
            char_class = self.get_char_class(char)
            if char_class in self.current_state.transitions:
                self.current_state = self.current_state.transitions[char_class]
                trace.append(f"Step {i+1}: '{char}' ({char_class}) -> {self.current_state.name}")
            else:
                trace.append(f"Step {i+1}: '{char}' ({char_class}) -> REJECT")
                return False, trace
        
        is_accepted = self.current_state.is_final
        trace.append(f"Final: {'ACCEPTED' if is_accepted else 'REJECTED'}")
        return is_accepted, trace


class LexicalAnalyzer:
    """Main lexical analyzer using regex patterns and DFA concepts"""
    
    # Python keywords
    KEYWORDS = {
        'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await',
        'break', 'class', 'continue', 'def', 'del', 'elif', 'else', 'except',
        'finally', 'for', 'from', 'global', 'if', 'import', 'in', 'is',
        'lambda', 'nonlocal', 'not', 'or', 'pass', 'raise', 'return', 'try',
        'while', 'with', 'yield'
    }
    
    # Token patterns (order matters!)
    TOKEN_PATTERNS = [
        (TokenType.COMMENT, r'#.*'),
        (TokenType.STRING, r'""".*?"""|\'\'\'.*?\'\'\'|".*?"|\'.*?\''),
        (TokenType.NUMBER, r'\d+\.?\d*'),
        (TokenType.IDENTIFIER, r'[a-zA-Z_][a-zA-Z0-9_]*'),
        (TokenType.OPERATOR, r'==|!=|<=|>=|<<|>>|\*\*|//|\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=|\*\*=|//=|->|:=|[+\-*/%=<>&|^~!]'),
        (TokenType.DELIMITER, r'[(){}\[\],.:;@]'),
        (TokenType.NEWLINE, r'\n'),
        (TokenType.WHITESPACE, r'[ \t]+'),
    ]
    
    def __init__(self):
        self.identifier_dfa = IdentifierDFA()
        self.tokens: List[Token] = []
        self.automata_traces: List[Dict[str, Any]] = []
        
    def tokenize(self, code: str) -> List[Token]:
        """Tokenize Python code into tokens"""
        self.tokens = []
        self.automata_traces = []
        
        lines = code.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            column = 1
            pos = 0
            
            while pos < len(line):
                matched = False
                
                # Try each token pattern
                for token_type, pattern in self.TOKEN_PATTERNS:
                    regex = re.compile(pattern)
                    match = regex.match(line, pos)
                    
                    if match:
                        value = match.group(0)
                        
                        # Special handling for identifiers vs keywords
                        if token_type == TokenType.IDENTIFIER and value in self.KEYWORDS:
                            token_type = TokenType.KEYWORD
                        
                        token = Token(token_type, value, line_num, column)
                        self.tokens.append(token)
                        
                        # Demonstrate DFA for identifiers
                        if token_type == TokenType.IDENTIFIER:
                            is_valid, trace = self.identifier_dfa.process_string(value)
                            self.automata_traces.append({
                                'token': value,
                                'type': 'IDENTIFIER_DFA',
                                'accepted': is_valid,
                                'trace': trace,
                                'line': line_num,
                                'column': column
                            })
                        
                        pos = match.end()
                        column += len(value)
                        matched = True
                        break
                
                if not matched:
                    # Unknown character
                    char = line[pos]
                    token = Token(TokenType.UNKNOWN, char, line_num, column)
                    self.tokens.append(token)
                    pos += 1
                    column += 1
        
        return self.tokens
    
    def get_analysis(self) -> Dict[str, Any]:
        """Get comprehensive lexical analysis"""
        if not self.tokens:
            return {}
        
        # Token statistics
        total_tokens = len(self.tokens)
        token_distribution = {}
        for token in self.tokens:
            token_type = token.type.value
            token_distribution[token_type] = token_distribution.get(token_type, 0) + 1
        
        # Identifier analysis
        identifiers = [t.value for t in self.tokens if t.type == TokenType.IDENTIFIER]
        unique_identifiers = set(identifiers)
        lexical_diversity = len(unique_identifiers) / len(identifiers) if identifiers else 0
        
        # Keywords analysis
        keywords = [t.value for t in self.tokens if t.type == TokenType.KEYWORD]
        keyword_distribution = {}
        for keyword in keywords:
            keyword_distribution[keyword] = keyword_distribution.get(keyword, 0) + 1
        
        # Complexity metrics
        operators = [t.value for t in self.tokens if t.type == TokenType.OPERATOR]
        numbers = [t.value for t in self.tokens if t.type == TokenType.NUMBER]
        strings = [t.value for t in self.tokens if t.type == TokenType.STRING]
        
        return {
            'total_tokens': total_tokens,
            'token_distribution': token_distribution,
            'unique_identifiers': list(unique_identifiers),
            'identifier_count': len(identifiers),
            'unique_identifier_count': len(unique_identifiers),
            'lexical_diversity': round(lexical_diversity, 3),
            'keyword_distribution': keyword_distribution,
            'operator_count': len(operators),
            'number_count': len(numbers),
            'string_count': len(strings),
            'automata_analysis': self._convert_traces_to_states()[:20]  # Show first 20 state transitions
        }
    
    def get_tokens_by_type(self, token_type: TokenType) -> List[Token]:
        """Get all tokens of a specific type"""
        return [token for token in self.tokens if token.type == token_type]
    
    def _convert_traces_to_states(self) -> List[Dict[str, Any]]:
        """Convert DFA traces to simple state transitions for frontend display"""
        states = []
        state_counter = 0
        
        for trace in self.automata_traces:
            token = trace.get('token', '')
            token_type = trace.get('type', 'UNKNOWN')
            accepted = trace.get('accepted', False)
            
            # Generate simple state transitions for each character in the token
            for i, char in enumerate(token):
                states.append({
                    'state_id': state_counter,
                    'input_char': char,
                    'next_state': state_counter + 1,
                    'is_accepting': i == len(token) - 1 and accepted,
                    'token_type': token_type
                })
                state_counter += 1
            
            # Add final transition to reset state
            if token:
                state_counter += 1
                
        return states

    def demonstrate_dfa(self, identifier: str) -> Dict[str, Any]:
        """Demonstrate DFA processing for a specific identifier"""
        is_valid, trace = self.identifier_dfa.process_string(identifier)
        return {
            'identifier': identifier,
            'is_valid_identifier': is_valid,
            'dfa_trace': trace,
            'explanation': 'DFA accepts identifiers starting with letter/underscore, followed by letters/digits/underscores'
        }