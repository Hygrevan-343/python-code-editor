"""
Finite Automaton Implementation for Lexical Analysis
Demonstrates formal language theory concepts
"""

from typing import Dict, Set, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class AutomatonType(Enum):
    DFA = "DFA"  # Deterministic Finite Automaton
    NFA = "NFA"  # Nondeterministic Finite Automaton

@dataclass
class State:
    """Represents a state in the finite automaton"""
    id: int
    is_accepting: bool = False
    is_starting: bool = False
    label: str = ""

@dataclass
class Transition:
    """Represents a transition in the finite automaton"""
    from_state: int
    to_state: int
    symbol: str
    
class FiniteAutomaton:
    """
    Implementation of Finite Automaton for pattern recognition
    Used in lexical analysis to recognize tokens
    """
    
    def __init__(self, automaton_type: AutomatonType = AutomatonType.DFA):
        self.type = automaton_type
        self.states: Dict[int, State] = {}
        self.transitions: Dict[int, Dict[str, List[int]]] = {}
        self.start_state: Optional[int] = None
        self.accepting_states: Set[int] = set()
        self.current_states: Set[int] = set()
        self.alphabet: Set[str] = set()
        self.transition_log: List[Tuple[int, str, int]] = []
    
    def add_state(self, state_id: int, is_accepting: bool = False, is_starting: bool = False, label: str = "") -> None:
        """Add a state to the automaton"""
        state = State(state_id, is_accepting, is_starting, label)
        self.states[state_id] = state
        
        if is_accepting:
            self.accepting_states.add(state_id)
        
        if is_starting:
            self.start_state = state_id
        
        # Initialize transitions for this state
        if state_id not in self.transitions:
            self.transitions[state_id] = {}
    
    def add_transition(self, from_state: int, symbol: str, to_state: int) -> None:
        """Add a transition to the automaton"""
        if from_state not in self.transitions:
            self.transitions[from_state] = {}
        
        if symbol not in self.transitions[from_state]:
            self.transitions[from_state][symbol] = []
        
        self.transitions[from_state][symbol].append(to_state)
        self.alphabet.add(symbol)
    
    def reset(self) -> None:
        """Reset the automaton to its initial state"""
        if self.start_state is not None:
            self.current_states = {self.start_state}
        else:
            self.current_states = set()
        self.transition_log = []
    
    def step(self, symbol: str) -> bool:
        """
        Process one input symbol
        Returns True if the automaton can continue, False if stuck
        """
        if not self.current_states:
            return False
        
        next_states = set()
        
        for current_state in self.current_states:
            if current_state in self.transitions:
                state_transitions = self.transitions[current_state]
                
                # Check for exact symbol match
                if symbol in state_transitions:
                    for next_state in state_transitions[symbol]:
                        next_states.add(next_state)
                        self.transition_log.append((current_state, symbol, next_state))
                
                # Check for character class matches
                if self._matches_character_class(symbol, state_transitions):
                    for char_class, target_states in state_transitions.items():
                        if self._symbol_matches_class(symbol, char_class):
                            for next_state in target_states:
                                next_states.add(next_state)
                                self.transition_log.append((current_state, char_class, next_state))
        
        self.current_states = next_states
        return len(next_states) > 0
    
    def is_accepting(self) -> bool:
        """Check if any current state is an accepting state"""
        return bool(self.current_states & self.accepting_states)
    
    def accepts(self, input_string: str) -> bool:
        """Check if the automaton accepts the given input string"""
        self.reset()
        
        for symbol in input_string:
            if not self.step(symbol):
                return False
        
        return self.is_accepting()
    
    def get_transition_log(self) -> List[Dict]:
        """Get the log of state transitions"""
        return [
            {
                'from_state': from_state,
                'symbol': symbol,
                'to_state': to_state,
                'from_label': self.states.get(from_state, State(from_state)).label,
                'to_label': self.states.get(to_state, State(to_state)).label
            }
            for from_state, symbol, to_state in self.transition_log
        ]
    
    def _matches_character_class(self, symbol: str, transitions: Dict[str, List[int]]) -> bool:
        """Check if symbol matches any character class in transitions"""
        for char_class in transitions.keys():
            if self._symbol_matches_class(symbol, char_class):
                return True
        return False
    
    def _symbol_matches_class(self, symbol: str, char_class: str) -> bool:
        """Check if symbol matches a character class"""
        if char_class == 'digit':
            return symbol.isdigit()
        elif char_class == 'letter':
            return symbol.isalpha()
        elif char_class == 'alnum':
            return symbol.isalnum()
        elif char_class == 'whitespace':
            return symbol.isspace()
        elif char_class == 'any':
            return True
        else:
            return symbol == char_class
    
    def to_dot(self) -> str:
        """Generate DOT notation for visualization"""
        dot = "digraph FiniteAutomaton {\n"
        dot += "    rankdir=LR;\n"
        dot += "    node [shape=circle];\n"
        
        # Add states
        for state_id, state in self.states.items():
            shape = "doublecircle" if state.is_accepting else "circle"
            label = f"{state_id}" + (f"\\n{state.label}" if state.label else "")
            dot += f'    {state_id} [shape={shape}, label="{label}"];\n'
        
        # Add start state indicator
        if self.start_state is not None:
            dot += f"    start [shape=point];\n"
            dot += f"    start -> {self.start_state};\n"
        
        # Add transitions
        for from_state, transitions in self.transitions.items():
            for symbol, to_states in transitions.items():
                for to_state in to_states:
                    dot += f'    {from_state} -> {to_state} [label="{symbol}"];\n'
        
        dot += "}\n"
        return dot

