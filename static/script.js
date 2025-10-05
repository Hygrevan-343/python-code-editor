// Python Code Editor with Automated Analysis & Inline Autocomplete
// Frontend JavaScript for real-time syntax highlighting, DFA-based autocomplete, code execution, and comprehensive report generation

class PythonCodeEditor {
    constructor() {
        this.codeEditor = document.getElementById('codeEditor');
        this.syntaxHighlight = document.getElementById('syntaxHighlight');
        this.lineNumbers = document.getElementById('lineNumbers');
        this.programOutput = document.getElementById('programOutput');
        this.errorOutput = document.getElementById('errorOutput');
        this.errorSection = document.getElementById('errorSection');
        this.tokensOutput = document.getElementById('tokensOutput');
        this.automataOutput = document.getElementById('automataOutput');
        this.parseTreeOutput = document.getElementById('parseTreeOutput');
        this.loadingOverlay = document.getElementById('loadingOverlay');
        
        // Python language definitions
        this.pythonKeywords = new Set([
            'def', 'class', 'if', 'else', 'elif', 'for', 'while', 'import', 'from', 'try', 
            'except', 'finally', 'return', 'pass', 'break', 'continue', 'with', 'as', 'in', 
            'is', 'and', 'or', 'not', 'True', 'False', 'None', 'yield', 'global', 'nonlocal', 
            'lambda', 'assert', 'raise', 'del', 'async', 'await'
        ]);
        
        this.pythonBuiltinTypes = new Set([
            'int', 'float', 'str', 'bool', 'list', 'tuple', 'dict', 'set', 'frozenset', 
            'bytes', 'bytearray', 'complex', 'object', 'type'
        ]);
        
        this.pythonBuiltins = new Set([
            'print', 'len', 'input', 'range', 'enumerate', 'zip', 'map', 'filter', 'sum', 
            'max', 'min', 'abs', 'round', 'sorted', 'reversed', 'any', 'all', 'open', 
            'type', 'isinstance', 'hasattr', 'getattr', 'setattr', 'dir', 'help', 'id', 'hash'
        ]);
        
        // Syntax highlighting state
        this.highlightDebounceTimer = null;
        this.lastHighlightedContent = '';
        
        // Autocomplete state
        this.autocompleteDebounceTimer = null;
        this.currentSuggestion = null;
        this.suggestionElement = null;
        this.autocompleteEnabled = true;
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.setupAutocomplete();
        this.updateLineNumbers();
        this.applySyntaxHighlighting();
        
        // Set initial placeholder code
        const placeholder = `# Welcome to Python Code Editor with Automated Analysis!
# Type your code here and click 'Generate Report' for intelligent analysis

print("Hello World!")

# Try some math
result = 5 + 3 * 2
print(f"5 + 3 * 2 = {result}")`;
        
        this.codeEditor.value = placeholder;
        this.updateLineNumbers();
        this.applySyntaxHighlighting();
    }
    
