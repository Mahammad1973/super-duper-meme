from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
import base64
import numpy as np

# Import quantum modules
from quantum_circuit_en import QuantumCircuit
from quantum_visualizer_en import plot_bloch_state, plot_state_amplitudes, create_bloch_animation
from quantum_algorithms import QuantumAlgorithms

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Quantum Computing Visualizer", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Pydantic Models
class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class StatusCheckCreate(BaseModel):
    client_name: str

class QuantumStateCreate(BaseModel):
    qubit_id: str
    initial_state: Optional[List[complex]] = None

class QuantumGateApply(BaseModel):
    gate: str
    qubit_id: str
    control_qubit_id: Optional[str] = None

class QuantumRotation(BaseModel):
    axis: str
    angle: float
    qubit_id: str

class QuantumCircuitCreate(BaseModel):
    circuit_id: str
    description: Optional[str] = None

class QuantumCircuitState(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    circuit_id: str
    qubits: Dict[str, List[complex]]
    operations: List[Dict[str, Any]]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AlgorithmRequest(BaseModel):
    algorithm: str
    parameters: Dict[str, Any]

# Global quantum circuit instance
quantum_circuit = QuantumCircuit()
quantum_algorithms = QuantumAlgorithms()

# Basic API endpoints
@api_router.get("/")
async def root():
    return {"message": "Quantum Computing Visualizer API"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Quantum Circuit API endpoints
@api_router.post("/quantum/qubit/add")
async def add_qubit(request: QuantumStateCreate):
    """Add a new qubit to the quantum circuit."""
    try:
        if request.initial_state:
            # Convert complex numbers from list representation
            state = np.array([complex(request.initial_state[0]), complex(request.initial_state[1])])
            quantum_circuit.qubits[request.qubit_id] = state
        else:
            quantum_circuit.add_qubit(request.qubit_id)
        
        state = quantum_circuit.get_state(request.qubit_id)
        return {
            "success": True,
            "qubit_id": request.qubit_id,
            "state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)],
            "message": f"Qubit {request.qubit_id} added successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/quantum/gate/apply")
async def apply_gate(request: QuantumGateApply):
    """Apply a quantum gate to a qubit."""
    try:
        quantum_circuit.apply_gate(request.gate, request.qubit_id, request.control_qubit_id)
        state = quantum_circuit.get_state(request.qubit_id)
        
        return {
            "success": True,
            "gate": request.gate,
            "qubit_id": request.qubit_id,
            "control_qubit_id": request.control_qubit_id,
            "new_state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)],
            "message": f"Gate {request.gate} applied to qubit {request.qubit_id}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.post("/quantum/rotation/apply")
async def apply_rotation(request: QuantumRotation):
    """Apply a rotation to a qubit."""
    try:
        quantum_circuit.apply_rotation(request.axis, request.angle, request.qubit_id)
        state = quantum_circuit.get_state(request.qubit_id)
        
        return {
            "success": True,
            "axis": request.axis,
            "angle": request.angle,
            "qubit_id": request.qubit_id,
            "new_state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)],
            "message": f"Rotation around {request.axis}-axis applied to qubit {request.qubit_id}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@api_router.get("/quantum/qubit/{qubit_id}/state")
async def get_qubit_state(qubit_id: str):
    """Get the current state of a qubit."""
    try:
        state = quantum_circuit.get_state(qubit_id)
        return {
            "qubit_id": qubit_id,
            "state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)],
            "probabilities": [abs(state[0])**2, abs(state[1])**2]
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.get("/quantum/qubits/all")
async def get_all_qubits():
    """Get all qubits in the current circuit."""
    try:
        qubits_data = {}
        for qubit_id, state in quantum_circuit.qubits.items():
            qubits_data[qubit_id] = {
                "state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)],
                "probabilities": [abs(state[0])**2, abs(state[1])**2]
            }
        
        return {
            "qubits": qubits_data,
            "total_qubits": len(quantum_circuit.qubits)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/quantum/qubit/{qubit_id}/measure")
async def measure_qubit(qubit_id: str):
    """Measure a qubit."""
    try:
        result = quantum_circuit.measure_qubit(qubit_id)
        new_state = quantum_circuit.get_state(qubit_id)
        
        return {
            "qubit_id": qubit_id,
            "measurement_result": int(result),
            "collapsed_state": [float(new_state[0].real), float(new_state[0].imag), float(new_state[1].real), float(new_state[1].imag)],
            "message": f"Qubit {qubit_id} measured: {result}"
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.get("/quantum/qubit/{qubit_id}/visualize/bloch")
async def visualize_bloch_sphere(qubit_id: str):
    """Generate Bloch sphere visualization for a qubit."""
    try:
        state = quantum_circuit.get_state(qubit_id)
        
        # Convert to base64 image
        fig = plot_bloch_state(state)
        
        import io
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
        buf.seek(0)
        image_base64 = base64.b64encode(buf.getvalue()).decode()
        
        return {
            "qubit_id": qubit_id,
            "image": f"data:image/png;base64,{image_base64}",
            "state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)]
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.get("/quantum/qubit/{qubit_id}/visualize/amplitudes")
async def visualize_amplitudes(qubit_id: str):
    """Generate amplitude visualization for a qubit."""
    try:
        state = quantum_circuit.get_state(qubit_id)
        
        # Convert to base64 image
        fig = plot_state_amplitudes(state)
        
        import io
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
        buf.seek(0)
        image_base64 = base64.b64encode(buf.getvalue()).decode()
        
        return {
            "qubit_id": qubit_id,
            "image": f"data:image/png;base64,{image_base64}",
            "state": [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)]
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.post("/quantum/algorithm/run")
async def run_quantum_algorithm(request: AlgorithmRequest):
    """Run a quantum algorithm."""
    try:
        quantum_algorithms.reset_circuit()
        
        if request.algorithm.lower() == "grover":
            database_size = request.parameters.get("database_size", 4)
            target_item = request.parameters.get("target_item", 2)
            result = quantum_algorithms.grovers_algorithm(database_size, target_item)
            
        elif request.algorithm.lower() == "shor":
            N = request.parameters.get("N", 15)
            result = quantum_algorithms.shors_algorithm_demo(N)
            
        elif request.algorithm.lower() == "deutsch_jozsa":
            n_qubits = request.parameters.get("n_qubits", 3)
            function_type = request.parameters.get("function_type", "constant")
            result = quantum_algorithms.deutsch_jozsa_algorithm(n_qubits, function_type)
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown algorithm: {request.algorithm}")
        
        return {
            "success": True,
            "algorithm": request.algorithm,
            "parameters": request.parameters,
            "result": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/quantum/circuit/reset")
async def reset_circuit():
    """Reset the quantum circuit."""
    try:
        quantum_circuit.reset()
        quantum_algorithms.reset_circuit()
        
        return {
            "success": True,
            "message": "Quantum circuit reset successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.post("/quantum/circuit/save")
async def save_circuit(request: QuantumCircuitCreate):
    """Save the current quantum circuit state."""
    try:
        # Convert complex numbers to serializable format
        qubits_serializable = {}
        for qubit_id, state in quantum_circuit.qubits.items():
            qubits_serializable[qubit_id] = [float(state[0].real), float(state[0].imag), float(state[1].real), float(state[1].imag)]
        
        circuit_state = {
            "id": str(uuid.uuid4()),
            "circuit_id": request.circuit_id,
            "qubits": qubits_serializable,
            "operations": [],  # Would track operations in a full implementation
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await db.quantum_circuits.insert_one(circuit_state.dict())
        
        return {
            "success": True,
            "circuit_id": request.circuit_id,
            "message": "Circuit saved successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/quantum/circuits")
async def list_circuits():
    """List all saved quantum circuits."""
    try:
        circuits = await db.quantum_circuits.find().to_list(100)
        return {
            "circuits": circuits,
            "total": len(circuits)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()