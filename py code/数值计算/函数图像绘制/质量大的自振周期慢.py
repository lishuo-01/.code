import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --- System Parameters ---
K = 1.0  # Spring Stiffness
A = 1.0  # Amplitude
PHI = 0  # Initial Phase
INTERVAL = 50 # Animation interval in milliseconds

# --- Simulation Function ---
def simulate_shm(t, k, m, A, phi):
    """Calculates the displacement of Simple Harmonic Motion."""
    # Natural Frequency: omega = sqrt(k/m)
    omega = np.sqrt(k / m)
    y = A * np.cos(omega * t + phi)
    return y, omega

# --- Custom Animator Class for Dual Subplots ---
class SHM_Animator:
    def __init__(self, fig, mass_params):
        """Initializes the animator with figure and mass parameters."""
        self.fig = fig
        self.mass_params = mass_params
        self.lines = []
        self.dots = []
        self.axes = []
        self.titles = []
        
        # Setup two subplots (one for each mass)
        for i, (mass, suffix) in enumerate(mass_params):
            ax = fig.add_subplot(1, 2, i + 1)
            ax.set_xlim(-1.5, 1.5)
            ax.set_ylim(-1.5, 1.5)
            ax.set_aspect('equal')
            ax.grid(True)
            
            # Draw Spring (simplified)
            spring_x = [0, 0]
            spring_y = [0.8, 0.2]
            spring_line, = ax.plot(spring_x, spring_y, 'g-', lw=2, label='Spring (k=1.0)')
            self.lines.append(spring_line)
            
            # Draw Mass
            mass_dot, = ax.plot(0, 0, 'o', markersize=20, color='red', label=f'Mass (m={mass:.1f})')
            self.dots.append(mass_dot)
            
            ax.set_xlabel('Position (x)')
            ax.set_ylabel('Displacement (y)')
            ax.legend(loc='upper right')
            self.titles.append(ax.title) # Store title object for updating
            self.axes.append(ax)

        fig.suptitle('Comparison of Natural Frequencies ($\omega$)', fontsize=16)
        plt.tight_layout(rect=[0, 0, 1, 0.96]) # Adjust layout to make room for suptitle


    def init_func(self):
        """Initializes the drawing elements."""
        for line, dot in zip(self.lines, self.dots):
            line.set_data(line.get_xdata(), line.get_ydata())
            dot.set_data([], [])
        return self.lines + self.dots


    def update(self, frame):
        """Updates the position of masses and springs."""
        t = frame * 0.05  # Time step
        
        for i, (mass, suffix) in enumerate(self.mass_params):
            ax = self.axes[i]
            y, omega = simulate_shm(t, K, mass, A, PHI)
            
            # Update Mass Position
            self.dots[i].set_data([0], [y])
            
            # Update Spring Connection
            self.lines[i].set_data([0, 0], [0.8, y + 0.2])
            
            # Update Title with current frequency
            ax.set_title(f'{suffix} ($\omega$={omega:.2f} rad/s)', fontsize=12)

        return self.lines + self.dots


# --- Main Execution ---
if __name__ == '__main__':
    # Define parameters for the two plots
    mass_settings = [
        (0.5, "Low Mass - Fast Oscillation"),
        (5.0, "High Mass - Slow Oscillation")
    ]
    
    fig = plt.figure(figsize=(12, 6)) # Larger figure to hold two plots
    
    # Instantiate the custom animator
    animator = SHM_Animator(fig, mass_settings)

    # Create the animation object
    ani = FuncAnimation(fig, 
                        animator.update, 
                        frames=np.arange(0, 200),
                        init_func=animator.init_func, 
                        blit=True, 
                        interval=INTERVAL)

    plt.show()