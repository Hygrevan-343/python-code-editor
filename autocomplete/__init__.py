"""
Autocomplete Package for Python Code Editor
Implements Trie-based DFA for efficient keyword completion
"""

from .trie import PythonAutocompleteTrie, get_autocomplete_trie

__all__ = ['PythonAutocompleteTrie', 'get_autocomplete_trie']