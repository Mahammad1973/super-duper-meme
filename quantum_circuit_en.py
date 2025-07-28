import numpy as np

class QuantumCircuit:
    """Class for modeling a quantum circuit."""
    
    def __init__(self):
        """Initializes a new quantum circuit."""
        self.qubits = {}
        self.gates = {
            "H": self._hadamard_gate,
            "X": self._pauli_x_gate,
            "Z": self._pauli_z_gate,
            "CNOT": self._cnot_gate
        }
    
    def add_qubit(self, qubit_id):
        """Adds a qubit to the circuit."""
        if qubit_id not in self.qubits:
            # Initial state |0⟩
            self.qubits[qubit_id] = np.array([1+0j, 0+0j])
        return self.qubits[qubit_id]
    
    def apply_gate(self, gate, qubit_id, control_qubit_id=None):
        """Applies a quantum gate to a qubit."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Qubit {qubit_id} does not exist")
        
        if gate == "CNOT" and control_qubit_id:
            if control_qubit_id not in self.qubits:
                raise ValueError(f"Control qubit {control_qubit_id} does not exist")
            self.qubits[qubit_id] = self.gates[gate](self.qubits[qubit_id], self.qubits[control_qubit_id])
        else:
            self.qubits[qubit_id] = self.gates[gate](self.qubits[qubit_id])
        
        return self.qubits[qubit_id]
    
    def apply_rotation(self, axis, angle, qubit_id):
        """Applies a rotation around the specified axis."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Qubit {qubit_id} does not exist")
        
        half_angle = angle / 2
        cos = np.cos(half_angle)
        sin = np.sin(half_angle)
        
        if axis == "X":
            rotation = np.array([[cos, -1j*sin], [-1j*sin, cos]])
        elif axis == "Y":
            rotation = np.array([[cos, -sin], [sin, cos]])
        elif axis == "Z":
            rotation = np.array([[np.exp(-1j*half_angle), 0], [0, np.exp(1j*half_angle)]])
        else:
            raise ValueError(f"Unknown axis: {axis}")
        
        self.qubits[qubit_id] = np.dot(rotation, self.qubits[qubit_id])
        return self.qubits[qubit_id]
    
    def measure_qubit(self, qubit_id):
        """Measures a qubit."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Qubit {qubit_id} does not exist")
        
        state = self.qubits[qubit_id]
        probabilities = np.abs(state)**2
        
        # Measurement
        result = np.random.choice([0, 1], p=probabilities)
        
        # State collapse
        if result == 0:
            self.qubits[qubit_id] = np.array([1+0j, 0+0j])
        else:
            self.qubits[qubit_id] = np.array([0+0j, 1+0j])
        
        return result
    
    def get_state(self, qubit_id):
        """Returns the state of a qubit."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Qubit {qubit_id} does not exist")
        return self.qubits[qubit_id]
    
    def reset(self):
        """Resets the circuit state."""
        self.qubits = {}
    
    # Quantum gate implementations
    def _hadamard_gate(self, state):
        """Hadamard gate."""
        h_matrix = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
        return np.dot(h_matrix, state)
    
    def _pauli_x_gate(self, state):
        """Pauli X gate (NOT)."""
        x_matrix = np.array([[0, 1], [1, 0]])
        return np.dot(x_matrix, state)
    
    def _pauli_z_gate(self, state):
        """Pauli Z gate."""
        z_matrix = np.array([[1, 0], [0, -1]])
        return np.dot(z_matrix, state)
    
    def _cnot_gate(self, target_state, control_state):
        """Controlled NOT (CNOT) gate."""
        # Check the probability that the control qubit is in state |1⟩
        control_prob_1 = abs(control_state[1])**2
        
        # If the control qubit is probabilistically in |1⟩, apply X to the target qubit
        if control_prob_1 > 0.5:
            return self._pauli_x_gate(target_state)
        return target_state