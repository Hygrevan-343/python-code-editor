# Python Code Editor with Automated Analysis

A professional web-based Python code editor featuring intelligent code analysis using Formal Language & Automata Theory principles, inline autocomplete, comprehensive report generation, and secure code execution capabilities.

## Features

### 🔥 Core Features
- **VS Code-style Dark Theme**: Professional, distraction-free interface with modern styling
- **Real-time Syntax Highlighting**: Advanced JavaScript implementation for Python keywords, strings, numbers, and comments
- **Line Numbers**: Auto-updating line numbers with proper scrolling synchronization
- **Inline Python Autocomplete**: DFA-based Trie implementation for intelligent code completion with 60+ Python terms
- **Formal Language Analysis**: Live tokenization and parsing with automata state visualization

### 🧠 Formal Language Theory Integration
- **DFA-based Lexical Analyzer**: Finite automaton implementation for precise token recognition
- **Context-Free Grammar Parser**: AST-based syntax analysis for Python code structure
- **Automata Trace Visualization**: Real-time display of finite automaton state transitions
- **Parse Tree Generation**: Visual representation of abstract syntax trees
- **Token Analysis**: Detailed breakdown of lexical tokens with position information
- **Semantic Analysis**: PDA-concept based bracket matching and code complexity analysis

### � Intelligent Autocomplete
- **Trie-based DFA**: Deterministic finite automaton for O(n) prefix matching
- **60+ Python Vocabulary**: Keywords, constants, built-in types, and functions
- **Inline Ghost Text**: Professional VS Code-style suggestion display
- **Real-time API**: Debounced autocomplete with 5-10ms response time
- **Smart Completion**: Shortest completion preference with context awareness

### 🔧 Code Execution
- **Secure Sandbox**: Restricted Python environment with AST validation
- **Real-time Output**: Immediate display of program results and errors
- **Timeout Protection**: Prevents infinite loops and resource exhaustion
- **Comprehensive Error Handling**: Syntax, runtime, and security error reporting

## Installation

1. **Clone or download the project:**
   ```bash
   cd fla-project
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

## Usage

### Basic Code Editing
1. Type Python code in the left editor panel
2. Use **Ctrl+Enter** or click **Run** to execute code
3. View output, errors, and analysis in the right panel

### OCR Code Recognition
1. Click **Upload Image** button
2. Select an image containing handwritten or printed Python code
3. The system will automatically:
   - Extract text using OCR
   - Clean and format the code
   - Populate the editor
   - Execute the code
   - Display results and analysis

### Formal Language Analysis
The right panel displays:
- **Program Output**: Execution results
- **Lexical Analysis**: 
  - Token breakdown with types and positions
  - Automata state transitions during tokenization
- **Parse Tree**: Abstract syntax tree representation with parsing steps

## Technical Architecture

### Backend (Python Flask)
- **`app.py`**: Main Flask application with API endpoints
- **`analyzer/`**: Comprehensive code analysis using Formal Language & Automata Theory
  - **`lexical_analyzer.py`**: DFA-based tokenization and lexical analysis
  - **`syntax_analyzer.py`**: CFG analysis via Python AST
  - **`semantic_analyzer.py`**: PDA concepts for bracket matching and flow analysis
  - **`report_generator.py`**: Intelligent Markdown report generation
- **`lexer/simple_tokenizer.py`**: Lightweight tokenizer for runtime code execution
- **`lexer/simple_parser.py`**: Basic syntax validation for code execution
- **`lexer/automata.py`**: Educational finite automaton implementation (reference)

### Frontend (Vanilla JavaScript)
- **`static/script.js`**: Editor functionality and API integration
- **`static/style.css`**: Dark theme styling matching VS Code aesthetics
- **`templates/index.html`**: Single-page application structure

### Key Components

#### Lexical Analyzer
- Implements finite automata for token recognition
- Supports Python keywords, identifiers, numbers, strings, operators
- Logs state transitions for educational visualization
- Handles character classes (letters, digits, whitespace)

#### Parser
- Recursive descent implementation
- Parses Python subset including:
  - Function definitions
  - Control structures (if/while/for)
  - Expressions with operator precedence
  - Assignment statements
- Generates abstract syntax trees
- Provides detailed parse step logging

#### OCR Integration
- Uses EasyOCR for text recognition
- Preprocessing for better code recognition
- Automatic code cleaning and formatting
- Handles common OCR errors in programming contexts

#### Code Execution
- Sandboxed Python execution without Docker
- Restricted builtin functions for security
- AST parsing to prevent dangerous operations
- Timeout protection and error handling

## Supported Python Subset

The parser recognizes:
- **Statements**: assignments, function definitions, control flow
- **Expressions**: arithmetic, logical, comparison operations
- **Literals**: numbers, strings, identifiers
- **Control Flow**: if/else, while loops, for loops
- **Functions**: definitions and calls with parameters

## Security Features

- Restricted execution environment
- Disabled dangerous builtins (eval, exec, open, import)
- AST analysis to prevent harmful operations
- Timeout protection for infinite loops
- File system access prevention

## Browser Support

- Modern browsers with ES6+ support
- Chrome, Firefox, Safari, Edge
- Mobile responsive design

## Development

### Adding New Features
1. **Backend**: Extend Flask routes in `app.py`
2. **Analysis**: Add new analysis features in `analyzer/` package
3. **Execution**: Modify lexer components in `lexer/simple_tokenizer.py` and `lexer/simple_parser.py`
4. **Frontend**: Enhance UI in `script.js` and `style.css`

### Customization
- **Themes**: Modify CSS variables in `style.css`
- **Syntax**: Add language support in lexer components
- **OCR**: Integrate alternative OCR engines
- **Security**: Adjust execution restrictions in `app.py`

## Educational Value

This project demonstrates:
- **Finite Automata Theory**: DFA/NFA implementation for lexical analysis
- **Context-Free Grammars**: Recursive descent parsing
- **Compiler Design**: Complete lexer/parser pipeline
- **Web Development**: Full-stack application architecture
- **Computer Vision**: OCR integration for practical applications

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement changes with proper testing
4. Submit a pull request with detailed description

## License

MIT License - Feel free to use and modify for educational purposes.

## Troubleshooting

### Common Issues
- **OCR not working**: Ensure image quality is good and text is clearly visible
- **Code execution timeout**: Break up long-running loops or complex calculations
- **Import errors**: Only math, random, and datetime modules are allowed
- **Syntax highlighting**: Refresh page if highlighting appears incorrect

### Performance
- Large images may take longer to process
- Complex code may require more parsing time
- Browser memory usage scales with code size
