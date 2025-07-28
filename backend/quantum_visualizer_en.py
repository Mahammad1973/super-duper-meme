import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import io
from PIL import Image
import imageio

def interpolate_states(initial_state, final_state, steps=30):
    """Interpolates between two quantum states."""
    result = []
    for i in range(steps + 1):
        t = i / steps
        # Linear interpolation between states
        intermediate = (1 - t) * initial_state + t * final_state
        # Normalization
        norm = np.linalg.norm(intermediate)
        if norm > 0:
            intermediate = intermediate / norm
        result.append(intermediate)
    return result

def create_bloch_animation(initial_state, final_state, duration=2000):
    """Creates an animated visualization of the transition between states on the Bloch sphere."""
    images = []
    
    # Create a sequence of intermediate states
    states = interpolate_states(initial_state, final_state)
    
    # For each state, create a visualization
    for state in states:
        fig = plot_bloch_state(state)
        
        # Convert figure to image
        buf = io.BytesIO()
        fig.savefig(buf, format='png')
        buf.seek(0)
        img = Image.open(buf)
        images.append(np.array(img))
        plt.close(fig)
    
    # Create GIF animation
    output = io.BytesIO()
    imageio.mimsave(output, images, format='GIF', duration=duration/len(states))
    output.seek(0)
    
    return output.getvalue()

def plot_bloch_state(state):
    """Creates a visualization of a qubit state on the Bloch sphere."""
    # Get components of the Bloch vector
    alpha = state[0]
    beta = state[1]
    
    # Calculate coordinates on the Bloch sphere
    u = 2 * np.real(alpha * np.conj(beta))
    v = 2 * np.imag(alpha * np.conj(beta))
    w = np.abs(alpha)**2 - np.abs(beta)**2
    
    # Create figure and axes
    fig = Figure(figsize=(6, 6))
    ax = fig.add_subplot(111, projection='3d')
    
    # Draw sphere
    u_sphere, v_sphere = np.mgrid[0:2*np.pi:20j, 0:np.pi:10j]
    x_sphere = np.cos(u_sphere) * np.sin(v_sphere)
    y_sphere = np.sin(u_sphere) * np.sin(v_sphere)
    z_sphere = np.cos(v_sphere)
    ax.plot_wireframe(x_sphere, y_sphere, z_sphere, color='gray', alpha=0.2)
    
    # Coordinate axes
    ax.quiver(0, 0, 0, 1, 0, 0, color='r', label='X')
    ax.quiver(0, 0, 0, 0, 1, 0, color='g', label='Y')
    ax.quiver(0, 0, 0, 0, 0, 1, color='b', label='Z')
    
    # Current state
    ax.quiver(0, 0, 0, u, v, w, color='purple', linewidth=3)
    ax.scatter([u], [v], [w], color='purple', s=100)
    
    # States |0⟩ and |1⟩
    ax.scatter([0], [0], [1], color='blue', s=50, label='|0⟩')
    ax.scatter([0], [0], [-1], color='red', s=50, label='|1⟩')
    
    # View settings
    ax.set_xlim([-1, 1])
    ax.set_ylim([-1, 1])
    ax.set_zlim([-1, 1])
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.view_init(elev=20, azim=30)
    
    # Calculate probabilities
    p0 = np.abs(alpha)**2
    p1 = np.abs(beta)**2
    
    # Text information about the state
    state_info = f"|ψ⟩ = {alpha:.2f}|0⟩ + {beta:.2f}|1⟩\n"
    state_info += f"P(|0⟩) = {p0:.2f}, P(|1⟩) = {p1:.2f}"
    
    fig.suptitle("Bloch Sphere", fontsize=16)
    ax.text2D(0.5, 0.02, state_info, transform=ax.transAxes, ha='center')
    
    ax.legend()
    
    return fig

def plot_state_amplitudes(state):
    """Creates a visualization of qubit state amplitudes."""
    # Get amplitudes
    amplitudes = np.abs(state)**2
    
    # Create figure
    fig = Figure(figsize=(6, 4))
    ax = fig.add_subplot(111)
    
    # Draw bar chart
    bars = ax.bar(['|0⟩', '|1⟩'], amplitudes, color=['blue', 'red'])
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + 0.01,
                f'{height:.2f}', ha='center', va='bottom')
    
    ax.set_ylim(0, 1.1)
    ax.set_ylabel('Probability')
    ax.set_title('Measurement Probability States')
    
    return fig