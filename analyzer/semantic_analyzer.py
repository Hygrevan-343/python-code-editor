"""
Semantic Analyzer using PDA (Push-Down Automata) concepts
Demonstrates bracket matching, flow analysis, and complexity metrics
"""

import ast
import re
from typing import Dict, Any, List, Tuple, Optional, Set
from collections import defaultdict, deque
from dataclasses import dataclass


@dataclass
class BracketMatch:
    """Represents a bracket matching result"""
    opening: str
    closing: str
    opening_pos: int
    closing_pos: int
    line_start: int
    line_end: int


class BracketMatchingPDA:
    """Push-Down Automata for bracket matching"""
    
    BRACKET_PAIRS = {
        '(': ')',
        '[': ']',
        '{': '}',
        '"': '"',
        "'": "'"
    }
    
    def __init__(self):
        self.stack = []
        self.matches = []
        self.errors = []
        self.trace = []
        
    def process_code(self, code: str) -> Dict[str, Any]:
        """Process code through PDA for bracket matching"""
        self.stack = []
        self.matches = []
        self.errors = []
        self.trace = []
        
        lines = code.split('\n')
        in_string = False
        string_char = None
        
        for line_num, line in enumerate(lines, 1):
            for col_num, char in enumerate(line):
                # Handle string literals (don't match brackets inside strings)
                if char in ['"', "'"] and not in_string:
                    in_string = True
                    string_char = char
                    self.stack.append((char, line_num, col_num, 'string'))
                    self.trace.append(f"Push string delimiter '{char}' at line {line_num}, col {col_num}")
                elif char == string_char and in_string:
                    if self.stack and self.stack[-1][0] == char:
                        opener = self.stack.pop()
                        self.matches.append(BracketMatch(
                            opener[0], char, opener[2], col_num, opener[1], line_num
                        ))
                        self.trace.append(f"Match string delimiter '{char}' at line {line_num}, col {col_num}")
                    in_string = False
                    string_char = None
                
                elif not in_string:
                    if char in self.BRACKET_PAIRS:
                        # Opening bracket
                        self.stack.append((char, line_num, col_num, 'bracket'))
                        self.trace.append(f"Push '{char}' at line {line_num}, col {col_num}")
                    
                    elif char in self.BRACKET_PAIRS.values():
                        # Closing bracket
                        if self.stack:
                            top = self.stack[-1]
                            if (top[3] == 'bracket' and 
                                self.BRACKET_PAIRS.get(top[0]) == char):
                                # Matching pair
                                opener = self.stack.pop()
                                self.matches.append(BracketMatch(
                                    opener[0], char, opener[2], col_num, opener[1], line_num
                                ))
                                self.trace.append(f"Match '{opener[0]}{char}' at line {line_num}, col {col_num}")
                            else:
                                # Mismatched bracket
                                self.errors.append({
                                    'type': 'mismatch',
                                    'char': char,
                                    'line': line_num,
                                    'column': col_num,
                                    'expected': self.BRACKET_PAIRS.get(top[0], 'unknown'),
                                    'stack_top': top[0]
                                })
                                self.trace.append(f"Error: Mismatch '{char}' at line {line_num}, col {col_num}")
                        else:
                            # Unmatched closing bracket
                            self.errors.append({
                                'type': 'unmatched_closing',
                                'char': char,
                                'line': line_num,
                                'column': col_num
                            })
                            self.trace.append(f"Error: Unmatched closing '{char}' at line {line_num}, col {col_num}")
        
        # Check for unmatched opening brackets
        while self.stack:
            opener = self.stack.pop()
            if opener[3] == 'bracket':
                self.errors.append({
                    'type': 'unmatched_opening',
                    'char': opener[0],
                    'line': opener[1],
                    'column': opener[2]
                })
        
        return {
            'is_balanced': len(self.errors) == 0,
            'total_matches': len(self.matches),
            'total_errors': len(self.errors),
            'matches': self.matches,
            'errors': self.errors,
            'pda_trace': self.trace[:20]  # Show first 20 steps
        }


class VariableFlowAnalyzer:
    """Analyze variable usage patterns and flow"""
    
    def __init__(self):
        self.variables = defaultdict(list)
        self.scopes = []
        self.current_scope = 'global'
        
    def analyze_variables(self, tree: ast.AST) -> Dict[str, Any]:
        """Analyze variable definitions and usage"""
        self.variables = defaultdict(list)
        self.scopes = ['global']
        self.current_scope = 'global'
        
        self._walk_for_variables(tree)
        
        # Analyze patterns
        undefined_vars = []
        unused_vars = []
        variable_stats = {}
        
        for var_name, usages in self.variables.items():
            definitions = [u for u in usages if u['type'] == 'definition']
            references = [u for u in usages if u['type'] == 'reference']
            
            variable_stats[var_name] = {
                'definition_count': len(definitions),
                'reference_count': len(references),
                'first_line': min(u['line'] for u in usages) if usages else 0,
                'last_line': max(u['line'] for u in usages) if usages else 0,
                'scopes': list(set(u['scope'] for u in usages))
            }
            
            if not definitions and references:
                undefined_vars.append(var_name)
            elif definitions and not references:
                unused_vars.append(var_name)
        
        return {
            'total_variables': len(self.variables),
            'variable_stats': variable_stats,
            'undefined_variables': undefined_vars,
            'unused_variables': unused_vars,
            'scopes_detected': list(set(self.scopes))
        }
    
    def _walk_for_variables(self, node: ast.AST, depth: int = 0):
        """Walk AST to find variable definitions and usages"""
        # Track scope changes
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            old_scope = self.current_scope
            self.current_scope = node.name
            self.scopes.append(self.current_scope)
            
            # Process function/class body
            for child in ast.iter_child_nodes(node):
                self._walk_for_variables(child, depth + 1)
            
            self.current_scope = old_scope
            return
        
        # Variable assignments (definitions)
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.variables[target.id].append({
                        'type': 'definition',
                        'line': node.lineno,
                        'scope': self.current_scope,
                        'context': 'assignment'
                    })
        
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            self.variables[node.target.id].append({
                'type': 'definition',
                'line': node.lineno,
                'scope': self.current_scope,
                'context': 'augmented_assignment'
            })
        
        # Variable references
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            self.variables[node.id].append({
                'type': 'reference',
                'line': node.lineno,
                'scope': self.current_scope,
                'context': 'usage'
            })
        
        # Continue walking
        for child in ast.iter_child_nodes(node):
            self._walk_for_variables(child, depth + 1)


