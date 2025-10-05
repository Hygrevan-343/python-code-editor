"""
Analyzer Package for Code Analysis using Formal Language & Automata Theory

This package provides comprehensive code analysis using:
- Lexical Analysis (DFA-based tokenization)
- Syntax Analysis (CFG via Python AST)
- Semantic Analysis (PDA concepts for bracket matching, complexity)
- Report Generation (Markdown output)
"""

from .code_analyzer import CodeAnalyzer
from .lexical_analyzer import LexicalAnalyzer
from .syntax_analyzer import SyntaxAnalyzer
from .semantic_analyzer import SemanticAnalyzer
from .report_generator import ReportGenerator

__all__ = [
    'CodeAnalyzer',
    'LexicalAnalyzer', 
    'SyntaxAnalyzer',
    'SemanticAnalyzer',
    'ReportGenerator'
]

__version__ = '1.0.0'