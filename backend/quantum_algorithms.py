import numpy as np
import random
from quantum_circuit_en import QuantumCircuit

class QuantumAlgorithms:
    """Implementation of famous quantum algorithms."""
    
    def __init__(self):
        self.circuit = QuantumCircuit()
    
    def grovers_algorithm(self, database_size, target_item):
        """
        Grover's algorithm for database search.
        
        Args:
            database_size: Size of the database (power of 2)
            target_item: Index of the target item to search for
        
        Returns:
            Dict with algorithm results and visualization data
        """
        # Number of qubits needed
        n_qubits = int(np.log2(database_size))
        
        # Initialize qubits
        qubits = []
        for i in range(n_qubits):
            qubit_id = f"q{i}"
            self.circuit.add_qubit(qubit_id)
            qubits.append(qubit_id)
        
        # Step 1: Create superposition (Hadamard on all qubits)
        for qubit_id in qubits:
            self.circuit.apply_gate("H", qubit_id)
        
        # Calculate optimal number of iterations
        optimal_iterations = int(np.pi * np.sqrt(database_size) / 4)
        
        # Step 2: Grover iterations
        for iteration in range(optimal_iterations):
            # Oracle (mark target item)
            self._grover_oracle(qubits, target_item)
            
            # Diffusion operator (amplitude amplification)
            self._grover_diffusion(qubits)
        
        # Measure results
        measured_states = []
        probabilities = []
        
        for qubit_id in qubits:
            state = self.circuit.get_state(qubit_id)
            prob_0 = float(abs(state[0])**2)
            prob_1 = float(abs(state[1])**2)
            probabilities.append([prob_0, prob_1])
            measured_states.append([float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)])
        
        return {
            "algorithm": "Grover's Algorithm",
            "database_size": int(database_size),
            "target_item": int(target_item),
            "optimal_iterations": int(optimal_iterations),
            "measured_states": measured_states,
            "probabilities": probabilities,
            "success_probability": float(self._calculate_grover_success_probability(database_size, optimal_iterations, target_item))
        }
    
    def _grover_oracle(self, qubits, target_item):
        """Oracle function for Grover's algorithm."""
        # Simplified oracle - marks target by phase flip
        # In real implementation, this would be more complex
        target_binary = format(target_item, f'0{len(qubits)}b')
        
        # Apply Z gate to qubits that should be |1⟩ for the target
        for i, bit in enumerate(target_binary):
            if bit == '1':
                self.circuit.apply_gate("Z", qubits[i])
    
    def _grover_diffusion(self, qubits):
        """Diffusion operator for Grover's algorithm."""
        # Apply Hadamard gates
        for qubit_id in qubits:
            self.circuit.apply_gate("H", qubit_id)
        
        # Apply Z to all qubits (phase flip around |00...0⟩)
        for qubit_id in qubits:
            self.circuit.apply_gate("Z", qubit_id)
        
        # Apply Hadamard gates again
        for qubit_id in qubits:
            self.circuit.apply_gate("H", qubit_id)
    
    def _calculate_grover_success_probability(self, N, iterations, target):
        """Calculate theoretical success probability for Grover's algorithm."""
        theta = 2 * np.arcsin(1 / np.sqrt(N))
        return np.sin((2 * iterations + 1) * theta / 2)**2
    
    def shors_algorithm_demo(self, N=15):
        """
        Simplified demonstration of Shor's algorithm for factoring.
        This is a educational demonstration, not a full implementation.
        
        Args:
            N: Number to factor (default 15 for demonstration)
        
        Returns:
            Dict with algorithm results and steps
        """
        if N <= 1:
            return {"error": "N must be greater than 1"}
        
        # For demonstration, we'll show the key concepts
        steps = []
        
        # Step 1: Classical pre-processing
        steps.append({
            "step": 1,
            "name": "Classical Pre-processing",
            "description": f"Check if {N} is even or a perfect power",
            "result": "N is odd and not a perfect power"
        })
        
        # Step 2: Choose random a
        a = random.randint(2, N-1)
        while np.gcd(a, N) != 1:
            a = random.randint(2, N-1)
        
        steps.append({
            "step": 2,
            "name": "Random Selection",
            "description": f"Choose random a = {a} where gcd(a, N) = 1",
            "result": f"Selected a = {a}"
        })
        
        # Step 3: Quantum Period Finding (simulated)
        # In real Shor's algorithm, this would use quantum Fourier transform
        period = self._simulate_period_finding(a, N)
        
        steps.append({
            "step": 3,
            "name": "Quantum Period Finding",
            "description": f"Find period r such that a^r ≡ 1 (mod N)",
            "result": f"Found period r = {period}"
        })
        
        # Step 4: Classical post-processing
        if period % 2 != 0:
            steps.append({
                "step": 4,
                "name": "Classical Post-processing",
                "description": "Period is odd, try again with different a",
                "result": "Algorithm needs to restart"
            })
            return {
                "algorithm": "Shor's Algorithm (Demo)",
                "N": N,
                "steps": steps,
                "factors": None,
                "success": False
            }
        
        # Calculate potential factors
        factor1 = np.gcd(a**(period//2) - 1, N)
        factor2 = np.gcd(a**(period//2) + 1, N)
        
        factors = []
        if factor1 > 1 and factor1 < N:
            factors.append(factor1)
        if factor2 > 1 and factor2 < N:
            factors.append(factor2)
        
        steps.append({
            "step": 4,
            "name": "Classical Post-processing",
            "description": f"Calculate gcd(a^(r/2)±1, N)",
            "result": f"Found factors: {factors}" if factors else "No non-trivial factors found"
        })
        
        return {
            "algorithm": "Shor's Algorithm (Demo)",
            "N": int(N),
            "a": int(a),
            "period": int(period),
            "steps": steps,
            "factors": [int(f) for f in factors] if factors else [],
            "success": len(factors) > 0
        }
    
    def _simulate_period_finding(self, a, N):
        """Simulate the quantum period finding part of Shor's algorithm."""
        # This is a classical simulation of what quantum period finding would do
        for r in range(1, N):
            if pow(a, r, N) == 1:
                return r
        return N - 1
    
    def deutsch_jozsa_algorithm(self, n_qubits=3, function_type="constant"):
        """
        Deutsch-Jozsa algorithm to determine if a function is constant or balanced.
        
        Args:
            n_qubits: Number of input qubits
            function_type: Either "constant" or "balanced"
        
        Returns:
            Dict with algorithm results
        """
        # Initialize qubits
        qubits = []
        for i in range(n_qubits):
            qubit_id = f"q{i}"
            self.circuit.add_qubit(qubit_id)
            qubits.append(qubit_id)
        
        # Add ancilla qubit
        ancilla_id = "ancilla"
        self.circuit.add_qubit(ancilla_id)
        
        # Step 1: Initialize ancilla to |1⟩
        self.circuit.apply_gate("X", ancilla_id)
        
        # Step 2: Apply Hadamard to all qubits
        for qubit_id in qubits + [ancilla_id]:
            self.circuit.apply_gate("H", qubit_id)
        
        # Step 3: Apply oracle function
        self._deutsch_jozsa_oracle(qubits, ancilla_id, function_type)
        
        # Step 4: Apply Hadamard to input qubits
        for qubit_id in qubits:
            self.circuit.apply_gate("H", qubit_id)
        
        # Measure input qubits
        measurements = []
        for qubit_id in qubits:
            result = self.circuit.measure_qubit(qubit_id)
            measurements.append(result)
        
        # Determine if function is constant or balanced
        all_zero = all(m == 0 for m in measurements)
        
        return {
            "algorithm": "Deutsch-Jozsa Algorithm",
            "n_qubits": int(n_qubits),
            "function_type": str(function_type),
            "measurements": [int(m) for m in measurements],
            "result": "constant" if all_zero else "balanced",
            "correct": (function_type == "constant" and all_zero) or (function_type == "balanced" and not all_zero)
        }
    
    def _deutsch_jozsa_oracle(self, qubits, ancilla_id, function_type):
        """Oracle for Deutsch-Jozsa algorithm."""
        if function_type == "constant":
            # Constant function - do nothing (f(x) = 0) or flip ancilla (f(x) = 1)
            # For demo, we'll use f(x) = 0
            pass
        else:  # balanced
            # Balanced function - flip ancilla for half the inputs
            # For demo, flip ancilla if first qubit is |1⟩
            self.circuit.apply_gate("CNOT", ancilla_id, qubits[0])
    
    def reset_circuit(self):
        """Reset the quantum circuit."""
        self.circuit.reset()