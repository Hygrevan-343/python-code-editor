"""
Syntax Analyzer using Context-Free Grammar (CFG) concepts via Python AST
Demonstrates CFG rules and AST structure analysis
"""

import ast
from typing import Dict, Any, List, Optional, Set
from collections import defaultdict, Counter


class SyntaxAnalyzer:
    """Syntax analyzer using Python AST to demonstrate CFG concepts"""
    
    # CFG rule mappings for Python constructs
    CFG_RULES = {
        'Module': 'program → statements',
        'FunctionDef': 'function_def → "def" IDENTIFIER "(" parameters ")" ":" suite',
        'AsyncFunctionDef': 'async_function_def → "async" "def" IDENTIFIER "(" parameters ")" ":" suite',
        'ClassDef': 'class_def → "class" IDENTIFIER ["(" arguments ")"] ":" suite',
        'Return': 'return_stmt → "return" [expression]',
        'Delete': 'del_stmt → "del" target_list',
        'Assign': 'assignment → target_list "=" expression_list',
        'AugAssign': 'aug_assignment → target augop expression',
        'AnnAssign': 'ann_assignment → target ":" expression ["=" expression]',
        'For': 'for_stmt → "for" target_list "in" expression_list ":" suite ["else" ":" suite]',
        'AsyncFor': 'async_for_stmt → "async" "for" target_list "in" expression_list ":" suite ["else" ":" suite]',
        'While': 'while_stmt → "while" expression ":" suite ["else" ":" suite]',
        'If': 'if_stmt → "if" expression ":" suite ("elif" expression ":" suite)* ["else" ":" suite]',
        'With': 'with_stmt → "with" with_item ("," with_item)* ":" suite',
        'AsyncWith': 'async_with_stmt → "async" "with" with_item ("," with_item)* ":" suite',
        'Raise': 'raise_stmt → "raise" [expression ["from" expression]]',
        'Try': 'try_stmt → "try" ":" suite (except_clause ":" suite)+ ["else" ":" suite] ["finally" ":" suite] | "try" ":" suite "finally" ":" suite',
        'Assert': 'assert_stmt → "assert" expression ["," expression]',
        'Import': 'import_stmt → "import" module_as_names',
        'ImportFrom': 'from_import_stmt → "from" relative_module "import" import_as_names',
        'Global': 'global_stmt → "global" identifier_list',
        'Nonlocal': 'nonlocal_stmt → "nonlocal" identifier_list',
        'Expr': 'expression_stmt → expression',
        'Pass': 'pass_stmt → "pass"',
        'Break': 'break_stmt → "break"',
        'Continue': 'continue_stmt → "continue"',
        'BoolOp': 'bool_op → expression ("and" | "or") expression',
        'BinOp': 'binary_op → expression operator expression',
        'UnaryOp': 'unary_op → unary_operator expression',
        'Lambda': 'lambda → "lambda" [parameters] ":" expression',
        'IfExp': 'conditional_expr → expression "if" expression "else" expression',
        'Dict': 'dict_literal → "{" [key_datum_list] "}"',
        'Set': 'set_literal → "{" expression_list "}"',
        'ListComp': 'list_comprehension → "[" expression comp_for "]"',
        'SetComp': 'set_comprehension → "{" expression comp_for "}"',
        'DictComp': 'dict_comprehension → "{" key_datum comp_for "}"',
        'GeneratorExp': 'generator_expr → "(" expression comp_for ")"',
        'Await': 'await_expr → "await" expression',
        'Yield': 'yield_expr → "yield" [expression_list]',
        'YieldFrom': 'yield_from_expr → "yield" "from" expression',
        'Compare': 'comparison → expression (comp_operator expression)+',
        'Call': 'call → expression "(" [argument_list] ")"',
        'Attribute': 'attribute_ref → expression "." identifier',
        'Subscript': 'subscription → expression "[" expression_list "]"',
        'Starred': 'starred_expr → "*" expression',
        'Name': 'identifier → IDENTIFIER',
        'List': 'list_literal → "[" [expression_list] "]"',
        'Tuple': 'tuple_literal → "(" [expression_list] ")"',
        'Constant': 'literal → NUMBER | STRING | "True" | "False" | "None"'
    }
    
    def __init__(self):
        self.ast_tree: Optional[ast.AST] = None
        self.analysis_results: Dict[str, Any] = {}
        self.grammar_rules_used: Set[str] = set()
        self.node_counts: Dict[str, int] = defaultdict(int)
        self.functions: List[Dict[str, Any]] = []
        self.classes: List[Dict[str, Any]] = []
        self.control_structures: List[Dict[str, Any]] = []
        
    def parse(self, code: str) -> bool:
        """Parse code into AST"""
        try:
            self.ast_tree = ast.parse(code)
            return True
        except SyntaxError as e:
            self.analysis_results['syntax_error'] = {
                'message': str(e),
                'line': e.lineno,
                'column': e.offset,
                'text': e.text
            }
            return False
        except Exception as e:
            self.analysis_results['parse_error'] = str(e)
            return False
    
    def analyze(self, code: str) -> Dict[str, Any]:
        """Perform comprehensive syntax analysis"""
        if not self.parse(code):
            return self.analysis_results
        
        # Walk the AST and collect information
        self._walk_ast(self.ast_tree)
        
        # Calculate metrics
        ast_metrics = self._calculate_ast_metrics()
        grammar_analysis = self._analyze_grammar_rules()
        structure_analysis = self._analyze_structure()
        complexity_analysis = self._analyze_complexity()
        
        self.analysis_results.update({
            'ast_structure': ast_metrics,
            'grammar_rules_used': grammar_analysis,
            'control_flow_analysis': structure_analysis,
            'function_analysis': self._analyze_functions(),
            'class_analysis': self._analyze_classes(),
            'complexity_metrics': complexity_analysis,
            'ast_summary': self._create_ast_summary()
        })
        
        return self.analysis_results
    
    def _create_ast_summary(self) -> Dict[str, Any]:
        """Create a simplified AST representation for frontend display"""
        if not self.ast_tree:
            return {}
        
        def ast_node_to_dict(node: ast.AST) -> Dict[str, Any]:
            """Convert AST node to dictionary representation"""
            result = {
                'type': type(node).__name__,
                'value': None,
                'children': []
            }
            
            # Add specific values for different node types
            if isinstance(node, ast.Name):
                result['value'] = node.id
            elif isinstance(node, ast.Constant):
                result['value'] = repr(node.value)
            elif isinstance(node, ast.FunctionDef):
                result['value'] = node.name
            elif isinstance(node, ast.ClassDef):
                result['value'] = node.name
            elif isinstance(node, ast.Attribute):
                result['value'] = node.attr
            elif isinstance(node, ast.BinOp):
                op_map = {
                    ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/',
                    ast.Mod: '%', ast.Pow: '**', ast.FloorDiv: '//'
                }
                result['value'] = op_map.get(type(node.op), str(type(node.op).__name__))
            elif isinstance(node, ast.UnaryOp):
                op_map = {ast.UAdd: '+', ast.USub: '-', ast.Not: 'not', ast.Invert: '~'}
                result['value'] = op_map.get(type(node.op), str(type(node.op).__name__))
            elif isinstance(node, ast.Compare):
                if node.ops:
                    op_map = {
                        ast.Eq: '==', ast.NotEq: '!=', ast.Lt: '<', ast.LtE: '<=',
                        ast.Gt: '>', ast.GtE: '>=', ast.Is: 'is', ast.IsNot: 'is not',
                        ast.In: 'in', ast.NotIn: 'not in'
                    }
                    result['value'] = op_map.get(type(node.ops[0]), str(type(node.ops[0]).__name__))
            
            # Process children (limit depth to avoid too much data)
            for child in ast.iter_child_nodes(node):
                result['children'].append(ast_node_to_dict(child))
            
            return result
        
        return ast_node_to_dict(self.ast_tree)
    
    def _walk_ast(self, node: ast.AST, depth: int = 0):
        """Walk AST and collect node information"""
        node_type = type(node).__name__
        self.node_counts[node_type] += 1
        self.grammar_rules_used.add(node_type)
        
        # Collect specific constructs
        if isinstance(node, ast.FunctionDef):
            self._analyze_function(node)
        elif isinstance(node, ast.AsyncFunctionDef):
            self._analyze_function(node, is_async=True)
        elif isinstance(node, ast.ClassDef):
            self._analyze_class(node)
        elif isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
            self._analyze_control_structure(node)
        
        # Recursively process children
        for child in ast.iter_child_nodes(node):
            self._walk_ast(child, depth + 1)
    
    def _analyze_function(self, node: ast.FunctionDef, is_async: bool = False):
        """Analyze function definition"""
        func_info = {
            'name': node.name,
            'line': node.lineno,
            'is_async': is_async,
            'args': [arg.arg for arg in node.args.args],
            'arg_count': len(node.args.args),
            'has_defaults': len(node.args.defaults) > 0,
            'has_varargs': node.args.vararg is not None,
            'has_kwargs': node.args.kwarg is not None,
            'decorator_count': len(node.decorator_list),
            'body_statements': len(node.body),
            'docstring': ast.get_docstring(node)
        }
        
        # Check for return statements
        returns = []
        for stmt in ast.walk(node):
            if isinstance(stmt, ast.Return):
                returns.append(stmt.lineno)
        func_info['return_statements'] = returns
        func_info['return_count'] = len(returns)
        
        self.functions.append(func_info)
    
    def _analyze_class(self, node: ast.ClassDef):
        """Analyze class definition"""
        methods = []
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                methods.append({
                    'name': item.name,
                    'line': item.lineno,
                    'is_private': item.name.startswith('_'),
                    'is_magic': item.name.startswith('__') and item.name.endswith('__')
                })
        
        class_info = {
            'name': node.name,
            'line': node.lineno,
            'bases': [self._get_name(base) for base in node.bases],
            'base_count': len(node.bases),
            'decorator_count': len(node.decorator_list),
            'methods': methods,
            'method_count': len(methods),
            'body_statements': len(node.body),
            'docstring': ast.get_docstring(node)
        }
        
        self.classes.append(class_info)
    
    def _analyze_control_structure(self, node: ast.AST):
        """Analyze control flow structures"""
        control_info = {
            'type': type(node).__name__,
            'line': node.lineno,
        }
        
        if isinstance(node, ast.If):
            control_info.update({
                'has_else': any(isinstance(stmt, ast.If) for stmt in getattr(node, 'orelse', [])),
                'elif_count': len([stmt for stmt in getattr(node, 'orelse', []) if isinstance(stmt, ast.If)])
            })
        elif isinstance(node, (ast.For, ast.While)):
            control_info['has_else'] = len(getattr(node, 'orelse', [])) > 0
        elif isinstance(node, ast.Try):
            control_info.update({
                'except_count': len(node.handlers),
                'has_else': len(node.orelse) > 0,
                'has_finally': len(node.finalbody) > 0
            })
        
        self.control_structures.append(control_info)
    
    def _get_name(self, node):
        """Extract name from AST node"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        else:
            return str(node)
    
    def _calculate_ast_metrics(self) -> Dict[str, Any]:
        """Calculate AST structure metrics"""
        if not self.ast_tree:
            return {}
        
        # Calculate depth
        max_depth = self._calculate_max_depth(self.ast_tree)
        total_nodes = sum(self.node_counts.values())
        
        return {
            'max_depth': max_depth,
            'total_nodes': total_nodes,
            'node_distribution': dict(self.node_counts),
            'unique_node_types': len(self.node_counts)
        }
    
    def _calculate_max_depth(self, node: ast.AST, current_depth: int = 0) -> int:
        """Calculate maximum AST depth"""
        max_child_depth = current_depth
        for child in ast.iter_child_nodes(node):
            child_depth = self._calculate_max_depth(child, current_depth + 1)
            max_child_depth = max(max_child_depth, child_depth)
        return max_child_depth
    
    def _analyze_grammar_rules(self) -> Dict[str, Any]:
        """Analyze CFG rules used"""
        rules_used = []
        for node_type in self.grammar_rules_used:
            if node_type in self.CFG_RULES:
                rules_used.append({
                    'node_type': node_type,
                    'cfg_rule': self.CFG_RULES[node_type],
                    'count': self.node_counts[node_type]
                })
        
        return {
            'total_rule_types': len(rules_used),
            'rules': sorted(rules_used, key=lambda x: x['count'], reverse=True)
        }
    
    def _analyze_structure(self) -> Dict[str, Any]:
        """Analyze control flow structure"""
        loop_count = self.node_counts.get('For', 0) + self.node_counts.get('While', 0)
        conditional_count = self.node_counts.get('If', 0)
        
        return {
            'total_control_structures': len(self.control_structures),
            'loop_count': loop_count,
            'conditional_count': conditional_count,
            'try_except_count': self.node_counts.get('Try', 0),
            'with_statement_count': self.node_counts.get('With', 0),
            'control_structures': self.control_structures
        }
    
    def _analyze_functions(self) -> Dict[str, Any]:
        """Analyze function definitions"""
        if not self.functions:
            return {'function_count': 0, 'functions': []}
        
        avg_args = sum(f['arg_count'] for f in self.functions) / len(self.functions)
        avg_body_statements = sum(f['body_statements'] for f in self.functions) / len(self.functions)
        
        return {
            'function_count': len(self.functions),
            'async_function_count': sum(1 for f in self.functions if f['is_async']),
            'average_arguments': round(avg_args, 2),
            'average_body_statements': round(avg_body_statements, 2),
            'functions_with_docstrings': sum(1 for f in self.functions if f['docstring']),
            'functions': self.functions
        }
    
    def _analyze_classes(self) -> Dict[str, Any]:
        """Analyze class definitions"""
        if not self.classes:
            return {'class_count': 0, 'classes': []}
        
        total_methods = sum(c['method_count'] for c in self.classes)
        avg_methods = total_methods / len(self.classes) if self.classes else 0
        
        return {
            'class_count': len(self.classes),
            'total_methods': total_methods,
            'average_methods_per_class': round(avg_methods, 2),
            'classes_with_inheritance': sum(1 for c in self.classes if c['base_count'] > 0),
            'classes_with_docstrings': sum(1 for c in self.classes if c['docstring']),
            'classes': self.classes
        }
    
    def _analyze_complexity(self) -> Dict[str, Any]:
        """Calculate basic complexity metrics"""
        # Simple cyclomatic complexity estimation
        complexity_nodes = ['If', 'For', 'While', 'Try', 'ExceptHandler', 'With']
        cyclomatic_complexity = 1  # Base complexity
        
        for node_type in complexity_nodes:
            cyclomatic_complexity += self.node_counts.get(node_type, 0)
        
        # Additional complexity factors
        lambda_count = self.node_counts.get('Lambda', 0)
        comprehension_count = (self.node_counts.get('ListComp', 0) + 
                             self.node_counts.get('DictComp', 0) + 
                             self.node_counts.get('SetComp', 0) + 
                             self.node_counts.get('GeneratorExp', 0))
        
        return {
            'cyclomatic_complexity': cyclomatic_complexity,
            'lambda_expressions': lambda_count,
            'comprehensions': comprehension_count,
            'total_expressions': self.node_counts.get('Expr', 0),
            'assignment_count': self.node_counts.get('Assign', 0) + self.node_counts.get('AugAssign', 0)
        }