import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Quantum Circuit Component
const QuantumCircuit = () => {
  const [qubits, setQubits] = useState([]);
  const [selectedQubit, setSelectedQubit] = useState("");
  const [blochImage, setBlochImage] = useState("");
  const [amplitudeImage, setAmplitudeImage] = useState("");
  const [error, setError] = useState("");

  const addQubit = async () => {
    const qubitId = `q${qubits.length}`;
    try {
      const response = await axios.post(`${API}/quantum/qubit/add`, {
        qubit_id: qubitId
      });
      if (response.data.success) {
        await fetchAllQubits();
        setError("");
      }
    } catch (e) {
      setError(`Error adding qubit: ${e.response?.data?.detail || e.message}`);
    }
  };

  const applyGate = async (gate) => {
    if (!selectedQubit) {
      setError("Please select a qubit first");
      return;
    }
    
    try {
      const response = await axios.post(`${API}/quantum/gate/apply`, {
        gate: gate,
        qubit_id: selectedQubit
      });
      if (response.data.success) {
        await fetchAllQubits();
        await updateVisualizations();
        setError("");
      }
    } catch (e) {
      setError(`Error applying gate: ${e.response?.data?.detail || e.message}`);
    }
  };

  const applyRotation = async (axis, angle) => {
    if (!selectedQubit) {
      setError("Please select a qubit first");
      return;
    }
    
    try {
      const response = await axios.post(`${API}/quantum/rotation/apply`, {
        axis: axis,
        angle: parseFloat(angle),
        qubit_id: selectedQubit
      });
      if (response.data.success) {
        await fetchAllQubits();
        await updateVisualizations();
        setError("");
      }
    } catch (e) {
      setError(`Error applying rotation: ${e.response?.data?.detail || e.message}`);
    }
  };

  const measureQubit = async () => {
    if (!selectedQubit) {
      setError("Please select a qubit first");
      return;
    }
    
    try {
      const response = await axios.post(`${API}/quantum/qubit/${selectedQubit}/measure`);
      await fetchAllQubits();
      await updateVisualizations();
      alert(`Measurement result: |${response.data.measurement_result}⟩`);
      setError("");
    } catch (e) {
      setError(`Error measuring qubit: ${e.response?.data?.detail || e.message}`);
    }
  };

  const fetchAllQubits = async () => {
    try {
      const response = await axios.get(`${API}/quantum/qubits/all`);
      const qubitList = Object.keys(response.data.qubits).map(id => ({
        id,
        ...response.data.qubits[id]
      }));
      setQubits(qubitList);
    } catch (e) {
      console.error("Error fetching qubits:", e);
    }
  };

  const updateVisualizations = async () => {
    if (!selectedQubit) return;
    
    try {
      // Fetch Bloch sphere visualization
      const blochResponse = await axios.get(`${API}/quantum/qubit/${selectedQubit}/visualize/bloch`);
      setBlochImage(blochResponse.data.image);
      
      // Fetch amplitude visualization
      const ampResponse = await axios.get(`${API}/quantum/qubit/${selectedQubit}/visualize/amplitudes`);
      setAmplitudeImage(ampResponse.data.image);
    } catch (e) {
      console.error("Error updating visualizations:", e);
    }
  };

  const resetCircuit = async () => {
    try {
      await axios.post(`${API}/quantum/circuit/reset`);
      setQubits([]);
      setSelectedQubit("");
      setBlochImage("");
      setAmplitudeImage("");
      setError("");
    } catch (e) {
      setError(`Error resetting circuit: ${e.response?.data?.detail || e.message}`);
    }
  };

  useEffect(() => {
    fetchAllQubits();
  }, []);

  useEffect(() => {
    if (selectedQubit) {
      updateVisualizations();
    }
  }, [selectedQubit]);

  return (
    <div className="quantum-circuit">
      <div className="control-panel">
        <h3>Quantum Circuit Control</h3>
        
        {error && <div className="error-message">{error}</div>}
        
        <div className="control-section">
          <button onClick={addQubit} className="btn btn-primary">Add Qubit</button>
          <button onClick={resetCircuit} className="btn btn-secondary">Reset Circuit</button>
        </div>

        <div className="control-section">
          <label>Select Qubit:</label>
          <select 
            value={selectedQubit} 
            onChange={(e) => setSelectedQubit(e.target.value)}
            className="qubit-select"
          >
            <option value="">-- Select Qubit --</option>
            {qubits.map(qubit => (
              <option key={qubit.id} value={qubit.id}>{qubit.id}</option>
            ))}
          </select>
        </div>

        <div className="control-section">
          <h4>Quantum Gates</h4>
          <div className="gate-buttons">
            <button onClick={() => applyGate("H")} className="btn btn-gate">Hadamard (H)</button>
            <button onClick={() => applyGate("X")} className="btn btn-gate">Pauli-X</button>
            <button onClick={() => applyGate("Z")} className="btn btn-gate">Pauli-Z</button>
          </div>
        </div>

        <div className="control-section">
          <h4>Rotations</h4>
          <div className="rotation-controls">
            <button onClick={() => applyRotation("Y", Math.PI/2)} className="btn btn-rotation">RY(π/2)</button>
            <button onClick={() => applyRotation("Y", Math.PI/4)} className="btn btn-rotation">RY(π/4)</button>
            <button onClick={() => applyRotation("Z", Math.PI/2)} className="btn btn-rotation">RZ(π/2)</button>
          </div>
        </div>

        <div className="control-section">
          <button onClick={measureQubit} className="btn btn-measure">Measure Qubit</button>
        </div>
      </div>

      <div className="qubit-display">
        <h3>Qubits ({qubits.length})</h3>
        <div className="qubit-list">
          {qubits.map(qubit => (
            <div key={qubit.id} className={`qubit-card ${selectedQubit === qubit.id ? 'selected' : ''}`}>
              <h4>{qubit.id}</h4>
              <div className="state-info">
                <div>P(|0⟩) = {qubit.probabilities[0].toFixed(3)}</div>
                <div>P(|1⟩) = {qubit.probabilities[1].toFixed(3)}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="visualization-panel">
        <h3>Visualizations</h3>
        {selectedQubit && (
          <div className="visualizations">
            <div className="visualization">
              <h4>Bloch Sphere</h4>
              {blochImage && <img src={blochImage} alt="Bloch Sphere" className="viz-image" />}
            </div>
            <div className="visualization">
              <h4>State Amplitudes</h4>
              {amplitudeImage && <img src={amplitudeImage} alt="State Amplitudes" className="viz-image" />}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

// Quantum Algorithms Component
const QuantumAlgorithms = () => {
  const [algorithmResult, setAlgorithmResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runGroverAlgorithm = async () => {
    setLoading(true);
    setError("");
    try {
      const response = await axios.post(`${API}/quantum/algorithm/run`, {
        algorithm: "grover",
        parameters: {
          database_size: 4,
          target_item: 2
        }
      });
      setAlgorithmResult(response.data);
    } catch (e) {
      setError(`Error running Grover's algorithm: ${e.response?.data?.detail || e.message}`);
    }
    setLoading(false);
  };

  const runShorAlgorithm = async () => {
    setLoading(true);
    setError("");
    try {
      const response = await axios.post(`${API}/quantum/algorithm/run`, {
        algorithm: "shor",
        parameters: {
          N: 15
        }
      });
      setAlgorithmResult(response.data);
    } catch (e) {
      setError(`Error running Shor's algorithm: ${e.response?.data?.detail || e.message}`);
    }
    setLoading(false);
  };

  const runDeutschJozsaAlgorithm = async () => {
    setLoading(true);
    setError("");
    try {
      const response = await axios.post(`${API}/quantum/algorithm/run`, {
        algorithm: "deutsch_jozsa",
        parameters: {
          n_qubits: 3,
          function_type: "constant"
        }
      });
      setAlgorithmResult(response.data);
    } catch (e) {
      setError(`Error running Deutsch-Jozsa algorithm: ${e.response?.data?.detail || e.message}`);
    }
    setLoading(false);
  };

  return (
    <div className="quantum-algorithms">
      <h2>Quantum Algorithms</h2>
      
      {error && <div className="error-message">{error}</div>}
      
      <div className="algorithm-controls">
        <div className="algorithm-card">
          <h3>Grover's Algorithm</h3>
          <p>Quantum database search algorithm</p>
          <button 
            onClick={runGroverAlgorithm} 
            disabled={loading}
            className="btn btn-primary"
          >
            Run Grover's Algorithm
          </button>
        </div>

        <div className="algorithm-card">
          <h3>Shor's Algorithm</h3>
          <p>Quantum factoring algorithm</p>
          <button 
            onClick={runShorAlgorithm} 
            disabled={loading}
            className="btn btn-primary"
          >
            Run Shor's Algorithm
          </button>
        </div>

        <div className="algorithm-card">
          <h3>Deutsch-Jozsa Algorithm</h3>
          <p>Determine if function is constant or balanced</p>
          <button 
            onClick={runDeutschJozsaAlgorithm} 
            disabled={loading}
            className="btn btn-primary"
          >
            Run Deutsch-Jozsa Algorithm
          </button>
        </div>
      </div>

      {loading && <div className="loading">Running algorithm...</div>}

      {algorithmResult && (
        <div className="algorithm-result">
          <h3>Algorithm Result</h3>
          <pre>{JSON.stringify(algorithmResult, null, 2)}</pre>
        </div>
      )}
    </div>
  );
};

// Main Navigation Component
const Navigation = ({ currentTab, setCurrentTab }) => {
  return (
    <nav className="main-nav">
      <div className="nav-brand">
        <h1>Quantum Computing Visualizer</h1>
      </div>
      <div className="nav-tabs">
        <button 
          className={`nav-tab ${currentTab === 'circuit' ? 'active' : ''}`}
          onClick={() => setCurrentTab('circuit')}
        >
          Quantum Circuit
        </button>
        <button 
          className={`nav-tab ${currentTab === 'algorithms' ? 'active' : ''}`}
          onClick={() => setCurrentTab('algorithms')}
        >
          Algorithms
        </button>
      </div>
    </nav>
  );
};

// Main App Component
function App() {
  const [currentTab, setCurrentTab] = useState('circuit');

  useEffect(() => {
    // Test API connection
    const testConnection = async () => {
      try {
        const response = await axios.get(`${API}/`);
        console.log("API connection successful:", response.data.message);
      } catch (e) {
        console.error("API connection failed:", e);
      }
    };
    testConnection();
  }, []);

  return (
    <div className="App">
      <BrowserRouter>
        <Navigation currentTab={currentTab} setCurrentTab={setCurrentTab} />
        <main className="main-content">
          {currentTab === 'circuit' && <QuantumCircuit />}
          {currentTab === 'algorithms' && <QuantumAlgorithms />}
        </main>
      </BrowserRouter>
    </div>
  );
}

export default App;