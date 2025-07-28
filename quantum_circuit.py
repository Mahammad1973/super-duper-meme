import numpy as np
import random
from scipy.fft import fft

class QuantumCircuit:
    """Класс для моделирования квантовой схемы."""

    def __init__(self):
        self.qubits = {}
        self.state = None

    def add_qubit(self, qubit_id):
        """Добавляет кубит в схему."""
        if qubit_id not in self.qubits:
            self.qubits[qubit_id] = np.array([1, 0], dtype=complex)  # |0>
            self.state = self.qubits[qubit_id]
            return qubit_id
        else:
            raise ValueError(f"Кубит с id {qubit_id} уже существует.")

    def apply_gate(self, gate, qubit_id, control_qubit_id=None):
        """Применяет квантовый вентиль к кубиту."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Кубит с id {qubit_id} не существует.")

        gates = {
            'H': 1 / np.sqrt(2) * np.array([[1, 1], [1, -1]]),  # Адамар
            'X': np.array([[0, 1], [1, 0]]),  # Паули-X
            'Z': np.array([[1, 0], [0, -1]])  # Паули-Z
        }

        if gate == 'CNOT':
            if control_qubit_id is None:
                raise ValueError("Для CNOT необходим контрольный кубит")
            if control_qubit_id not in self.qubits:
                raise ValueError(f"Контрольный кубит с id {control_qubit_id} не существует")

            # Применяем CNOT к целевому кубиту, только если контрольный в состоянии |1⟩
            control_state = self.qubits[control_qubit_id]
            if np.abs(control_state[1]) > 0.99:  # Если контрольный кубит близок к |1⟩
                self.qubits[qubit_id] = np.dot(gates['X'], self.qubits[qubit_id])
        elif gate in gates:
            self.qubits[qubit_id] = np.dot(gates[gate], self.qubits[qubit_id])
        else:
            raise ValueError(f"Вентиль {gate} не поддерживается.")

        self.state = self.qubits[qubit_id]

    def apply_rotation(self, axis, angle, qubit_id):
        """Применяет поворот вокруг указанной оси."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Кубит с id {qubit_id} не существует.")

        if axis == 'Y':
            RY = np.array([[np.cos(angle/2), -np.sin(angle/2)],
                          [np.sin(angle/2), np.cos(angle/2)]])
            self.qubits[qubit_id] = np.dot(RY, self.qubits[qubit_id])
        elif axis == 'Z':
            RZ = np.array([[np.exp(-1j*angle/2), 0],
                          [0, np.exp(1j*angle/2)]])
            self.qubits[qubit_id] = np.dot(RZ, self.qubits[qubit_id])
        else:
            raise ValueError(f"Ось вращения {axis} не поддерживается.")
        self.state = self.qubits[qubit_id]

    def measure_qubit(self, qubit_id):
        """Измеряет кубит."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Кубит с id {qubit_id} не существует.")

        prob0 = np.abs(self.qubits[qubit_id][0]) ** 2
        return 0 if random.random() < prob0 else 1

    def get_state(self, qubit_id):
        """Возвращает состояние кубита."""
        if qubit_id not in self.qubits:
            raise ValueError(f"Кубит с id {qubit_id} не существует.")
        return self.qubits[qubit_id]

    def reset(self):
        """Сбрасывает состояние схемы."""
        self.qubits = {}
        self.state = None