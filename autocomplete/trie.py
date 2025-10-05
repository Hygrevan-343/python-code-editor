"""
Autocomplete Module - Trie-based DFA for Python Keywords & Constants
Uses Formal Language & Automata Theory concepts for efficient prefix matching
"""

from typing import Dict, Optional, List, Set
from dataclasses import dataclass


@dataclass
class TrieNode:
    """
    Node in the Trie (Prefix Tree)
    Acts as a state in our DFA for prefix recognition
    """
    children: Dict[str, 'TrieNode']
    is_end_of_word: bool
    word: Optional[str]  # Store the complete word at terminal nodes
    
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.word = None


class PythonAutocompleteTrie:
    """
    Trie-based DFA for Python keyword and constant autocompletion
    
    This implements a deterministic finite automaton where:
    - States are TrieNode objects
    - Alphabet is [a-zA-Z_]
    - Transitions are character-based moves through the trie
    - Accepting states are nodes where is_end_of_word = True
    """
    
    # Python keywords, built-in constants, types, and functions dictionary
    PYTHON_VOCABULARY = {
        # Keywords
        'False', 'None', 'True', 'and', 'as', 'assert', 'break', 'class', 
        'continue', 'def', 'del', 'elif', 'else', 'except', 'finally', 
        'for', 'from', 'global', 'if', 'import', 'in', 'is', 'lambda', 
        'nonlocal', 'not', 'or', 'pass', 'raise', 'return', 'try', 
        'while', 'with', 'yield',
        
        # Built-in constants
        'Ellipsis', 'NotImplemented', '__debug__',
        
        # Built-in types
        'int', 'float', 'str', 'bool', 'list', 'tuple', 'dict', 'set', 
        'frozenset', 'bytes', 'bytearray', 'complex', 'object', 'type',
        
        # Built-in functions
        'print', 'len', 'input', 'range', 'enumerate', 'zip', 'map', 
        'filter', 'sum', 'max', 'min', 'abs', 'round', 'sorted', 
        'reversed', 'any', 'all', 'open', 'isinstance', 'hasattr', 
        'getattr', 'setattr', 'dir', 'help', 'id', 'hash'
    }
    
    def __init__(self):
        self.root = TrieNode()
        self._build_trie()
    
    def _build_trie(self) -> None:
        """
        Build the Trie from the Python vocabulary
        Creates the DFA structure for prefix matching
        """
        for word in self.PYTHON_VOCABULARY:
            self._insert_word(word)
    
    def _insert_word(self, word: str) -> None:
        """
        Insert a word into the Trie
        Creates the state transitions for the DFA
        """
        current = self.root
        
        for char in word:
            if char not in current.children:
                current.children[char] = TrieNode()
            current = current.children[char]
        
        current.is_end_of_word = True
        current.word = word
    
    def suggest_completion(self, prefix: str) -> Optional[str]:
        """
        Find the best completion for a given prefix using DFA traversal
        
        Returns the shortest completion, with alphabetical tie-breaking
        as per the specification:
        - Prefer shortest valid completion
        - If multiple share same length, pick alphabetically first
        
        Args:
            prefix: The partial word to complete
            
        Returns:
            Complete word suggestion or None if no valid completion
        """
        if not prefix or not self._is_valid_identifier_start(prefix):
            return None
        
        # Navigate to the prefix node (DFA state transition)
        current = self.root
        for char in prefix:
            if char not in current.children:
                return None  # Prefix not found in vocabulary
            current = current.children[char]
        
        # If the prefix itself is a complete word, no suggestion needed
        if current.is_end_of_word and current.word == prefix:
            return None
        
        # Find the shortest completion using BFS (breadth-first search)
        return self._find_shortest_completion(current, prefix)
    
    def _find_shortest_completion(self, start_node: TrieNode, prefix: str) -> Optional[str]:
        """
        Find shortest completion using BFS for optimal path finding
        This ensures we get the shortest valid completion first
        """
        from collections import deque
        
        # BFS queue: (node, current_path)
        queue = deque([(start_node, prefix)])
        candidates = []
        min_length = float('inf')
        
        while queue:
            node, current_path = queue.popleft()
            
            # If current path is already longer than our minimum, skip
            if len(current_path) > min_length:
                continue
            
            # If this is a valid word
            if node.is_end_of_word:
                if len(current_path) < min_length:
                    min_length = len(current_path)
                    candidates = [current_path]
                elif len(current_path) == min_length:
                    candidates.append(current_path)
            
            # Add children to queue (sorted for alphabetical processing)
            for char in sorted(node.children.keys()):
                queue.append((node.children[char], current_path + char))
        
        # Return alphabetically first among shortest candidates
        return min(candidates) if candidates else None
    
    def _is_valid_identifier_start(self, text: str) -> bool:
        """
        Check if text could be the start of a valid Python identifier
        Follows Python identifier rules: [a-zA-Z_][a-zA-Z0-9_]*
        """
        if not text:
            return False
        
        # First character must be letter or underscore
        if not (text[0].isalpha() or text[0] == '_'):
            return False
        
        # Subsequent characters must be alphanumeric or underscore
        for char in text[1:]:
            if not (char.isalnum() or char == '_'):
                return False
        
        return True
    
    def get_all_completions(self, prefix: str, limit: int = 10) -> List[str]:
        """
        Get all possible completions for a prefix (for testing/debugging)
        """
        if not prefix or not self._is_valid_identifier_start(prefix):
            return []
        
        current = self.root
        for char in prefix:
            if char not in current.children:
                return []
            current = current.children[char]
        
        completions = []
        self._collect_all_words(current, prefix, completions, limit)
        return sorted(completions)
    
    def _collect_all_words(self, node: TrieNode, prefix: str, 
                          completions: List[str], limit: int) -> None:
        """
        Recursively collect all words from a given node
        """
        if len(completions) >= limit:
            return
        
        if node.is_end_of_word:
            completions.append(prefix)
        
        for char in sorted(node.children.keys()):
            self._collect_all_words(node.children[char], prefix + char, 
                                  completions, limit)


# Global trie instance for efficient reuse
_autocomplete_trie = None

def get_autocomplete_trie() -> PythonAutocompleteTrie:
    """
    Get the global autocomplete trie instance (singleton pattern)
    Builds trie once and reuses for efficiency
    """
    global _autocomplete_trie
    if _autocomplete_trie is None:
        _autocomplete_trie = PythonAutocompleteTrie()
    return _autocomplete_trie