    setupEventListeners() {
        // Code editor events for real-time syntax highlighting and line numbering
        this.codeEditor.addEventListener('input', () => {
            this.updateLineNumbers();
            this.applySyntaxHighlighting();
            
            // Debounced autocomplete update
            clearTimeout(this.autocompleteDebounceTimer);
            this.autocompleteDebounceTimer = setTimeout(() => {
                this.updateAutocomplete();
            }, 50); // 50ms debounce as specified
        });
        
        this.codeEditor.addEventListener('scroll', () => {
            this.syntaxHighlight.scrollTop = this.codeEditor.scrollTop;
            this.syntaxHighlight.scrollLeft = this.codeEditor.scrollLeft;
            this.lineNumbers.scrollTop = this.codeEditor.scrollTop;
            
            // Reposition autocomplete suggestion on scroll
            if (this.currentSuggestion) {
                const token = this.getCurrentToken();
                if (token) {
                    this.positionSuggestion(token);
                }
            }
        });
        
        this.codeEditor.addEventListener('keydown', (e) => {
            this.handleKeyDown(e);
        });
        
        // Control button events for code execution and analysis
        document.getElementById('runBtn').addEventListener('click', () => {
            this.runCode();
        });
        
        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearEditor();
        });
        
        document.getElementById('copyBtn').addEventListener('click', () => {
            this.copyCode();
        });
        
        document.getElementById('generateReportBtn').addEventListener('click', () => {
            this.generateReport(); // Generate comprehensive analysis using Formal Language & Automata Theory
        });
        
        // Test API connection
        this.testAPI();
        
        // Full functionality is working! Auto-test disabled.
        // You can now use the editor manually.
        
        document.getElementById('clearOutputBtn').addEventListener('click', () => {
            this.clearOutput();
        });
        
        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                e.preventDefault();
                this.runCode();
            }
        });
    }
    
    setupAutocomplete() {
        // Create suggestion element positioned exactly like syntax highlighter
        this.suggestionElement = document.createElement('span');
        this.suggestionElement.className = 'autocomplete-suggestion';
        this.suggestionElement.style.position = 'absolute';
        this.suggestionElement.style.top = '0';
        this.suggestionElement.style.left = '0';
        this.suggestionElement.style.padding = '10px';
        this.suggestionElement.style.pointerEvents = 'none';
        this.suggestionElement.style.color = '#666';
        this.suggestionElement.style.fontFamily = 'Consolas, Monaco, "Courier New", monospace';
        this.suggestionElement.style.fontSize = '14px';
        this.suggestionElement.style.lineHeight = '18px';
        this.suggestionElement.style.zIndex = '4';
        this.suggestionElement.style.whiteSpace = 'pre';
        this.suggestionElement.style.opacity = '0.6';
        this.suggestionElement.style.overflow = 'hidden';
        
        // Add to the same container as the code editor and syntax highlighter
        this.codeEditor.parentElement.appendChild(this.suggestionElement);
    }
    
    async requestAutocomplete(prefix) {
        if (!prefix || prefix.length === 0) {
            return null;
        }
        
        try {
            const response = await fetch(`/api/autocomplete?prefix=${encodeURIComponent(prefix)}`);
            const data = await response.json();
            return data.suggestion;
        } catch (error) {
            console.error('Autocomplete request failed:', error);
            return null;
        }
    }
    
    getCurrentToken() {
        const text = this.codeEditor.value;
        const cursorPos = this.codeEditor.selectionStart;
        
        // Find the start of the current token (letters/underscores only)
        let tokenStart = cursorPos;
        while (tokenStart > 0) {
            const char = text[tokenStart - 1];
            if (!char.match(/[a-zA-Z_]/)) {
                break;
            }
            tokenStart--;
        }
        
        // Check if cursor is at the end of the token
        if (cursorPos < text.length && text[cursorPos].match(/[a-zA-Z0-9_]/)) {
            return null; // Cursor is not at token end
        }
        
        const token = text.substring(tokenStart, cursorPos);
        
        // Validate token (must start with letter or underscore, no digits)
        if (!token || !token.match(/^[a-zA-Z_][a-zA-Z0-9_]*$/)) {
            return null;
        }
        
        return {
            text: token,
            start: tokenStart,
            end: cursorPos
        };
    }
    
    isInsideStringOrComment() {
        const text = this.codeEditor.value;
        const cursorPos = this.codeEditor.selectionStart;
        
        // Get the text up to cursor position
        const textBeforeCursor = text.substring(0, cursorPos);
        const lines = textBeforeCursor.split('\n');
        const currentLineText = lines[lines.length - 1];
        
        // Check for comment (# to end of line)
        const commentIndex = currentLineText.indexOf('#');
        if (commentIndex !== -1) {
            const cursorInLine = cursorPos - (textBeforeCursor.length - currentLineText.length);
            if (cursorInLine > commentIndex) {
                return true; // Inside comment
            }
        }
        
        // Simple string detection (basic implementation)
        // Count unescaped quotes before cursor
        let singleQuoteCount = 0;
        let doubleQuoteCount = 0;
        let inString = false;
        
        for (let i = 0; i < textBeforeCursor.length; i++) {
            const char = textBeforeCursor[i];
            const prevChar = i > 0 ? textBeforeCursor[i - 1] : '';
            
            if (char === "'" && prevChar !== '\\') {
                singleQuoteCount++;
            } else if (char === '"' && prevChar !== '\\') {
                doubleQuoteCount++;
            }
        }
        
        // If odd number of quotes, we're inside a string
        return (singleQuoteCount % 2 === 1) || (doubleQuoteCount % 2 === 1);
    }
    
    positionSuggestion(token) {
        if (!token || !this.suggestionElement) return;
        
        // Get the full editor content
        const fullText = this.codeEditor.value;
        const textBeforeToken = fullText.substring(0, token.end);
        const textAfterToken = fullText.substring(token.end);
        
        // Create the content to show in the suggestion element
        // This will be invisible text up to the cursor, then the visible suggestion
        const invisibleText = textBeforeToken.replace(/./g, ' '); // Replace all chars with spaces
        const suggestion = this.suggestionElement.textContent;
        
        // Set the content - invisible leading text + visible suggestion
        this.suggestionElement.innerHTML = `<span style="color: transparent; user-select: none;">${invisibleText}</span><span style="color: #666;">${suggestion}</span>`;
    }
    
    async updateAutocomplete() {
        if (!this.autocompleteEnabled) {
            this.clearSuggestion();
            return;
        }
        
        // Check if we're in a valid position for autocomplete
        if (this.isInsideStringOrComment()) {
            this.clearSuggestion();
            return;
        }
        
        const token = this.getCurrentToken();
        if (!token) {
            this.clearSuggestion();
            return;
        }
        
        // Request suggestion from server
        const suggestion = await this.requestAutocomplete(token.text);
        
        if (suggestion && suggestion !== token.text) {
            // Show the remaining part of the suggestion
            const remainingSuffix = suggestion.substring(token.text.length);
            this.showSuggestion(remainingSuffix, token);
        } else {
            this.clearSuggestion();
        }
    }
    
    showSuggestion(suffix, token) {
        if (!this.suggestionElement || !suffix) return;
        
        this.currentSuggestion = token.text + suffix;
        this.suggestionElement.textContent = suffix; // Store the suffix for positioning
        this.suggestionElement.style.display = 'block';
        
        // Position the suggestion using invisible text approach
        this.positionSuggestion(token);
    }
    
    clearSuggestion() {
        if (this.suggestionElement) {
            this.suggestionElement.style.display = 'none';
            this.suggestionElement.textContent = '';
        }
        this.currentSuggestion = null;
    }
    
    acceptSuggestion() {
        if (!this.currentSuggestion) return false;
        
        const token = this.getCurrentToken();
        if (!token) return false;
        
        // Replace the current token with the full suggestion
        const text = this.codeEditor.value;
        const newText = text.substring(0, token.start) + this.currentSuggestion + text.substring(token.end);
        
        this.codeEditor.value = newText;
        this.codeEditor.selectionStart = this.codeEditor.selectionEnd = token.start + this.currentSuggestion.length;
        
        this.clearSuggestion();
        this.updateLineNumbers();
        this.applySyntaxHighlighting();
        
        return true;
    }
    
    handleKeyDown(e) {
        // Tab key handling - check for autocomplete first
        if (e.key === 'Tab') {
            e.preventDefault();
            
            // Try to accept autocomplete suggestion
            if (this.acceptSuggestion()) {
                return; // Suggestion accepted, don't do regular tab
            }
            
            // Regular tab indentation
            const start = this.codeEditor.selectionStart;
            const end = this.codeEditor.selectionEnd;
            
            this.codeEditor.value = this.codeEditor.value.substring(0, start) + 
                                   '    ' + 
                                   this.codeEditor.value.substring(end);
            
            this.codeEditor.selectionStart = this.codeEditor.selectionEnd = start + 4;
            this.updateLineNumbers();
            this.applySyntaxHighlighting();
        }
        
        // Auto-indentation on Enter
        if (e.key === 'Enter') {
            const lines = this.codeEditor.value.substring(0, this.codeEditor.selectionStart).split('\n');
            const currentLine = lines[lines.length - 1];
            const indent = currentLine.match(/^\s*/)[0];
            
            // Add extra indent for certain keywords
            if (currentLine.trim().endsWith(':')) {
                setTimeout(() => {
                    const start = this.codeEditor.selectionStart;
                    this.codeEditor.value = this.codeEditor.value.substring(0, start) + 
                                           indent + '    ' + 
                                           this.codeEditor.value.substring(start);
                    this.codeEditor.selectionStart = this.codeEditor.selectionEnd = start + indent.length + 4;
                    this.updateLineNumbers();
                    this.applySyntaxHighlighting();
                }, 0);
            } else {
                setTimeout(() => {
                    const start = this.codeEditor.selectionStart;
                    this.codeEditor.value = this.codeEditor.value.substring(0, start) + 
                                           indent + 
                                           this.codeEditor.value.substring(start);
                    this.codeEditor.selectionStart = this.codeEditor.selectionEnd = start + indent.length;
                    this.updateLineNumbers();
                    this.applySyntaxHighlighting();
                }, 0);
            }
        }
    }
    
    updateLineNumbers() {
        const lines = this.codeEditor.value.split('\n').length;
        let lineNumbersHtml = '';
        
        for (let i = 1; i <= lines; i++) {
            lineNumbersHtml += i + '\n';
        }
        
        this.lineNumbers.textContent = lineNumbersHtml;
    }
    
    applySyntaxHighlighting() {
        // Debounce to avoid excessive re-highlighting
        clearTimeout(this.highlightDebounceTimer);
        this.highlightDebounceTimer = setTimeout(() => {
            this.performSyntaxHighlighting();
        }, 50);
    }
    
    performSyntaxHighlighting() {
        const code = this.codeEditor.value;
        
        // Skip if content hasn't changed
        if (code === this.lastHighlightedContent) {
            return;
        }
        this.lastHighlightedContent = code;
        
        // Tokenize using DFA-style scanner
        const tokens = this.tokenizeCode(code);
        const highlightedHTML = this.tokensToHTML(tokens, code);
        
        // Update highlight layer
        this.syntaxHighlight.innerHTML = highlightedHTML;
    }
    
    tokenizeCode(code) {
        const tokens = [];
        let i = 0;
        const len = code.length;
        
        while (i < len) {
            const char = code[i];
            const start = i;
            
            // Skip whitespace but preserve structure
            if (/\s/.test(char)) {
                i++;
                continue;
            }
            
            // Comments
            if (char === '#') {
                while (i < len && code[i] !== '\n') {
                    i++;
                }
                tokens.push({ type: 'comment', start, end: i, value: code.slice(start, i) });
                continue;
            }
            
            // Decorators
            if (char === '@' && (start === 0 || code[start - 1] === '\n' || /\s/.test(code[start - 1]))) {
                i++; // Skip @
                while (i < len && /[a-zA-Z0-9_.]/.test(code[i])) {
                    i++;
                }
                tokens.push({ type: 'decorator', start, end: i, value: code.slice(start, i) });
                continue;
            }
            
            // Strings (including f-strings, r-strings, triple quotes)
            if (char === '"' || char === "'") {
                const result = this.parseString(code, i);
                i = result.end;
                tokens.push({ type: 'string', start, end: i, value: result.value });
                continue;
            }
            
            // Handle f-strings and r-strings
            if ((char === 'f' || char === 'r' || char === 'b') && i + 1 < len && (code[i + 1] === '"' || code[i + 1] === "'")) {
                const result = this.parseString(code, i + 1, char);
                i = result.end;
                tokens.push({ type: 'string', start, end: i, value: code.slice(start, i) });
                continue;
            }
            
            // Numbers (int, float, hex, bin, oct, scientific)
            if (/\d/.test(char) || (char === '.' && i + 1 < len && /\d/.test(code[i + 1]))) {
                const result = this.parseNumber(code, i);
                i = result.end;
                tokens.push({ type: 'number', start, end: i, value: result.value });
                continue;
            }
            
            // Identifiers and keywords
            if (/[a-zA-Z_]/.test(char)) {
                while (i < len && /[a-zA-Z0-9_]/.test(code[i])) {
                    i++;
                }
                const value = code.slice(start, i);
                const type = this.getIdentifierType(value);
                tokens.push({ type, start, end: i, value });
                continue;
            }
            
            // Multi-character operators
            const twoChar = code.slice(i, i + 2);
            const threeChar = code.slice(i, i + 3);
            
            if (['//=', '**=', '<<=', '>>='].includes(threeChar)) {
                tokens.push({ type: 'operator', start, end: i + 3, value: threeChar });
                i += 3;
                continue;
            }
            
            if (['==', '!=', '<=', '>=', '//', '**', '<<', '>>', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '->', '...'].includes(twoChar)) {
                tokens.push({ type: 'operator', start, end: i + 2, value: twoChar });
                i += 2;
                continue;
            }
            
            // Single character operators and delimiters
            if ('+-*/%=<>&|^~!'.includes(char)) {
                tokens.push({ type: 'operator', start, end: i + 1, value: char });
                i++;
                continue;
            }
            
            if ('()[]{},:;.'.includes(char)) {
                tokens.push({ type: 'delimiter', start, end: i + 1, value: char });
                i++;
                continue;
            }
            
            // Default: skip unknown character
            i++;
        }
        
        return tokens;
    }
    
    parseString(code, start, prefix = '') {
        let i = start;
        const quote = code[i];
        const isTriple = code.slice(i, i + 3) === quote.repeat(3);
        const endQuote = isTriple ? quote.repeat(3) : quote;
        
        i += endQuote.length;
        
        while (i < code.length) {
            if (code.slice(i, i + endQuote.length) === endQuote) {
                i += endQuote.length;
                break;
            }
            
            // Handle escape sequences
            if (code[i] === '\\' && i + 1 < code.length) {
                i += 2;
                continue;
            }
            
            i++;
        }
        
        return { end: i, value: code.slice(start, i) };
    }
    
    parseNumber(code, start) {
        let i = start;
        
        // Handle special number formats
        if (code[i] === '0' && i + 1 < code.length) {
            const next = code[i + 1].toLowerCase();
            if (next === 'x') { // Hex
                i += 2;
                while (i < code.length && /[0-9a-fA-F]/.test(code[i])) i++;
                return { end: i, value: code.slice(start, i) };
            } else if (next === 'b') { // Binary
                i += 2;
                while (i < code.length && /[01]/.test(code[i])) i++;
                return { end: i, value: code.slice(start, i) };
            } else if (next === 'o') { // Octal
                i += 2;
                while (i < code.length && /[0-7]/.test(code[i])) i++;
                return { end: i, value: code.slice(start, i) };
            }
        }
        
        // Regular number (int or float)
        while (i < code.length && /\d/.test(code[i])) i++;
        
        // Decimal part
        if (i < code.length && code[i] === '.' && i + 1 < code.length && /\d/.test(code[i + 1])) {
            i++; // skip .
            while (i < code.length && /\d/.test(code[i])) i++;
        }
        
        // Scientific notation
        if (i < code.length && /[eE]/.test(code[i])) {
            i++; // skip e/E
            if (i < code.length && /[+-]/.test(code[i])) i++; // skip +/-
            while (i < code.length && /\d/.test(code[i])) i++;
        }
        
        return { end: i, value: code.slice(start, i) };
    }
    
    getIdentifierType(value) {
        if (this.pythonKeywords.has(value)) return 'keyword';
        if (this.pythonBuiltinTypes.has(value)) return 'datatype';
        if (this.pythonBuiltins.has(value)) return 'builtin';
        return 'identifier';
    }
    
    tokensToHTML(tokens, code) {
        let html = '';
        let lastEnd = 0;
        
        for (const token of tokens) {
            // Add any text between tokens (whitespace, etc.)
            if (token.start > lastEnd) {
                html += this.escapeHtml(code.slice(lastEnd, token.start));
            }
            
            // Add the highlighted token
            const className = `highlight-${token.type}`;
            html += `<span class="${className}">${this.escapeHtml(token.value)}</span>`;
            
            lastEnd = token.end;
        }
        
        // Add any remaining text
        if (lastEnd < code.length) {
            html += this.escapeHtml(code.slice(lastEnd));
        }
        
        return html;
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    showLoading(show = true) {
        this.loadingOverlay.style.display = show ? 'flex' : 'none';
    }
    
    async runCode() {
        const code = this.codeEditor.value.trim();
        
        if (!code) {
            this.showError('No code to run!');
            return;
        }
        
        this.showLoading(true);
        this.clearOutput();
        
        try {
            const response = await fetch('/api/run', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ code: code })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.displayResults(result);
            } else {
                this.showError(result.error || 'Unknown error occurred');
            }
            
        } catch (error) {
            console.error('Network error:', error);
            this.showError(`Network error: ${error.message}`);
        } finally {
            this.showLoading(false);
        }
    }
    
    displayResults(result) {
        // Display program output
        this.programOutput.textContent = result.output || '(No output)';
        
        // Display errors if any
        if (result.error) {
            this.errorOutput.textContent = result.error;
            this.errorSection.style.display = 'block';
        } else {
            this.errorSection.style.display = 'none';
        }
        
        // Display tokens
        this.displayTokens(result.tokens || []);
        
        // Display automata state transitions
        this.displayAutomataStates(result.automata_states || []);
        
        // Display parse tree
        this.displayParseTree(result.parse_tree || {});
    }
    
    displayTokens(tokens) {
        this.tokensOutput.innerHTML = '';
        
        tokens.forEach((token, index) => {
            const tokenElement = document.createElement('div');
            tokenElement.className = 'token-item';
            
            tokenElement.innerHTML = `
                <span class="token-type">${token.type}</span>
                <span class="token-value">"${this.escapeHtml(token.value)}"</span>
                <span class="token-location">${token.line}:${token.column}</span>
            `;
            
            this.tokensOutput.appendChild(tokenElement);
        });
        
        if (tokens.length === 0) {
            this.tokensOutput.innerHTML = '<div class="token-item">No tokens generated</div>';
        }
    }
    
    displayAutomataStates(states) {
        this.automataOutput.innerHTML = '';
        
        states.forEach((state, index) => {
            const stateElement = document.createElement('div');
            stateElement.className = 'automata-step';
            
            const isAccepting = state.is_accepting;
            const stateClass = isAccepting ? 'accepting-state' : 'state-transition';
            
            stateElement.innerHTML = `
                <span class="${stateClass}">
                    State ${state.state_id} --['${this.escapeHtml(state.input_char)}']-> State ${state.next_state}
                    ${isAccepting ? ' (ACCEPTING)' : ''}
                    ${state.token_type ? ` [${state.token_type}]` : ''}
                </span>
            `;
            
            this.automataOutput.appendChild(stateElement);
        });
        
        if (states.length === 0) {
            this.automataOutput.innerHTML = '<div class="automata-step">No automata transitions recorded</div>';
        }
    }
    
    displayParseTree(parseResult) {
        this.parseTreeOutput.innerHTML = '';
        
        if (parseResult.success && parseResult.ast) {
            const treeHtml = this.renderASTNode(parseResult.ast, 0);
            this.parseTreeOutput.innerHTML = treeHtml;
            
            // Show parse log if available
            if (parseResult.parse_log && parseResult.parse_log.length > 0) {
                const logHtml = '<h5>Parse Steps:</h5>' + 
                    parseResult.parse_log.map(step => `<div class="parse-step">${this.escapeHtml(step)}</div>`).join('');
                this.parseTreeOutput.innerHTML += logHtml;
            }
        } else {
            const errorHtml = `<div class="parse-error">Parse Error: ${this.escapeHtml(parseResult.error || 'Unknown parsing error')}</div>`;
            this.parseTreeOutput.innerHTML = errorHtml;
        }
    }
    
    renderASTNode(node, depth) {
        if (!node) return '';
        
        const indent = '  '.repeat(depth);
        let html = `<div class="parse-node">`;
        
        html += `<span class="parse-node-type">${node.type}</span>`;
        
        if (node.value !== null && node.value !== undefined && node.value !== '') {
            html += `: <span class="parse-node-value">"${this.escapeHtml(String(node.value))}"</span>`;
        }
        
        if (node.line && node.column) {
            html += ` <span class="token-location">(${node.line}:${node.column})</span>`;
        }
        
        html += '</div>';
        
        // Render children
        if (node.children && node.children.length > 0) {
            node.children.forEach(child => {
                html += this.renderASTNode(child, depth + 1);
            });
        }
        
        return html;
    }
    
    showError(message) {
        this.errorOutput.textContent = message;
        this.errorSection.style.display = 'block';
        this.programOutput.textContent = '';
    }
    
    clearEditor() {
        this.codeEditor.value = '';
        this.updateLineNumbers();
        this.applySyntaxHighlighting();
        this.clearOutput();
    }
    
    clearOutput() {
        this.programOutput.textContent = '';
        this.errorOutput.textContent = '';
        this.errorSection.style.display = 'none';
        this.tokensOutput.innerHTML = '';
        this.automataOutput.innerHTML = '';
        this.parseTreeOutput.innerHTML = '';
    }
    
    async copyCode() {
        const code = this.codeEditor.value;
        if (!code.trim()) {
            this.showCopyFeedback('No code to copy!', 'error');
            return;
        }
        
        try {
            // Modern clipboard API
            await navigator.clipboard.writeText(code);
            this.showCopyFeedback('Copied!', 'success');
        } catch (error) {
            // Fallback for older browsers
            try {
                const textarea = document.createElement('textarea');
                textarea.value = code;
                textarea.style.position = 'fixed';
                textarea.style.opacity = '0';
                document.body.appendChild(textarea);
                textarea.select();
                const success = document.execCommand('copy');
                document.body.removeChild(textarea);
                
                if (success) {
                    this.showCopyFeedback('Copied!', 'success');
                } else {
                    this.showCopyFeedback('Copy failed', 'error');
                }
            } catch (fallbackError) {
                this.showCopyFeedback('Copy failed', 'error');
            }
        }
    }
    
    showCopyFeedback(message, type) {
        const copyBtn = document.getElementById('copyBtn');
        const originalText = copyBtn.textContent;
        
        copyBtn.textContent = message;
        copyBtn.style.backgroundColor = type === 'success' ? '#16825d' : '#d13438';
        
        setTimeout(() => {
            copyBtn.textContent = originalText;
            copyBtn.style.backgroundColor = '';
        }, 1500);
    }
    
    async generateReport() {
        const code = this.codeEditor.value.trim();
        
        if (!code) {
            this.showError('No code to analyze. Please write some Python code first.');
            return;
        }
        
        const reportBtn = document.getElementById('generateReportBtn');
        const originalText = reportBtn.textContent;
        
        try {
            // Disable button and show loading
            reportBtn.disabled = true;
            reportBtn.textContent = 'Generating...';
            
            const response = await fetch('/api/generate-report', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ code: code })
            });
            
            const result = await response.json();
            
            if (result.success) {
                // Success - trigger download
                this.showSuccess('Report generated successfully! Download starting...');
                
                // Create a temporary link to trigger download
                const downloadLink = document.createElement('a');
                downloadLink.href = result.download_url;
                downloadLink.download = result.filename;
                downloadLink.style.display = 'none';
                document.body.appendChild(downloadLink);
                downloadLink.click();
                document.body.removeChild(downloadLink);
                
            } else {
                this.showError(`Report generation failed: ${result.error}`);
            }
            
        } catch (error) {
            console.error('Error generating report:', error);
            this.showError(`Network error: ${error.message}`);
        } finally {
            // Re-enable button
            reportBtn.disabled = false;
            reportBtn.textContent = originalText;
        }
    }
    
    showSuccess(message) {
        // Show success message in the error section (temporarily green)
        this.errorSection.style.display = 'block';
        this.errorOutput.innerHTML = `<span style="color: #16825d;">${message}</span>`;
        
        // Hide after 3 seconds
        setTimeout(() => {
            this.errorSection.style.display = 'none';
        }, 3000);
    }
    
    showError(message) {
        // Show error message
        this.errorSection.style.display = 'block';
        this.errorOutput.innerHTML = `<span style="color: #f85149;">${message}</span>`;
    }

    async testAPI() {
        try {
            const response = await fetch('/api/test');
            const result = await response.json();
        } catch (error) {
            console.error('API test failed:', error);
        }
    }
    

}

// Initialize the editor when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new PythonCodeEditor();
});
