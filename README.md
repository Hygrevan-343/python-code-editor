# Python Code Editor with Automated Analysis

A web-based Python code editor demonstrating **Formal Language & Automata Theory** concepts through practical implementation of lexical analysis, syntax parsing, and intelligent autocomplete features.

## ✨ Features

### Core Functionality
- **Real-time Syntax Highlighting** with VS Code-style dark theme
- **Intelligent Autocomplete** using Trie-based DFA (60+ Python terms)
- **Secure Code Execution** in sandboxed environment
- **Comprehensive Analysis Reports** in Markdown format

### FLA Theory Integration
- **DFA-based Lexical Analysis**: Token recognition with state transitions
- **CFG Syntax Parsing**: AST generation with parse tree visualization  
- **PDA Semantic Analysis**: Bracket matching and scope validation
- **Automata Visualization**: Real-time display of state transitions

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Open browser:** `http://localhost:5000`

## 🏗️ Architecture

```
Frontend (JavaScript)     Backend (Flask)
├── Code Editor          ├── Lexical Analyzer (DFA)
├── Syntax Highlighting  ├── Syntax Analyzer (CFG) 
├── Autocomplete         ├── Semantic Analyzer (PDA)
└── Output Display       └── Report Generator
```

## 🎓 Educational Value

This project demonstrates practical applications of:
- **Finite Automata Theory**: Token recognition and pattern matching
- **Context-Free Grammars**: Syntax analysis and parse tree construction
- **Push-Down Automata**: Bracket matching and nested structure validation
- **Compiler Design**: Complete lexer/parser pipeline implementation

## 🔧 Usage

1. **Code Editing**: Type Python code in the left panel
2. **Analysis**: View real-time token analysis, automata states, and parse trees
3. **Execution**: Click "Run" to execute code securely
4. **Reports**: Generate detailed analysis reports in Markdown format

## 📚 Technical Details

- **Backend**: Python Flask with comprehensive analyzer package
- **Frontend**: Vanilla JavaScript with real-time API integration
- **Security**: Sandboxed execution with AST validation
- **Performance**: Optimized DFA/CFG algorithms with <50ms response times

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📄 License

MIT License - Free for educational use.