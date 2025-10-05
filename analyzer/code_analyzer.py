"""
Main Code Analyzer - Orchestrates all analysis components
Coordinates Lexical, Syntax, and Semantic analysis using Formal Language Theory
"""

import ast
from typing import Dict, Any, Optional, Tuple
from .lexical_analyzer import LexicalAnalyzer
from .syntax_analyzer import SyntaxAnalyzer
from .semantic_analyzer import SemanticAnalyzer
from .report_generator import ReportGenerator


class CodeAnalyzer:
    """Main orchestrator for comprehensive code analysis"""
    
    def __init__(self, output_dir: str = "static/downloads"):
        self.lexical_analyzer = LexicalAnalyzer()
        self.syntax_analyzer = SyntaxAnalyzer()
        self.semantic_analyzer = SemanticAnalyzer()
        self.report_generator = ReportGenerator(output_dir)
        
        self.last_analysis: Optional[Dict[str, Any]] = None
        self.last_code: Optional[str] = None
    
    def analyze_code(self, code: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Perform comprehensive code analysis
        
        Returns:
            Tuple of (success: bool, results: Dict[str, Any])
        """
        if not code or not code.strip():
            return False, {'error': 'No code provided for analysis'}
        
        try:
            results = {
                'code_info': {
                    'length': len(code),
                    'lines': len(code.split('\n')),
                    'non_empty_lines': len([line for line in code.split('\n') if line.strip()])
                }
            }
            
            # 1. Lexical Analysis (DFA-based tokenization)
            print("Performing lexical analysis...")
            tokens = self.lexical_analyzer.tokenize(code)
            lexical_results = self.lexical_analyzer.get_analysis()
            
            # Include raw tokens in the results for frontend display
            lexical_results['tokens'] = tokens
            
            results['lexical_analysis'] = lexical_results
            results['token_count'] = len(tokens)
            
            # 2. Syntax Analysis (CFG via AST)
            print("Performing syntax analysis...")
            syntax_results = self.syntax_analyzer.analyze(code)
            results['syntax_analysis'] = syntax_results
            
            # Check for syntax errors
            if 'syntax_error' in syntax_results:
                results['has_syntax_errors'] = True
                results['syntax_error'] = syntax_results['syntax_error']
            else:
                results['has_syntax_errors'] = False
            
            # 3. Semantic Analysis (PDA concepts + flow analysis)
            print("Performing semantic analysis...")
            semantic_results = self.semantic_analyzer.analyze(
                code, 
                self.syntax_analyzer.ast_tree
            )
            results['semantic_analysis'] = semantic_results
            
            # Overall analysis summary
            results['analysis_summary'] = self._create_analysis_summary(
                lexical_results, syntax_results, semantic_results
            )
            
            # Store for report generation
            self.last_analysis = results
            self.last_code = code
            
            return True, results
            
        except Exception as e:
            error_msg = f"Analysis failed: {str(e)}"
            print(f"Error in code analysis: {error_msg}")
            return False, {'error': error_msg}
    
    def generate_report(self, code: Optional[str] = None, filename_prefix: str = "code_analysis") -> Tuple[bool, str]:
        """
        Generate comprehensive analysis report
        
        Returns:
            Tuple of (success: bool, filename: str)
        """
        try:
            # Use provided code or last analyzed code
            target_code = code if code is not None else self.last_code
            
            if not target_code:
                return False, "No code available for report generation"
            
            # Generate comprehensive report
            filename = self.report_generator.generate_comprehensive_report(
                target_code, filename_prefix
            )
            
            return True, filename
            
        except Exception as e:
            error_msg = f"Report generation failed: {str(e)}"
            print(f"Error generating report: {error_msg}")
            return False, error_msg
    
    def _create_analysis_summary(self, lexical_results: Dict[str, Any], 
                               syntax_results: Dict[str, Any], 
                               semantic_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create a high-level analysis summary"""
        
        # Lexical summary
        lexical_summary = {
            'total_tokens': lexical_results.get('total_tokens', 0),
            'unique_identifiers': lexical_results.get('unique_identifier_count', 0),
            'lexical_diversity': lexical_results.get('lexical_diversity', 0),
            'keywords_used': len(lexical_results.get('keyword_distribution', {}))
        }
        
        # Syntax summary
        ast_structure = syntax_results.get('ast_structure', {})
        syntax_summary = {
            'ast_depth': ast_structure.get('max_depth', 0),
            'total_nodes': ast_structure.get('total_nodes', 0),
            'functions': syntax_results.get('function_analysis', {}).get('function_count', 0),
            'classes': syntax_results.get('class_analysis', {}).get('class_count', 0),
            'complexity': syntax_results.get('complexity_metrics', {}).get('cyclomatic_complexity', 1)
        }
        
        # Semantic summary
        bracket_matching = semantic_results.get('bracket_matching', {})
        semantic_summary = {
            'brackets_balanced': bracket_matching.get('is_balanced', True),
            'bracket_errors': bracket_matching.get('total_errors', 0),
            'variables_analyzed': semantic_results.get('variable_flow', {}).get('total_variables', 0),
            'semantic_issues': len(semantic_results.get('semantic_issues', []))
        }
        
        # Overall quality score (simple heuristic)
        quality_score = self._calculate_quality_score(
            lexical_results, syntax_results, semantic_results
        )
        
        return {
            'lexical': lexical_summary,
            'syntax': syntax_summary,
            'semantic': semantic_summary,
            'quality_score': quality_score,
            'overall_assessment': self._get_overall_assessment(quality_score)
        }
    
    def _calculate_quality_score(self, lexical_results: Dict[str, Any], 
                               syntax_results: Dict[str, Any], 
                               semantic_results: Dict[str, Any]) -> float:
        """Calculate a simple code quality score (0-100)"""
        score = 100.0
        
        # Deduct for syntax errors
        if syntax_results.get('has_syntax_errors', False):
            score -= 30
        
        # Deduct for bracket matching issues
        bracket_errors = semantic_results.get('bracket_matching', {}).get('total_errors', 0)
        score -= min(bracket_errors * 5, 20)
        
        # Deduct for semantic issues
        semantic_issues = len(semantic_results.get('semantic_issues', []))
        score -= min(semantic_issues * 3, 15)
        
        # Deduct for poor structure
        code_quality = semantic_results.get('code_quality', {})
        if code_quality.get('comment_ratio', 0) < 0.05:  # Less than 5% comments
            score -= 10
        
        if code_quality.get('max_nesting_depth', 0) > 5:  # Deep nesting
            score -= 10
        
        # Reward good practices
        if code_quality.get('docstring_count', 0) > 0:
            score += 5
        
        lexical_diversity = lexical_results.get('lexical_diversity', 0)
        if lexical_diversity > 0.7:  # Good variable naming diversity
            score += 5
        
        return max(0.0, min(100.0, score))
    
    def _get_overall_assessment(self, quality_score: float) -> str:
        """Get overall code quality assessment"""
        if quality_score >= 90:
            return "Excellent"
        elif quality_score >= 80:
            return "Good"
        elif quality_score >= 70:
            return "Fair"
        elif quality_score >= 60:
            return "Needs Improvement"
        else:
            return "Poor"
    
    def get_dfa_demonstration(self, identifier: str) -> Dict[str, Any]:
        """Get DFA demonstration for a specific identifier"""
        return self.lexical_analyzer.demonstrate_dfa(identifier)
    
    def get_last_analysis(self) -> Optional[Dict[str, Any]]:
        """Get the last analysis results"""
        return self.last_analysis
    
    def validate_code_syntax(self, code: str) -> Tuple[bool, Optional[str]]:
        """Quick syntax validation without full analysis"""
        try:
            ast.parse(code)
            return True, None
        except SyntaxError as e:
            return False, f"Syntax error at line {e.lineno}: {e.msg}"
        except Exception as e:
            return False, f"Parse error: {str(e)}"