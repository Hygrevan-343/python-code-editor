"""
Report Generator for Code Analysis
Generates comprehensive Markdown reports using Formal Language & Automata Theory analysis
"""

import os
import datetime
from typing import Dict, Any, Optional
from .lexical_analyzer import LexicalAnalyzer
from .syntax_analyzer import SyntaxAnalyzer
from .semantic_analyzer import SemanticAnalyzer


class ReportGenerator:
    """Generates Markdown reports from analysis results"""
    
    def __init__(self, output_dir: str = "static/downloads"):
        self.output_dir = output_dir
        self.ensure_output_dir()
        
    def ensure_output_dir(self):
        """Ensure output directory exists"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def generate_comprehensive_report(self, code: str, filename_prefix: str = "code_analysis") -> str:
        """Generate a comprehensive analysis report and cleanup old reports"""
        # Clean up old reports first to keep only the latest one
        self._cleanup_old_reports(filename_prefix)
        
        # Perform all analyses using Formal Language & Automata Theory
        lexical_analyzer = LexicalAnalyzer()
        syntax_analyzer = SyntaxAnalyzer()
        semantic_analyzer = SemanticAnalyzer()
        
        # Run comprehensive analysis pipeline
        tokens = lexical_analyzer.tokenize(code)
        lexical_results = lexical_analyzer.get_analysis()
        
        syntax_results = syntax_analyzer.analyze(code)
        semantic_results = semantic_analyzer.analyze(code, syntax_analyzer.ast_tree)
        
        # Generate timestamped report filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.md"
        filepath = os.path.join(self.output_dir, filename)
        
        report_content = self._build_report_content(
            code, lexical_results, syntax_results, semantic_results, 
            lexical_analyzer, syntax_analyzer
        )
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return filename
    
    def _build_report_content(self, code: str, lexical_results: Dict[str, Any], 
                            syntax_results: Dict[str, Any], semantic_results: Dict[str, Any],
                            lexical_analyzer: LexicalAnalyzer, syntax_analyzer: SyntaxAnalyzer) -> str:
        """Build comprehensive Markdown report with intelligent code analysis"""
        
        lines = code.split('\n')
        report_parts = []
        
        # Header
        report_parts.append(self._generate_header())
        
        # Code Overview
        report_parts.append(self._generate_code_overview(code, lines))
        
        # Intelligent Code Explanation
        report_parts.append(self._generate_intelligent_code_explanation(
            code, lexical_results, syntax_results, semantic_results, syntax_analyzer
        ))
        
        # Formal Language Analysis Summary
        report_parts.append(self._generate_concise_formal_analysis(
            lexical_results, syntax_results, semantic_results
        ))
        
        return '\n\n'.join(report_parts)
    
    def _generate_header(self) -> str:
        """Generate timestamped report header with metadata"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return f"""# Python Code Analysis Report

**Generated on:** {timestamp}  
**Analyzer Version:** 1.0.0

---"""

    def _generate_code_overview(self, code: str, lines: list) -> str:
        """Generate statistical code overview with line and character counts"""
        non_empty_lines = [line for line in lines if line.strip()]
        return f"""## 📋 Code Overview