class SemanticAnalyzer:
    """Main semantic analyzer using PDA and flow analysis concepts"""
    
    def __init__(self):
        self.bracket_pda = BracketMatchingPDA()
        self.variable_analyzer = VariableFlowAnalyzer()
        
    def analyze(self, code: str, ast_tree: Optional[ast.AST] = None) -> Dict[str, Any]:
        """Perform comprehensive semantic analysis"""
        results = {}
        
        # PDA-based bracket matching
        bracket_analysis = self.bracket_pda.process_code(code)
        results['bracket_matching'] = bracket_analysis
        
        # Variable flow analysis (requires AST)
        if ast_tree:
            variable_analysis = self.variable_analyzer.analyze_variables(ast_tree)
            results['variable_flow'] = variable_analysis
            
            # Additional semantic checks
            results['semantic_issues'] = self._find_semantic_issues(ast_tree)
            results['code_quality'] = self._assess_code_quality(ast_tree, code)
        
        # Code structure analysis
        results['code_structure'] = self._analyze_code_structure(code)
        
        return results
    
    def _find_semantic_issues(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Find potential semantic issues"""
        issues = []
        
        for node in ast.walk(tree):
            # Empty function/class bodies
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    issues.append({
                        'type': 'empty_body',
                        'construct': type(node).__name__,
                        'name': node.name,
                        'line': node.lineno,
                        'severity': 'warning'
                    })
            
            # Unreachable code after return
            elif isinstance(node, ast.Return):
                # Check if there are more statements after return in the same block
                parent = getattr(node, 'parent', None)
                if parent and hasattr(parent, 'body'):
                    try:
                        return_index = parent.body.index(node)
                        if return_index < len(parent.body) - 1:
                            issues.append({
                                'type': 'unreachable_code',
                                'line': node.lineno,
                                'severity': 'warning'
                            })
                    except ValueError:
                        pass
            
            # Bare except clauses
            elif isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    issues.append({
                        'type': 'bare_except',
                        'line': node.lineno,
                        'severity': 'warning'
                    })
        
        return issues
    
    def _assess_code_quality(self, tree: ast.AST, code: str) -> Dict[str, Any]:
        """Assess overall code quality"""
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Calculate metrics
        total_lines = len(lines)
        code_lines = len(non_empty_lines)
        comment_lines = len([line for line in lines if line.strip().startswith('#')])
        blank_lines = total_lines - code_lines - comment_lines
        
        # Docstring analysis
        docstring_count = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
                if ast.get_docstring(node):
                    docstring_count += 1
        
        # Complexity indicators
        nested_depth = self._calculate_nesting_depth(tree)
        
        return {
            'total_lines': total_lines,
            'code_lines': code_lines,
            'comment_lines': comment_lines,
            'blank_lines': blank_lines,
            'comment_ratio': round(comment_lines / max(code_lines, 1), 3),
            'docstring_count': docstring_count,
            'max_nesting_depth': nested_depth,
            'average_line_length': round(sum(len(line) for line in non_empty_lines) / max(len(non_empty_lines), 1), 1)
        }
    
    def _calculate_nesting_depth(self, tree: ast.AST) -> int:
        """Calculate maximum nesting depth"""
        max_depth = 0
        
        def walk_depth(node, current_depth=0):
            nonlocal max_depth
            max_depth = max(max_depth, current_depth)
            
            # Nodes that increase nesting depth
            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.With,
                               ast.FunctionDef, ast.ClassDef, ast.AsyncFor, ast.AsyncWith)):
                current_depth += 1
            
            for child in ast.iter_child_nodes(node):
                walk_depth(child, current_depth)
        
        walk_depth(tree)
        return max_depth
    
    def _analyze_code_structure(self, code: str) -> Dict[str, Any]:
        """Analyze code structure patterns"""
        lines = code.split('\n')
        
        # Indentation analysis
        indentations = []
        for line in lines:
            if line.strip():
                indent = len(line) - len(line.lstrip())
                indentations.append(indent)
        
        # Pattern analysis
        function_defs = len(re.findall(r'^\s*def\s+\w+', code, re.MULTILINE))
        class_defs = len(re.findall(r'^\s*class\s+\w+', code, re.MULTILINE))
        import_statements = len(re.findall(r'^\s*(import|from)\s+', code, re.MULTILINE))
        
        return {
            'function_definitions': function_defs,
            'class_definitions': class_defs,
            'import_statements': import_statements,
            'max_indentation': max(indentations) if indentations else 0,
            'indentation_levels': len(set(indentations)) if indentations else 0,
            'uses_consistent_indentation': len(set(i for i in indentations if i > 0)) <= 1 if indentations else True
        }