class RegexToAutomaton:
    """Convert regular expressions to finite automata using Thompson's construction"""
    
    def __init__(self):
        self.state_counter = 0
    
    def _new_state(self) -> int:
        """Generate a new unique state ID"""
        self.state_counter += 1
        return self.state_counter
    
    def char_automaton(self, char: str) -> FiniteAutomaton:
        """Create automaton for a single character"""
        automaton = FiniteAutomaton(AutomatonType.NFA)
        
        start_state = self._new_state()
        end_state = self._new_state()
        
        automaton.add_state(start_state, is_starting=True)
        automaton.add_state(end_state, is_accepting=True)
        automaton.add_transition(start_state, char, end_state)
        
        return automaton
    
    def concatenation(self, a1: FiniteAutomaton, a2: FiniteAutomaton) -> FiniteAutomaton:
        """Create automaton for concatenation of two automata"""
        result = FiniteAutomaton(AutomatonType.NFA)
        
        # Copy states from both automata
        for state_id, state in a1.states.items():
            result.add_state(state_id, False, state.is_starting, state.label)
        
        for state_id, state in a2.states.items():
            result.add_state(state_id, state.is_accepting, False, state.label)
        
        # Copy transitions from both automata
        for from_state, transitions in a1.transitions.items():
            for symbol, to_states in transitions.items():
                for to_state in to_states:
                    result.add_transition(from_state, symbol, to_state)
        
        for from_state, transitions in a2.transitions.items():
            for symbol, to_states in transitions.items():
                for to_state in to_states:
                    result.add_transition(from_state, symbol, to_state)
        
        # Connect accepting states of a1 to start state of a2 with epsilon transitions
        for accepting_state in a1.accepting_states:
            result.add_transition(accepting_state, 'ε', a2.start_state)
        
        return result
    
    def union(self, a1: FiniteAutomaton, a2: FiniteAutomaton) -> FiniteAutomaton:
        """Create automaton for union (OR) of two automata"""
        result = FiniteAutomaton(AutomatonType.NFA)
        
        # Create new start and end states
        new_start = self._new_state()
        new_end = self._new_state()
        
        result.add_state(new_start, is_starting=True)
        result.add_state(new_end, is_accepting=True)
        
        # Copy states from both automata
        for state_id, state in a1.states.items():
            result.add_state(state_id, False, False, state.label)
        
        for state_id, state in a2.states.items():
            result.add_state(state_id, False, False, state.label)
        
        # Copy transitions from both automata
        for from_state, transitions in a1.transitions.items():
            for symbol, to_states in transitions.items():
                for to_state in to_states:
                    result.add_transition(from_state, symbol, to_state)
        
        for from_state, transitions in a2.transitions.items():
            for symbol, to_states in transitions.items():
                for to_state in to_states:
                    result.add_transition(from_state, symbol, to_state)
        
        # Add epsilon transitions
        result.add_transition(new_start, 'ε', a1.start_state)
        result.add_transition(new_start, 'ε', a2.start_state)
        
        for accepting_state in a1.accepting_states:
            result.add_transition(accepting_state, 'ε', new_end)
        
        for accepting_state in a2.accepting_states:
            result.add_transition(accepting_state, 'ε', new_end)
        
        return result
    
    def kleene_star(self, automaton: FiniteAutomaton) -> FiniteAutomaton:
        """Create automaton for Kleene star (zero or more repetitions)"""
        result = FiniteAutomaton(AutomatonType.NFA)
        
        # Create new start and end states
        new_start = self._new_state()
        new_end = self._new_state()
        
        result.add_state(new_start, is_starting=True)
        result.add_state(new_end, is_accepting=True)
        
        # Copy states from original automaton
        for state_id, state in automaton.states.items():
            result.add_state(state_id, False, False, state.label)
        
        # Copy transitions from original automaton
        for from_state, transitions in automaton.transitions.items():
            for symbol, to_states in transitions.items():
                for to_state in to_states:
                    result.add_transition(from_state, symbol, to_state)
        
        # Add epsilon transitions for Kleene star
        result.add_transition(new_start, 'ε', automaton.start_state)  # Enter the loop
        result.add_transition(new_start, 'ε', new_end)  # Skip the loop (zero repetitions)
        
        for accepting_state in automaton.accepting_states:
            result.add_transition(accepting_state, 'ε', new_end)  # Exit the loop
            result.add_transition(accepting_state, 'ε', automaton.start_state)  # Repeat the loop
        
        return result

