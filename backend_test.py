#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Quantum Computing Visualizer
Tests all quantum circuit endpoints, algorithms, and visualizations
"""

import requests
import sys
import json
from datetime import datetime
import base64

class QuantumAPITester:
    def __init__(self, base_url="https://87bd69c2-81a1-430e-a5c6-9d23cee03b66.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def run_test(self, name, method, endpoint, expected_status=200, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            
            if success:
                try:
                    response_data = response.json()
                    self.log_test(name, True, f"Status: {response.status_code}")
                    return True, response_data
                except:
                    self.log_test(name, True, f"Status: {response.status_code} (No JSON response)")
                    return True, {}
            else:
                try:
                    error_detail = response.json().get('detail', 'Unknown error')
                except:
                    error_detail = response.text[:200]
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}: {error_detail}")
                return False, {}

        except requests.exceptions.Timeout:
            self.log_test(name, False, "Request timeout")
            return False, {}
        except requests.exceptions.ConnectionError:
            self.log_test(name, False, "Connection error")
            return False, {}
        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_basic_endpoints(self):
        """Test basic API endpoints"""
        print("\n🔍 Testing Basic Endpoints...")
        
        # Test root endpoint
        self.run_test("API Root", "GET", "")
        
        # Test status endpoints
        self.run_test("Create Status Check", "POST", "status", 200, {
            "client_name": "test_client"
        })
        
        self.run_test("Get Status Checks", "GET", "status")

    def test_qubit_management(self):
        """Test qubit creation and management"""
        print("\n🔍 Testing Qubit Management...")
        
        # Reset circuit first
        self.run_test("Reset Circuit", "POST", "quantum/circuit/reset")
        
        # Add qubits
        success1, _ = self.run_test("Add Qubit q0", "POST", "quantum/qubit/add", 200, {
            "qubit_id": "q0"
        })
        
        success2, _ = self.run_test("Add Qubit q1", "POST", "quantum/qubit/add", 200, {
            "qubit_id": "q1"
        })
        
        # Add qubit with initial state
        self.run_test("Add Qubit with Initial State", "POST", "quantum/qubit/add", 200, {
            "qubit_id": "q2",
            "initial_state": [1.0, 0.0]  # |0⟩ state
        })
        
        # Get all qubits
        success, response = self.run_test("Get All Qubits", "GET", "quantum/qubits/all")
        if success and response:
            print(f"   Total qubits: {response.get('total_qubits', 0)}")
        
        # Get individual qubit state
        if success1:
            self.run_test("Get Qubit q0 State", "GET", "quantum/qubit/q0/state")
        
        # Test error case - duplicate qubit
        self.run_test("Add Duplicate Qubit (should fail)", "POST", "quantum/qubit/add", 400, {
            "qubit_id": "q0"
        })

    def test_quantum_gates(self):
        """Test quantum gate applications"""
        print("\n🔍 Testing Quantum Gates...")
        
        # Apply Hadamard gate
        self.run_test("Apply Hadamard Gate", "POST", "quantum/gate/apply", 200, {
            "gate": "H",
            "qubit_id": "q0"
        })
        
        # Apply Pauli-X gate
        self.run_test("Apply Pauli-X Gate", "POST", "quantum/gate/apply", 200, {
            "gate": "X",
            "qubit_id": "q1"
        })
        
        # Apply Pauli-Z gate
        self.run_test("Apply Pauli-Z Gate", "POST", "quantum/gate/apply", 200, {
            "gate": "Z",
            "qubit_id": "q0"
        })
        
        # Test error case - invalid gate
        self.run_test("Apply Invalid Gate (should fail)", "POST", "quantum/gate/apply", 400, {
            "gate": "INVALID",
            "qubit_id": "q0"
        })
        
        # Test error case - non-existent qubit
        self.run_test("Apply Gate to Non-existent Qubit (should fail)", "POST", "quantum/gate/apply", 400, {
            "gate": "H",
            "qubit_id": "q999"
        })

    def test_quantum_rotations(self):
        """Test quantum rotations"""
        print("\n🔍 Testing Quantum Rotations...")
        
        # Apply Y rotation
        self.run_test("Apply Y Rotation (π/2)", "POST", "quantum/rotation/apply", 200, {
            "axis": "Y",
            "angle": 1.5708,  # π/2
            "qubit_id": "q0"
        })
        
        # Apply Z rotation
        self.run_test("Apply Z Rotation (π/4)", "POST", "quantum/rotation/apply", 200, {
            "axis": "Z",
            "angle": 0.7854,  # π/4
            "qubit_id": "q1"
        })
        
        # Test error case - invalid axis
        self.run_test("Apply Invalid Axis Rotation (should fail)", "POST", "quantum/rotation/apply", 400, {
            "axis": "INVALID",
            "angle": 1.0,
            "qubit_id": "q0"
        })

    def test_measurements(self):
        """Test qubit measurements"""
        print("\n🔍 Testing Qubit Measurements...")
        
        # Measure qubits
        self.run_test("Measure Qubit q0", "POST", "quantum/qubit/q0/measure")
        self.run_test("Measure Qubit q1", "POST", "quantum/qubit/q1/measure")
        
        # Test error case - measure non-existent qubit
        self.run_test("Measure Non-existent Qubit (should fail)", "POST", "quantum/qubit/q999/measure", 404)

    def test_visualizations(self):
        """Test visualization endpoints"""
        print("\n🔍 Testing Visualizations...")
        
        # Test Bloch sphere visualization
        success, response = self.run_test("Generate Bloch Sphere Visualization", "GET", "quantum/qubit/q0/visualize/bloch")
        if success and response:
            image_data = response.get('image', '')
            if image_data.startswith('data:image/png;base64,'):
                print("   ✅ Bloch sphere image generated successfully")
            else:
                print("   ❌ Invalid Bloch sphere image format")
        
        # Test amplitude visualization
        success, response = self.run_test("Generate Amplitude Visualization", "GET", "quantum/qubit/q0/visualize/amplitudes")
        if success and response:
            image_data = response.get('image', '')
            if image_data.startswith('data:image/png;base64,'):
                print("   ✅ Amplitude visualization generated successfully")
            else:
                print("   ❌ Invalid amplitude visualization format")
        
        # Test error case - visualize non-existent qubit
        self.run_test("Visualize Non-existent Qubit (should fail)", "GET", "quantum/qubit/q999/visualize/bloch", 404)

    def test_quantum_algorithms(self):
        """Test quantum algorithms"""
        print("\n🔍 Testing Quantum Algorithms...")
        
        # Test Grover's Algorithm
        self.run_test("Run Grover's Algorithm", "POST", "quantum/algorithm/run", 200, {
            "algorithm": "grover",
            "parameters": {
                "database_size": 4,
                "target_item": 2
            }
        })
        
        # Test Shor's Algorithm
        self.run_test("Run Shor's Algorithm", "POST", "quantum/algorithm/run", 200, {
            "algorithm": "shor",
            "parameters": {
                "N": 15
            }
        })
        
        # Test Deutsch-Jozsa Algorithm
        self.run_test("Run Deutsch-Jozsa Algorithm", "POST", "quantum/algorithm/run", 200, {
            "algorithm": "deutsch_jozsa",
            "parameters": {
                "n_qubits": 3,
                "function_type": "constant"
            }
        })
        
        # Test error case - invalid algorithm
        self.run_test("Run Invalid Algorithm (should fail)", "POST", "quantum/algorithm/run", 400, {
            "algorithm": "invalid_algorithm",
            "parameters": {}
        })

    def test_circuit_management(self):
        """Test circuit save and load functionality"""
        print("\n🔍 Testing Circuit Management...")
        
        # Save circuit
        circuit_id = f"test_circuit_{datetime.now().strftime('%H%M%S')}"
        self.run_test("Save Circuit", "POST", "quantum/circuit/save", 200, {
            "circuit_id": circuit_id,
            "description": "Test circuit for API testing"
        })
        
        # List circuits
        success, response = self.run_test("List Circuits", "GET", "quantum/circuits")
        if success and response:
            circuits = response.get('circuits', [])
            print(f"   Total saved circuits: {len(circuits)}")

    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Starting Quantum Computing Visualizer Backend API Tests")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 60)
        
        try:
            self.test_basic_endpoints()
            self.test_qubit_management()
            self.test_quantum_gates()
            self.test_quantum_rotations()
            self.test_measurements()
            self.test_visualizations()
            self.test_quantum_algorithms()
            self.test_circuit_management()
            
        except KeyboardInterrupt:
            print("\n⚠️ Tests interrupted by user")
        except Exception as e:
            print(f"\n💥 Unexpected error during testing: {str(e)}")
        
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%" if self.tests_run > 0 else "0%")
        
        # Show failed tests
        failed_tests = [result for result in self.test_results if not result['success']]
        if failed_tests:
            print(f"\n❌ FAILED TESTS ({len(failed_tests)}):")
            for test in failed_tests:
                print(f"   • {test['test']}: {test['details']}")
        
        print("\n" + "=" * 60)
        
        return self.tests_passed == self.tests_run

def main():
    """Main test execution"""
    tester = QuantumAPITester()
    success = tester.run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())