- **Total Lines:** {len(lines)}
- **Non-empty Lines:** {len(non_empty_lines)}
- **Total Characters:** {len(code)}
- **Average Line Length:** {len(code) / max(len(lines), 1):.1f} characters"""

    def _generate_intelligent_code_explanation(self, code: str, lexical_results: Dict[str, Any], 
                                             syntax_results: Dict[str, Any], 
                                             semantic_results: Dict[str, Any],
                                             syntax_analyzer: SyntaxAnalyzer) -> str:
        """Generate intelligent explanation of what the code does"""
        
        # Analyze the code structure to understand its purpose
        functions = syntax_results.get('function_analysis', {}).get('functions', [])
        classes = syntax_results.get('class_analysis', {}).get('classes', [])
        
        explanation_parts = []
        
        # Determine the main purpose of the code
        main_purpose = self._determine_code_purpose(code, functions, classes, lexical_results)
        explanation_parts.append(f"**What This Code Does:**\n{main_purpose}")
        
        # Explain functions if present
        if functions:
            func_explanations = self._explain_functions(functions, code)
            explanation_parts.append(f"**Function Analysis:**\n{func_explanations}")
        
        # Explain classes if present
        if classes:
            class_explanations = self._explain_classes(classes, code)
            explanation_parts.append(f"**Class Analysis:**\n{class_explanations}")
        
        # Explain the execution flow
        execution_flow = self._explain_execution_flow(code, syntax_results)
        if execution_flow:
            explanation_parts.append(f"**Execution Flow:**\n{execution_flow}")
        
        # Identify key variables and their roles
        variable_roles = self._explain_variable_roles(code, semantic_results)
        if variable_roles:
            explanation_parts.append(f"**Key Variables:**\n{variable_roles}")
        
        return '\n\n'.join(explanation_parts)
    
    def _determine_code_purpose(self, code: str, functions: list, classes: list, lexical_results: Dict[str, Any]) -> str:
        """Determine the main purpose of the code by analyzing patterns"""
        
        # Check for common patterns in comments
        comments = [line.strip() for line in code.split('\n') if line.strip().startswith('#')]
        if comments:
            first_comment = comments[0].replace('#', '').strip()
            if first_comment:
                return f"This code is designed to {first_comment.lower()}."
        
        # Analyze function names and keywords to infer purpose
        keywords = lexical_results.get('keyword_distribution', {})
        identifiers = lexical_results.get('unique_identifiers', [])
        
        # Pattern matching for common purposes
        if any(name in ['interest', 'simple', 'compound'] for name in identifiers):
            return "This code calculates financial interest (simple or compound interest calculation)."
        
        if any(name in ['area', 'perimeter', 'volume', 'radius'] for name in identifiers):
            return "This code performs geometric calculations (area, perimeter, or volume computations)."
        
        if any(name in ['sort', 'search', 'find', 'array', 'list'] for name in identifiers):
            return "This code implements data structure operations (sorting, searching, or list manipulation)."
        
        if any(name in ['factorial', 'fibonacci', 'prime'] for name in identifiers):
            return "This code implements mathematical algorithms or number theory operations."
        
        if functions:
            main_func = functions[0]['name']
            return f"This code defines and executes a function '{main_func}' that processes input parameters and returns a computed result."
        
        if classes:
            main_class = classes[0]['name'] 
            return f"This code defines a class '{main_class}' for object-oriented programming implementation."
        
        # Default analysis based on structure
        if 'print' in identifiers:
            return "This code performs computations and displays results to the user."
        
        return "This code defines variables, performs calculations, and demonstrates basic Python programming concepts."
    
    def _explain_functions(self, functions: list, code: str) -> str:
        """Explain what each function does"""
        explanations = []
        
        for func in functions:
            name = func['name']
            args = func['args']
            
            # Analyze function body to understand what it does
            lines = code.split('\n')
            func_purpose = self._analyze_function_purpose(name, args, lines)
            
            explanation = f"- **`{name}({', '.join(args)})`**: {func_purpose}"
            explanations.append(explanation)
        
        return '\n'.join(explanations)
    
    def _analyze_function_purpose(self, func_name: str, args: list, code_lines: list) -> str:
        """Analyze what a specific function does based on its content"""
        
        # Look for the function definition and its body
        in_function = False
        function_lines = []
        
        for line in code_lines:
            if f"def {func_name}" in line:
                in_function = True
                continue
            elif in_function:
                if line.strip() and not line.startswith(' ') and not line.startswith('\t'):
                    break
                if line.strip():
                    function_lines.append(line.strip())
        
        function_body = ' '.join(function_lines).lower()
        
        # Pattern matching for common function purposes
        if any(op in function_body for op in ['*', '/', '+', '-', '%', '**']):
            if len(args) >= 2:
                return f"Performs mathematical calculations using parameters {', '.join(args)} and returns the computed result"
            else:
                return "Performs mathematical calculations and returns the result"
        
        if 'return' in function_body:
            return f"Takes {len(args)} parameter{'s' if len(args) != 1 else ''} ({', '.join(args)}) and returns a processed value"
        
        if 'print' in function_body:
            return f"Processes input parameters {', '.join(args)} and displays output"
        
        return f"Processes {len(args)} parameter{'s' if len(args) != 1 else ''} and performs operations on them"
    
    def _explain_classes(self, classes: list, code: str) -> str:
        """Explain what each class does"""
        explanations = []
        
        for cls in classes:
            name = cls['name']
            methods = cls.get('methods', [])
            
            explanation = f"- **`{name}`**: Class with {len(methods)} method{'s' if len(methods) != 1 else ''}"
            if methods:
                method_names = [m['name'] for m in methods]
                explanation += f" ({', '.join(method_names)})"
            
            explanations.append(explanation)
        
        return '\n'.join(explanations)
    
    def _explain_execution_flow(self, code: str, syntax_results: Dict[str, Any]) -> str:
        """Explain how the code executes step by step"""
        
        lines = [line.strip() for line in code.split('\n') if line.strip() and not line.startswith('#')]
        
        if len(lines) <= 1:
            return ""
        
        steps = []
        step_num = 1
        
        for line in lines:
            if line.startswith('def '):
                steps.append(f"{step_num}. **Function Definition**: Defines a function with its parameters and logic")
            elif line.startswith('class '):
                steps.append(f"{step_num}. **Class Definition**: Creates a class structure")
            elif '=' in line and not line.startswith('def') and not '==' in line:
                var_name = line.split('=')[0].strip()
                if ',' in var_name:
                    steps.append(f"{step_num}. **Variable Assignment**: Assigns values to multiple variables simultaneously")
                else:
                    steps.append(f"{step_num}. **Variable Assignment**: Sets the value of variable `{var_name}`")
            elif line.startswith('print'):
                steps.append(f"{step_num}. **Output**: Displays the computed result to the user")
            elif '(' in line and ')' in line:
                func_name = line.split('(')[0].strip()
                if func_name not in ['def', 'class', 'if', 'for', 'while']:
                    steps.append(f"{step_num}. **Function Call**: Executes the `{func_name}` function with provided arguments")
            
            step_num += 1
        
        return '\n'.join(steps) if steps else ""
    
    def _explain_variable_roles(self, code: str, semantic_results: Dict[str, Any]) -> str:
        """Explain the role of key variables in the code"""
        
        variable_flow = semantic_results.get('variable_flow', {})
        variable_stats = variable_flow.get('variable_stats', {})
        
        if not variable_stats:
            return ""
        
        explanations = []
        
        for var_name, stats in variable_stats.items():
            if stats['definition_count'] > 0:
                role = self._determine_variable_role(var_name, code)
                explanations.append(f"- **`{var_name}`**: {role}")
        
        return '\n'.join(explanations) if explanations else ""
    
    def _determine_variable_role(self, var_name: str, code: str) -> str:
        """Determine the role of a variable based on context"""
        
        # Common variable name patterns
        if var_name in ['result', 'res', 'output', 'ans', 'answer']:
            return "Stores the final computed result"
        
        if var_name in ['p', 'principal', 'amount']:
            return "Represents the principal amount in financial calculations"
        
        if var_name in ['r', 'rate', 'interest_rate']:
            return "Represents the interest rate or percentage"
        
        if var_name in ['t', 'time', 'period']:
            return "Represents the time period for calculations"
        
        if var_name in ['i', 'j', 'k', 'index', 'counter']:
            return "Used as a loop counter or index variable"
        
        if var_name in ['x', 'y', 'z']:
            return "Mathematical variable used in calculations"
        
        # Check usage context
        if f"{var_name} =" in code and f"({var_name}" in code:
            return "Input parameter passed to functions for processing"
        
        if f"print({var_name})" in code or f"print( {var_name}" in code:
            return "Variable whose value is displayed as output"
        
        return "Variable used in the program's computation"
    
    def _generate_concise_formal_analysis(self, lexical_results: Dict[str, Any], 
                                        syntax_results: Dict[str, Any], 
                                        semantic_results: Dict[str, Any]) -> str:
        """Generate concise formal language analysis without educational details"""
        
        content = ["## 🔬 Formal Language Analysis"]
        
        # Key metrics only
        content.append(f"**Lexical Structure:**")
        content.append(f"- {lexical_results.get('total_tokens', 0)} tokens analyzed")
        content.append(f"- {lexical_results.get('unique_identifier_count', 0)} unique identifiers")
        content.append(f"- {len(lexical_results.get('keyword_distribution', {}))} Python keywords used")
        
        # Syntax structure
        ast_structure = syntax_results.get('ast_structure', {})
        content.append(f"\n**Syntax Structure:**")
        content.append(f"- AST depth of {ast_structure.get('max_depth', 0)} levels")
        content.append(f"- {ast_structure.get('total_nodes', 0)} syntax nodes processed")
        
        # Functions and classes
        func_count = syntax_results.get('function_analysis', {}).get('function_count', 0)
        class_count = syntax_results.get('class_analysis', {}).get('class_count', 0)
        if func_count > 0:
            content.append(f"- {func_count} function{'s' if func_count != 1 else ''} defined")
        if class_count > 0:
            content.append(f"- {class_count} class{'es' if class_count != 1 else ''} defined")
        
        # Semantic validation
        bracket_matching = semantic_results.get('bracket_matching', {})
        content.append(f"\n**Code Validation:**")
        bracket_status = "✅ Valid" if bracket_matching.get('is_balanced', True) else "❌ Invalid"
        content.append(f"- Bracket matching: {bracket_status}")
        
        complexity = syntax_results.get('complexity_metrics', {}).get('cyclomatic_complexity', 1)
        content.append(f"- Cyclomatic complexity: {complexity}")
        
        return '\n'.join(content)

    def _generate_formal_language_section(self, lexical_results: Dict[str, Any], 
                                        syntax_results: Dict[str, Any], 
                                        semantic_results: Dict[str, Any],
                                        lexical_analyzer: LexicalAnalyzer) -> str:
        """Generate formal language analysis section"""
        content = ["## 🔬 Formal Language Analysis"]
        
        # Lexical Analysis (DFA)
        content.append("### 🔤 Lexical Analysis (Finite Automata - DFA)")
        content.append(f"- **Total Tokens:** {lexical_results.get('total_tokens', 0)}")
        content.append(f"- **Unique Identifiers:** {lexical_results.get('unique_identifier_count', 0)}")
        content.append(f"- **Lexical Diversity:** {lexical_results.get('lexical_diversity', 0):.3f}")
        
        # Token distribution
        token_dist = lexical_results.get('token_distribution', {})
        if token_dist:
            content.append("\n**Token Distribution:**")
            for token_type, count in sorted(token_dist.items(), key=lambda x: x[1], reverse=True):
                if count > 0:
                    content.append(f"- {token_type}: {count}")
        
        # DFA demonstration
        automata_analysis = lexical_results.get('automata_analysis', [])
        if automata_analysis:
            content.append("\n**DFA Analysis Examples:**")
            for analysis in automata_analysis[:3]:  # Show first 3
                content.append(f"- Identifier `{analysis['token']}`: {'✅ Accepted' if analysis['accepted'] else '❌ Rejected'}")
        
        # Syntax Analysis (CFG)
        content.append("\n### 🌳 Syntax Analysis (Context-Free Grammar - CFG)")
        ast_structure = syntax_results.get('ast_structure', {})
        content.append(f"- **AST Depth:** {ast_structure.get('max_depth', 0)}")
        content.append(f"- **Total AST Nodes:** {ast_structure.get('total_nodes', 0)}")
        content.append(f"- **Unique Node Types:** {ast_structure.get('unique_node_types', 0)}")
        
        # Grammar rules used
        grammar_rules = syntax_results.get('grammar_rules_used', {})
        rules = grammar_rules.get('rules', [])
        if rules:
            content.append(f"\n**CFG Rules Applied:** {grammar_rules.get('total_rule_types', 0)}")
            content.append("```")
            for rule in rules[:10]:  # Show top 10 rules
                content.append(f"{rule['node_type']}: {rule['cfg_rule']} (×{rule['count']})")
            content.append("```")
        
        # Semantic Analysis (PDA)
        content.append("\n### 📚 Semantic Analysis (Push-Down Automata - PDA)")
        bracket_matching = semantic_results.get('bracket_matching', {})
        content.append(f"- **Bracket Balance:** {'✅ Balanced' if bracket_matching.get('is_balanced', False) else '❌ Unbalanced'}")
        content.append(f"- **Total Bracket Pairs:** {bracket_matching.get('total_matches', 0)}")
        content.append(f"- **Bracket Errors:** {bracket_matching.get('total_errors', 0)}")
        
        if bracket_matching.get('errors'):
            content.append("\n**Bracket Issues:**")
            for error in bracket_matching['errors'][:5]:  # Show first 5 errors
                content.append(f"- Line {error['line']}: {error['type']} - '{error['char']}'")
        
        return '\n'.join(content)
    
    def _generate_structure_analysis(self, syntax_results: Dict[str, Any]) -> str:
        """Generate structure analysis section"""
        content = ["## 🏗️ Code Structure Analysis"]
        
        # Functions
        func_analysis = syntax_results.get('function_analysis', {})
        content.append(f"### Functions ({func_analysis.get('function_count', 0)})")
        if func_analysis.get('functions'):
            content.append("| Function | Args | Body Statements | Has Docstring | Returns |")
            content.append("|----------|------|-----------------|---------------|---------|")
            for func in func_analysis['functions'][:10]:  # Show first 10
                docstring = "✅" if func.get('docstring') else "❌"
                returns = len(func.get('return_statements', []))
                content.append(f"| `{func['name']}` | {func['arg_count']} | {func['body_statements']} | {docstring} | {returns} |")
        
        # Classes
        class_analysis = syntax_results.get('class_analysis', {})
        content.append(f"\n### Classes ({class_analysis.get('class_count', 0)})")
        if class_analysis.get('classes'):
            content.append("| Class | Methods | Inheritance | Has Docstring |")
            content.append("|-------|---------|-------------|---------------|")
            for cls in class_analysis['classes']:
                docstring = "✅" if cls.get('docstring') else "❌"
                inheritance = "✅" if cls['base_count'] > 0 else "❌"
                content.append(f"| `{cls['name']}` | {cls['method_count']} | {inheritance} | {docstring} |")
        
        # Control Flow
        control_analysis = syntax_results.get('control_flow_analysis', {})
        content.append(f"\n### Control Flow")
        content.append(f"- **Loops:** {control_analysis.get('loop_count', 0)}")
        content.append(f"- **Conditionals:** {control_analysis.get('conditional_count', 0)}")
        content.append(f"- **Try/Except:** {control_analysis.get('try_except_count', 0)}")
        
        return '\n'.join(content)
    
    def _generate_educational_insights(self, lexical_results: Dict[str, Any], 
                                     syntax_results: Dict[str, Any], 
                                     semantic_results: Dict[str, Any], 
                                     code: str) -> str:
        """Generate educational insights section"""
        content = ["## 🎓 Educational Insights: Formal Language Theory Applied"]
        
        content.append("### How Automata Theory Powers This Analysis")
        
        content.append("#### 1. Finite Automata (DFA) - Lexical Analysis")
        content.append("- **Purpose:** Recognizes tokens (identifiers, numbers, keywords)")
        content.append("- **States:** START → FIRST_CHAR → IDENTIFIER → ACCEPT/REJECT")
        content.append("- **Alphabet:** Letters, digits, underscores, other characters")
        content.append("- **Example:** `my_var123` transitions through states based on character classes")
        
        content.append("\n#### 2. Context-Free Grammar (CFG) - Syntax Analysis")
        content.append("- **Purpose:** Validates Python syntax structure")
        content.append("- **Production Rules:** Convert code constructs to grammar rules")
        content.append("- **Parse Tree:** AST represents the derivation tree")
        content.append("- **Example:** `if condition: statement` → `if_stmt → \"if\" expression \":\" suite`")
        
        content.append("\n#### 3. Push-Down Automata (PDA) - Semantic Analysis")
        content.append("- **Purpose:** Validates context-dependent rules (bracket matching)")
        content.append("- **Stack:** Tracks opening brackets, matches with closing ones")
        content.append("- **Memory:** Unlike DFA, PDA remembers previous states via stack")
        content.append("- **Example:** `function(list[dict{key: value}])` requires stack to match nested brackets")
        
        # Complexity Analysis
        complexity = syntax_results.get('complexity_metrics', {})
        content.append(f"\n### Complexity Metrics")
        content.append(f"- **Cyclomatic Complexity:** {complexity.get('cyclomatic_complexity', 1)}")
        content.append(f"- **Lambda Expressions:** {complexity.get('lambda_expressions', 0)}")
        content.append(f"- **List Comprehensions:** {complexity.get('comprehensions', 0)}")
        
        # Variable Flow
        variable_flow = semantic_results.get('variable_flow', {})
        if variable_flow:
            content.append(f"\n### Variable Analysis")
            content.append(f"- **Total Variables:** {variable_flow.get('total_variables', 0)}")
            content.append(f"- **Undefined Variables:** {len(variable_flow.get('undefined_variables', []))}")
            content.append(f"- **Unused Variables:** {len(variable_flow.get('unused_variables', []))}")
        
        return '\n'.join(content)
    
    def _generate_examples_section(self, code: str, lexical_analyzer: LexicalAnalyzer, 
                                 syntax_analyzer: SyntaxAnalyzer) -> str:
        """Generate step-by-step examples section"""
        content = ["## 🔍 Step-by-Step Analysis Examples"]
        
        # Take first few lines of code for demonstration
        lines = code.split('\n')[:5]
        meaningful_lines = [line for line in lines if line.strip() and not line.strip().startswith('#')]
        
        if meaningful_lines:
            sample_line = meaningful_lines[0].strip()
            content.append(f"### Example: Analyzing `{sample_line}`")
            
            # Tokenization example
            tokens = lexical_analyzer.tokenize(sample_line)
            if tokens:
                content.append("\n**Step 1: Lexical Analysis (Tokenization)**")
                content.append("```")
                for token in tokens:
                    if token.type.value != 'WHITESPACE':
                        content.append(f"'{token.value}' → {token.type.value}")
                content.append("```")
            
            # DFA demonstration for first identifier
            identifiers = [t for t in tokens if t.type.value == 'IDENTIFIER']
            if identifiers:
                demo = lexical_analyzer.demonstrate_dfa(identifiers[0].value)
                content.append(f"\n**Step 2: DFA Analysis for `{demo['identifier']}`**")
                content.append("```")
                for step in demo['dfa_trace']:
                    content.append(step)
                content.append("```")
            
            # Grammar rule example
            content.append("\n**Step 3: Syntax Analysis (CFG Rule Application)**")
            if syntax_analyzer.ast_tree:
                grammar_rules = syntax_analyzer.analysis_results.get('grammar_rules_used', {})
                rules = grammar_rules.get('rules', [])
                if rules:
                    top_rule = rules[0]
                    content.append(f"- Applied Rule: `{top_rule['cfg_rule']}`")
                    content.append(f"- Node Type: `{top_rule['node_type']}`")
                    content.append(f"- Usage Count: {top_rule['count']}")
        
        return '\n'.join(content)
    
    def _generate_quality_assessment(self, semantic_results: Dict[str, Any]) -> str:
        """Generate quality assessment section"""
        content = ["## 📊 Code Quality Assessment"]
        
        code_quality = semantic_results.get('code_quality', {})
        if code_quality:
            content.append("### Metrics")
            content.append(f"- **Comment Ratio:** {code_quality.get('comment_ratio', 0):.1%}")
            content.append(f"- **Average Line Length:** {code_quality.get('average_line_length', 0):.1f} characters")
            content.append(f"- **Max Nesting Depth:** {code_quality.get('max_nesting_depth', 0)}")
            content.append(f"- **Docstring Count:** {code_quality.get('docstring_count', 0)}")
        
        # Issues
        issues = semantic_results.get('semantic_issues', [])
        if issues:
            content.append("\n### Potential Issues")
            for issue in issues:
                severity_icon = "⚠️" if issue['severity'] == 'warning' else "❌"
                content.append(f"- {severity_icon} Line {issue['line']}: {issue['type'].replace('_', ' ').title()}")
        
        # Recommendations
        content.append("\n### Recommendations")
        recommendations = []
        
        if code_quality.get('comment_ratio', 0) < 0.1:
            recommendations.append("Consider adding more comments to improve code readability")
        
        if code_quality.get('max_nesting_depth', 0) > 4:
            recommendations.append("Consider refactoring deeply nested code for better maintainability")
        
        if code_quality.get('docstring_count', 0) == 0:
            recommendations.append("Add docstrings to functions and classes for better documentation")
        
        bracket_errors = semantic_results.get('bracket_matching', {}).get('total_errors', 0)
        if bracket_errors > 0:
            recommendations.append("Fix bracket matching issues to prevent syntax errors")
        
        if not recommendations:
            recommendations.append("Code structure looks good! Keep following Python best practices.")
        
        for rec in recommendations:
            content.append(f"- 💡 {rec}")
        
        content.append("\n---")
        content.append("*Report generated using Formal Language & Automata Theory principles*")
        
        return '\n'.join(content)
    
    def _cleanup_old_reports(self, filename_prefix: str):
        """Remove old reports with the same prefix to keep only the latest one"""
        try:
            if not os.path.exists(self.output_dir):
                return
            
            # Find and remove all files matching the pattern
            for filename in os.listdir(self.output_dir):
                if filename.startswith(filename_prefix) and filename.endswith('.md'):
                    old_file_path = os.path.join(self.output_dir, filename)
                    try:
                        os.remove(old_file_path)
                        print(f"Removed old report: {filename}")
                    except OSError as e:
                        print(f"Warning: Could not remove old report {filename}: {e}")
        except Exception as e:
            print(f"Warning: Error during cleanup: {e}")