# Factory functions for common automata patterns
def create_identifier_automaton() -> FiniteAutomaton:
    """Create automaton for Python identifiers: [a-zA-Z_][a-zA-Z0-9_]*"""
    automaton = FiniteAutomaton()
    
    # States: 0 (start), 1 (valid identifier)
    automaton.add_state(0, is_starting=True, label="start")
    automaton.add_state(1, is_accepting=True, label="identifier")
    
    # First character: letter or underscore
    automaton.add_transition(0, 'letter', 1)
    automaton.add_transition(0, '_', 1)
    
    # Subsequent characters: letter, digit, or underscore
    automaton.add_transition(1, 'letter', 1)
    automaton.add_transition(1, 'digit', 1)
    automaton.add_transition(1, '_', 1)
    
    return automaton

def create_number_automaton() -> FiniteAutomaton:
    """Create automaton for numbers: [0-9]+(\\.[0-9]+)?"""
    automaton = FiniteAutomaton()
    
    # States: 0 (start), 1 (integer), 2 (decimal point), 3 (decimal)
    automaton.add_state(0, is_starting=True, label="start")
    automaton.add_state(1, is_accepting=True, label="integer")
    automaton.add_state(2, label="decimal_point")
    automaton.add_state(3, is_accepting=True, label="decimal")
    
    # Integer part
    automaton.add_transition(0, 'digit', 1)
    automaton.add_transition(1, 'digit', 1)
    
    # Decimal part (optional)
    automaton.add_transition(1, '.', 2)
    automaton.add_transition(2, 'digit', 3)
    automaton.add_transition(3, 'digit', 3)
    
    return automaton

def create_string_automaton() -> FiniteAutomaton:
    """Create automaton for string literals"""
    automaton = FiniteAutomaton()
    
    # States: 0 (start), 1 (inside string), 2 (end)
    automaton.add_state(0, is_starting=True, label="start")
    automaton.add_state(1, label="inside_string")
    automaton.add_state(2, is_accepting=True, label="string_end")
    
    # String delimiters
    automaton.add_transition(0, '"', 1)
    automaton.add_transition(0, "'", 1)
    
    # Any character inside string (simplified)
    automaton.add_transition(1, 'any', 1)
    
    # End quotes
    automaton.add_transition(1, '"', 2)
    automaton.add_transition(1, "'", 2)
    
    return automaton
